#!/usr/bin/env python3
"""Choose an Anki profile and deck, flag edge silence, and copy flagged MP3s."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from anki_collection import (
    ANKI_ROOT,
    Mp3Ref,
    anki_process_running,
    collection_path,
    collection_sidecars_present,
    decks_in_scope,
    list_deck_mp3s,
    list_decks,
    list_profiles,
    match_decks,
    media_dir,
    open_collection,
)
from copy_flagged import (
    cancelled_copy_report,
    copy_flagged_files,
    copy_report_payload,
    declined_copy_report,
    existing_flagged_copies,
    nothing_to_copy_report,
    waiting_copy_report,
)
from report_writer import (
    CHECKPOINT_SIZE,
    SCRIPT_DIR,
    clear_progress,
    load_progress,
    measures_from_progress,
    pending_filenames,
    progress_is_corrupt,
    progress_matches_settings,
    progress_path,
    reconcile_reviewed,
    reviewed_from_progress,
    write_progress,
    write_reports,
)
from silence_detect import (
    SilenceMeasure,
    current_min_silence_seconds,
    ffmpeg_available,
    measure_edge_silence,
    set_min_silence_seconds,
)
from folder_source import INPUT_DECK, INPUT_DIR, INPUT_PROFILE, ensure_input_dir, list_input_mp3s
from terminal_ui import (
    ask_deck_fragment,
    choose_continue_or_stop,
    choose_copy_flagged,
    choose_deck,
    choose_existing_copy_action,
    choose_min_silence,
    choose_profile,
    choose_resume_mode,
    choose_review_mode,
    choose_source,
    confirm_anki_closed,
    measure_progress,
    print_error,
    print_muted,
    print_ok,
    print_warn,
    require_tty,
    show_banner,
    show_batch_header,
    show_batch_totals,
    show_copy_summary,
    show_deck,
    show_flagged_table,
    show_input_folder,
    show_input_mp3s,
    show_min_silence,
    show_profile,
    show_summary,
)

MAX_DECK_MATCHES = 30


def relative_to_tool(path: object) -> str:
    try:
        return str(Path(path).relative_to(SCRIPT_DIR))
    except (TypeError, ValueError):
        return str(path)


def copy_payload_for_report(report) -> dict:
    payload = copy_report_payload(report)
    payload["destination"] = relative_to_tool(payload["destination"])
    for item in payload["items"]:
        if item.get("destination"):
            item["destination"] = relative_to_tool(item["destination"])
    return payload


def ensure_anki_closed(profile: str) -> None:
    while anki_process_running():
        print_warn("Cierra Anki para leer la colección con seguridad.")
        if not confirm_anki_closed():
            raise SystemExit(1)
        if anki_process_running():
            print_warn("Anki todavía parece abierto.")
    if collection_sidecars_present(profile):
        print_muted(
            "Quedan archivos temporales de la colección. "
            "Si Anki ya está cerrado, se intenta leer igual."
        )


def choose_deck_interactive(decks):
    while True:
        fragment = ask_deck_fragment()
        if not fragment:
            print_warn("Escribe al menos una letra del deck.")
            continue

        matches = match_decks(decks, fragment)
        if not matches:
            print_warn("No hay decks con ese fragmento. Prueba otra vez.")
            continue
        if len(matches) > MAX_DECK_MATCHES:
            print_warn(
                f"Hay {len(matches)} coincidencias. Escribe un fragmento más largo."
            )
            continue
        if len(matches) == 1:
            return matches[0]
        return choose_deck(matches)


def source_media_folder(profile: str, media_folder: Path | None) -> Path:
    if media_folder is not None:
        return media_folder
    return media_dir(profile)


def measure_batch(
    profile: str,
    batch: list[Mp3Ref],
    batch_number: int,
    media_folder: Path | None = None,
) -> list[SilenceMeasure]:
    folder = source_media_folder(profile, media_folder)
    measures: list[SilenceMeasure] = []
    with measure_progress() as progress:
        task = progress.add_task(
            f"Tanda {batch_number}: midiendo silencios",
            total=len(batch),
        )
        for index, item in enumerate(batch, start=1):
            progress.update(
                task,
                description=f"Tanda {batch_number}: {index}/{len(batch)} {item.filename}",
            )
            measures.append(measure_edge_silence(folder / item.filename, item.filename))
            progress.advance(task)
    return measures


def save_scan_state(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    reviewed: list[str],
    measures: dict[str, SilenceMeasure],
    batch_size: int,
    review_all: bool,
    copy_report: dict | None = None,
) -> tuple[object, object, object]:
    saved_progress = write_progress(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed=reviewed,
        measures=measures,
        batch_size=batch_size,
        review_all=review_all,
    )
    json_path, md_path = write_reports(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed=reviewed,
        measures=measures,
        batch_size=batch_size,
        review_all=review_all,
        copy_report=copy_report,
    )
    return json_path, md_path, saved_progress


def prepare_review_state(
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    *,
    from_input: bool = False,
) -> tuple[list[str], dict[str, SilenceMeasure]]:
    if progress_is_corrupt(profile, deck_name):
        print_warn("No pude leer el progreso guardado. Se empieza de nuevo.")
        clear_progress(profile, deck_name)
        return [], {}

    payload = load_progress(profile, deck_name)
    if payload is None:
        return [], {}
    if not progress_matches_settings(payload):
        print_warn(
            "El avance guardado se midió con otro umbral de silencio. "
            f"Ahora el mínimo es {current_min_silence_seconds()} segundos, así que se empieza de nuevo."
        )
        clear_progress(profile, deck_name)
        return [], {}

    reviewed = reconcile_reviewed(mp3s, reviewed_from_progress(payload))
    measures = measures_from_progress(payload)
    measures = {filename: measures[filename] for filename in reviewed if filename in measures}
    pending = pending_filenames(mp3s, reviewed)
    if not reviewed:
        return [], {}

    flagged_count = sum(
        1 for filename in reviewed if measures.get(filename) and measures[filename].flagged
    )
    mode = choose_resume_mode(
        len(reviewed),
        len(pending),
        flagged_count,
        from_input=from_input,
    )
    if mode == "exit":
        print_muted("No se cambió nada.")
        raise SystemExit(0)
    if mode == "restart":
        clear_progress(profile, deck_name)
        if from_input:
            print_ok(
                "Se borró solo el progreso de input/. "
                "Los originales de input/ y las copias de trabajo no cambian."
            )
        else:
            print_ok(
                "Se borró solo el progreso de este deck. "
                "Los audios de Anki y las copias de trabajo no cambian."
            )
        return [], {}

    if pending:
        print_ok("Se retoma la revisión. Los MP3 ya revisados se omiten.")
    elif from_input:
        print_ok("input/ ya estaba revisado por completo. Se muestra el informe anterior.")
    else:
        print_ok("Este deck ya estaba revisado por completo. Se muestra el informe anterior.")
    return reviewed, measures


def finish_scan(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    reviewed: list[str],
    measures: dict[str, SilenceMeasure],
    stopped: bool,
    batch_size: int,
    review_all: bool,
    copy_after: bool = True,
    media_folder: Path | None = None,
    from_input: bool = False,
) -> None:
    json_path, md_path, saved_progress = save_scan_state(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed=reviewed,
        measures=measures,
        batch_size=batch_size,
        review_all=review_all,
    )
    pending = pending_filenames(mp3s, reviewed)
    flagged_names = [
        filename
        for filename in reviewed
        if measures.get(filename) and measures[filename].flagged
    ]
    flagged_count = len(flagged_names)
    error_count = sum(1 for filename in reviewed if measures.get(filename) and measures[filename].error)
    show_flagged_table(
        [measures[filename] for filename in reviewed if filename in measures],
        title="MP3 marcados hasta ahora",
        empty_message=(
            f"Ningún MP3 revisado tiene {current_min_silence_seconds()} segundos o más "
            "de silencio al inicio o al final."
        ),
    )
    if not copy_after:
        copy_note = "Esta etapa todavía no copia los MP3 marcados."
    elif pending:
        copy_note = "La copia espera a que la revisión esté completa."
    else:
        copy_note = "Después de este resumen se pueden copiar los MP3 marcados."
    show_summary(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed_count=len(reviewed),
        pending_count=len(pending),
        flagged_count=flagged_count,
        error_count=error_count,
        json_path=relative_to_tool(json_path),
        md_path=relative_to_tool(md_path),
        progress_path=relative_to_tool(saved_progress),
        stopped=stopped,
        copy_note=copy_note,
    )
    if not copy_after:
        return

    offer_copy(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed=reviewed,
        measures=measures,
        batch_size=batch_size,
        review_all=review_all,
        pending=pending,
        flagged_names=flagged_names,
        media_folder=media_folder,
        from_input=from_input,
    )


def offer_copy(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    reviewed: list[str],
    measures: dict[str, SilenceMeasure],
    batch_size: int,
    review_all: bool,
    pending: list[str],
    flagged_names: list[str],
    media_folder: Path | None = None,
    from_input: bool = False,
) -> None:
    folder = source_media_folder(profile, media_folder)
    source_name = "input" if from_input else "collection.media"
    if pending:
        save_scan_state(
            profile=profile,
            deck_name=deck_name,
            mp3s=mp3s,
            reviewed=reviewed,
            measures=measures,
            batch_size=batch_size,
            review_all=review_all,
            copy_report=copy_payload_for_report(waiting_copy_report(profile, deck_name)),
        )
        print_muted("La copia espera a que no queden MP3 pendientes.")
        return

    if not flagged_names:
        save_scan_state(
            profile=profile,
            deck_name=deck_name,
            mp3s=mp3s,
            reviewed=reviewed,
            measures=measures,
            batch_size=batch_size,
            review_all=review_all,
            copy_report=copy_payload_for_report(nothing_to_copy_report(profile, deck_name)),
        )
        print_ok("No hay MP3 marcados para copiar.")
        return

    if choose_copy_flagged(len(flagged_names)) == "skip":
        save_scan_state(
            profile=profile,
            deck_name=deck_name,
            mp3s=mp3s,
            reviewed=reviewed,
            measures=measures,
            batch_size=batch_size,
            review_all=review_all,
            copy_report=copy_payload_for_report(
                declined_copy_report(profile, deck_name, flagged_names)
            ),
        )
        print_muted("No se copió ningún archivo en esta corrida.")
        return

    replace_existing = False
    existing = existing_flagged_copies(profile, deck_name, flagged_names)
    if existing:
        action = choose_existing_copy_action(len(existing), from_input=from_input)
        if action == "cancel":
            save_scan_state(
                profile=profile,
                deck_name=deck_name,
                mp3s=mp3s,
                reviewed=reviewed,
                measures=measures,
                batch_size=batch_size,
                review_all=review_all,
                copy_report=copy_payload_for_report(
                    cancelled_copy_report(profile, deck_name, flagged_names)
                ),
            )
            print_muted("La copia quedó cancelada. No se cambió ningún archivo.")
            return
        replace_existing = action == "replace"

    def on_progress(index: int, total: int, filename: str) -> None:
        progress.update(task, description=f"Copiando {index}/{total} {filename}")
        progress.advance(task)

    with measure_progress() as progress:
        task = progress.add_task("Copiando MP3 marcados", total=len(flagged_names))
        report = copy_flagged_files(
            profile=profile,
            deck_name=deck_name,
            media_folder=folder,
            filenames=flagged_names,
            replace_existing=replace_existing,
            on_progress=on_progress,
            source_name=source_name,
        )

    json_path, md_path, _saved_progress = save_scan_state(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed=reviewed,
        measures=measures,
        batch_size=batch_size,
        review_all=review_all,
        copy_report=copy_payload_for_report(report),
    )
    show_copy_summary(
        copied_count=report.copied_count,
        skipped_count=report.skipped_count,
        error_count=report.error_count,
        destination=relative_to_tool(report.destination),
        from_input=from_input,
    )
    print_muted(f"JSON: {relative_to_tool(json_path)}")
    print_muted(f"Markdown: {relative_to_tool(md_path)}")


def apply_measures(
    batch_measures: list[SilenceMeasure],
    reviewed: list[str],
    measures: dict[str, SilenceMeasure],
) -> None:
    for item in batch_measures:
        measures[item.filename] = item
        reviewed.append(item.filename)


def scan_in_batches(
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    media_folder: Path | None = None,
    copy_after: bool = True,
    from_input: bool = False,
) -> None:
    folder = source_media_folder(profile, media_folder)
    reviewed, measures = prepare_review_state(
        profile,
        deck_name,
        mp3s,
        from_input=from_input,
    )
    pending_at_start = pending_filenames(mp3s, reviewed)
    if not pending_at_start:
        payload = load_progress(profile, deck_name) or {}
        finish_scan(
            profile=profile,
            deck_name=deck_name,
            mp3s=mp3s,
            reviewed=reviewed,
            measures=measures,
            stopped=False,
            batch_size=int(payload.get("batch_size") or 0),
            review_all=bool(payload.get("review_all")),
            copy_after=copy_after,
            media_folder=folder,
            from_input=from_input,
        )
        return

    review_mode, batch_size = choose_review_mode(len(pending_at_start))
    review_all = review_mode == "all"
    batch_number = (len(reviewed) // max(batch_size, 1)) + 1
    stopped = False
    by_name = {item.filename: item for item in mp3s}

    if review_all:
        pending_names = pending_filenames(mp3s, reviewed)
        show_batch_header(
            batch_number=1,
            batch_count=len(pending_names),
            reviewed_count=len(reviewed),
            pending_count=len(pending_names),
        )
        measured_in_pass: list[SilenceMeasure] = []
        with measure_progress() as progress:
            task = progress.add_task("Midiendo todo lo pendiente", total=len(pending_names))
            for index, name in enumerate(pending_names, start=1):
                item = by_name[name]
                progress.update(
                    task,
                    description=f"Midiendo {index}/{len(pending_names)} {item.filename}",
                )
                result = measure_edge_silence(folder / item.filename, item.filename)
                measured_in_pass.append(result)
                apply_measures([result], reviewed, measures)
                progress.advance(task)
                if index % CHECKPOINT_SIZE == 0:
                    save_scan_state(
                        profile=profile,
                        deck_name=deck_name,
                        mp3s=mp3s,
                        reviewed=reviewed,
                        measures=measures,
                        batch_size=batch_size,
                        review_all=True,
                    )
        save_scan_state(
            profile=profile,
            deck_name=deck_name,
            mp3s=mp3s,
            reviewed=reviewed,
            measures=measures,
            batch_size=batch_size,
            review_all=True,
        )
        show_flagged_table(
            measured_in_pass,
            title="Marcados de esta revisión",
            empty_message="Esta revisión no marcó ningún MP3.",
        )
        show_batch_totals(
            reviewed_count=len(reviewed),
            pending_count=len(pending_filenames(mp3s, reviewed)),
            flagged_count=sum(
                1 for filename in reviewed if measures.get(filename) and measures[filename].flagged
            ),
            error_count=sum(
                1 for filename in reviewed if measures.get(filename) and measures[filename].error
            ),
        )
    else:
        while True:
            pending_names = pending_filenames(mp3s, reviewed)
            if not pending_names:
                break

            batch = [by_name[name] for name in pending_names[:batch_size]]
            show_batch_header(
                batch_number=batch_number,
                batch_count=len(batch),
                reviewed_count=len(reviewed),
                pending_count=len(pending_names),
            )
            batch_measures = measure_batch(profile, batch, batch_number, folder)
            apply_measures(batch_measures, reviewed, measures)

            # Save the completed batch before asking whether to continue.
            save_scan_state(
                profile=profile,
                deck_name=deck_name,
                mp3s=mp3s,
                reviewed=reviewed,
                measures=measures,
                batch_size=batch_size,
                review_all=False,
            )
            show_flagged_table(
                batch_measures,
                title=f"Marcados de la tanda {batch_number}",
                empty_message="Esta tanda no marcó ningún MP3.",
            )
            pending_after = pending_filenames(mp3s, reviewed)
            show_batch_totals(
                reviewed_count=len(reviewed),
                pending_count=len(pending_after),
                flagged_count=sum(
                    1
                    for filename in reviewed
                    if measures.get(filename) and measures[filename].flagged
                ),
                error_count=sum(
                    1
                    for filename in reviewed
                    if measures.get(filename) and measures[filename].error
                ),
            )

            if not pending_after:
                break
            if choose_continue_or_stop(len(pending_after), batch_size) == "stop":
                stopped = True
                print_muted("La revisión quedó guardada. Puedes retomar otro día.")
                break
            batch_number += 1

    finish_scan(
        profile=profile,
        deck_name=deck_name,
        mp3s=mp3s,
        reviewed=reviewed,
        measures=measures,
        stopped=stopped,
        batch_size=batch_size,
        review_all=review_all,
        copy_after=copy_after,
        media_folder=folder,
        from_input=from_input,
    )


def run_input_scan() -> int:
    """Measure loose MP3 files from input/, write reports, and offer to copy flagged files."""
    folder = ensure_input_dir()
    show_input_folder(relative_to_tool(folder))
    mp3s = list_input_mp3s(folder)
    if not mp3s:
        print_warn("No hay MP3 sueltos en input/. Copia los archivos ahí y vuelve a ejecutar.")
        return 0

    show_input_mp3s(mp3s)
    print_muted("Los originales se quedan en input/.")

    min_silence = choose_min_silence()
    set_min_silence_seconds(min_silence)
    show_min_silence(min_silence)

    try:
        scan_in_batches(
            INPUT_PROFILE,
            INPUT_DECK,
            mp3s,
            media_folder=folder,
            copy_after=True,
            from_input=True,
        )
    except KeyboardInterrupt:
        print_warn(
            "Se detuvo el programa. Si una tanda ya había terminado, ese avance quedó guardado. "
            "Los MP3 de input/ no se movieron."
        )
        print_muted(f"Progreso: {relative_to_tool(progress_path(INPUT_PROFILE, INPUT_DECK))}")
        return 1
    return 0


def run_anki_scan() -> int:
    profiles = list_profiles()
    if not profiles:
        print_error(f"No encontré perfiles en {ANKI_ROOT}.")
        return 1

    if len(profiles) == 1:
        profile = profiles[0]
        show_profile(profile, automatic=True)
    else:
        profile = choose_profile(profiles)
        show_profile(profile, automatic=False)

    ensure_anki_closed(profile)

    collection = collection_path(profile)
    if not collection.is_file():
        print_error(f"No encontré la colección de {profile}.")
        return 1

    try:
        connection = open_collection(collection)
        decks = list_decks(connection)
    except sqlite3.Error as error:
        print_error(f"No pude leer la colección: {error}")
        print_muted("Cierra Anki y vuelve a ejecutar.")
        return 1

    if not decks:
        connection.close()
        print_error("Ese perfil no tiene decks.")
        return 1

    selected = choose_deck_interactive(decks)
    show_deck(selected.human_name)

    scoped = decks_in_scope(decks, selected)
    try:
        mp3s = list_deck_mp3s(
            connection,
            [deck.deck_id for deck in scoped],
            media_dir(profile),
        )
    except sqlite3.Error as error:
        connection.close()
        print_error(f"No pude leer los MP3 del deck: {error}")
        return 1
    connection.close()

    if not mp3s:
        print_warn("Este deck no tiene MP3 en sus notas.")

    min_silence = choose_min_silence()
    set_min_silence_seconds(min_silence)
    show_min_silence(min_silence)

    try:
        scan_in_batches(profile, selected.human_name, mp3s)
    except KeyboardInterrupt:
        print_warn(
            "Se detuvo el programa. Si una tanda ya había terminado, ese avance quedó guardado. "
            "Los MP3 que ya se habían copiado se quedan en la carpeta de trabajo."
        )
        print_muted(f"Progreso: {relative_to_tool(progress_path(profile, selected.human_name))}")
        return 1
    return 0


def main() -> int:
    require_tty()
    show_banner()

    if not ffmpeg_available():
        print_error("Hace falta ffmpeg y ffprobe para medir los silencios.")
        return 1

    source = choose_source()
    if source == "input":
        return run_input_scan()
    return run_anki_scan()


if __name__ == "__main__":
    sys.exit(main())
