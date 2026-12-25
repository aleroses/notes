"""Trim every flagged MP3 from a scan-deck-silence work folder."""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

from anki_media import copy_mp3_to_raw, search_mp3s
from cut_audio import read_srt_cues
from make_srt import (
    generated_srt_path,
    leftover_generated_srt_path,
    load_whisper_model,
    make_work_srt,
)
from terminal_ui import (
    ask_mp3_name,
    ask_return_batch_to_anki,
    ask_scan_batch_next,
    ask_scan_batch_resume,
    ask_scan_folder,
    ask_scan_line_split,
    ask_which_srt,
    generating_srt,
    pause_scan_multi_phrase,
    pause_to_fix_srt,
    print_muted,
    print_ok,
    print_warn,
    show_cut_result,
    show_scan_batch_banner,
    show_scan_batch_kept,
    show_scan_batch_returned,
    show_scan_batch_summary,
    show_srt,
    show_srt_compare,
)

SCRIPT_DIR = Path(__file__).resolve().parent
SCAN_DATA_DIR = SCRIPT_DIR.parent / "scan-deck-silence" / "data"
BATCH_ROOT = SCRIPT_DIR / "data" / "scan-batches"
REPORT_NAME = "scan-report.json"
PROGRESS_NAME = "batch-progress.json"


def folder_slug(name: str) -> str:
    """Make a profile or deck name safe for a folder path."""
    slug = name.replace("::", "-").replace("/", "-").replace("\\", "-")
    slug = "-".join(part for part in slug.split() if part)
    return slug or "unnamed"


def safe_mp3_name(filename: str) -> str | None:
    name = Path(filename).name
    if name != filename or not name.lower().endswith(".mp3"):
        return None
    if name in {".", ".."}:
        return None
    return name


def work_dir_for(profile: str, deck: str) -> Path:
    return BATCH_ROOT / folder_slug(profile) / folder_slug(deck)


def output_root_for(work_dir: Path) -> Path:
    return work_dir / "output"


def scan_tsv_path(work_dir: Path) -> Path:
    return output_root_for(work_dir) / f"{work_dir.name}_anki.tsv"


def scan_zip_path(work_dir: Path) -> Path:
    return output_root_for(work_dir) / f"{work_dir.name}_package.zip"


def trimmed_path(work_dir: Path, filename: str) -> Path:
    outputs = cut_outputs(work_dir, filename)
    if outputs:
        return outputs[0]
    return output_root_for(work_dir) / filename


def line_cut_paths(root: Path, stem: str) -> list[Path]:
    if not root.is_dir():
        return []
    prefix = f"{stem}_Line_"
    return sorted(
        (
            path for path in root.iterdir()
            if path.is_file()
            and path.suffix.lower() == ".mp3"
            and path.name.startswith(prefix)
        ),
        key=lambda path: path.name.casefold(),
    )


def cut_outputs(work_dir: Path, filename: str) -> list[Path]:
    root = output_root_for(work_dir)
    found = []
    loose = root / filename
    if loose.is_file():
        found.append(loose)
    found.extend(line_cut_paths(root, Path(filename).stem))
    folder = root / Path(filename).stem
    if folder.is_dir():
        found.extend(
            sorted(
                (
                    path for path in folder.iterdir()
                    if path.is_file() and path.suffix.lower() == ".mp3"
                ),
                key=lambda path: path.name.casefold(),
            )
        )
    return found


def clear_scan_cut(work_dir: Path, filename: str) -> None:
    """Remove the previous cut of one scan file, including the old per-file folder."""
    root = output_root_for(work_dir)
    stem = Path(filename).stem
    folder = root / stem
    if folder.is_dir():
        shutil.rmtree(folder)
    loose = root / filename
    if loose.is_file():
        loose.unlink()
    for path in line_cut_paths(root, stem):
        path.unlink()


def read_tsv_rows(tsv_path: Path) -> list[list[str]]:
    if not tsv_path.is_file():
        return []
    with tsv_path.open(encoding="utf-8", newline="") as handle:
        return [row for row in csv.reader(handle, delimiter="\t") if row]


def old_file_tsv_path(work_dir: Path, filename: str) -> Path:
    stem = Path(filename).stem
    return output_root_for(work_dir) / stem / f"{stem}_anki.tsv"


def migrate_old_scan_layout(work_dir: Path, progress: dict) -> bool:
    """Move an old per-file scan result into the shared output folder."""
    root = output_root_for(work_dir)
    if not root.is_dir():
        return False
    moved = False
    for name, state in progress.get("files", {}).items():
        folder = root / Path(name).stem
        if not folder.is_dir():
            continue
        for mp3_path in sorted(
            (
                path for path in folder.iterdir()
                if path.is_file() and path.suffix.lower() == ".mp3"
            ),
            key=lambda path: path.name.casefold(),
        ):
            destination = root / mp3_path.name
            if destination.exists():
                raise RuntimeError(
                    f"No pude juntar {mp3_path.name}: ya existe en {root}."
                )
            mp3_path.replace(destination)
            moved = True
        if not state.get("rows"):
            rows = read_tsv_rows(old_file_tsv_path(work_dir, name))
            if rows:
                state["rows"] = rows
        shutil.rmtree(folder)
        moved = True
    if moved:
        save_progress(work_dir, progress)
    return moved


def scan_tsv_rows(progress: dict) -> list[list[str]]:
    rows = []
    for state in progress.get("files", {}).values():
        if not state.get("cut") or state.get("error"):
            continue
        file_rows = state.get("rows")
        if isinstance(file_rows, list):
            rows.extend(file_rows)
    return rows


def inferred_scan_outputs(work_dir: Path, progress: dict) -> tuple[bool, str, bool]:
    saved = progress.get("outputs")
    if isinstance(saved, dict) and "tsv" in saved and "zip" in saved:
        return bool(saved["tsv"]), str(saved.get("translator") or "none"), bool(saved["zip"])
    root = output_root_for(work_dir)
    create_tsv = scan_tsv_path(work_dir).is_file()
    create_zip = scan_zip_path(work_dir).is_file()
    if root.is_dir():
        for name in progress.get("files", {}):
            stem = Path(name).stem
            folder = root / stem
            if (folder / f"{stem}_anki.tsv").is_file():
                create_tsv = True
            if (folder / f"{stem}_package.zip").is_file():
                create_zip = True
    return create_tsv, "none", create_zip


def finish_scan_outputs(work_dir: Path, progress: dict) -> None:
    """Write the shared scan result: loose MP3s, one TSV, and one optional ZIP."""
    from anki_export import write_tsv, write_zip

    create_tsv, _kind, create_zip = inferred_scan_outputs(work_dir, progress)
    migrate_old_scan_layout(work_dir, progress)
    if not create_tsv and scan_tsv_rows(progress):
        create_tsv = True
    root = output_root_for(work_dir)
    if not root.is_dir():
        return
    tsv_path = None
    if create_tsv:
        tsv_path = scan_tsv_path(work_dir)
        write_tsv(tsv_path, scan_tsv_rows(progress))
        print_ok(f"[ok]TSV del lote[/ok] {tsv_path}")
    zip_path = scan_zip_path(work_dir)
    if create_zip:
        write_zip(zip_path, root, tsv_path)
        print_ok(f"[ok]ZIP del lote[/ok] {zip_path}")
    elif zip_path.is_file():
        zip_path.unlink()
    if any(cut_outputs(work_dir, name) for name in progress.get("files", {})):
        print_ok(f"[ok]El lote quedó en[/ok] {root}")


def progress_path(work_dir: Path) -> Path:
    return work_dir / PROGRESS_NAME


def load_json(path: Path) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"No pude leer {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"{path.name} no tiene el formato esperado.")
    return payload


def save_progress(work_dir: Path, payload: dict) -> None:
    work_dir.mkdir(parents=True, exist_ok=True)
    progress_path(work_dir).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def load_progress(work_dir: Path) -> dict | None:
    path = progress_path(work_dir)
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    return payload


def read_scan_report(scan_dir: Path) -> dict:
    report_path = scan_dir / REPORT_NAME
    if not report_path.is_file():
        raise RuntimeError(
            f"No encontré {REPORT_NAME} en {scan_dir}."
        )
    payload = load_json(report_path)
    profile = str(payload.get("profile") or "").strip()
    deck = str(payload.get("deck") or "").strip()
    flagged = payload.get("flagged")
    if not profile or not deck:
        raise RuntimeError(f"{REPORT_NAME} no trae perfil y deck.")
    if not isinstance(flagged, list):
        raise RuntimeError(f"{REPORT_NAME} no trae la lista de MP3 marcados.")
    names = []
    for item in flagged:
        name = safe_mp3_name(str(item))
        if name is None:
            continue
        names.append(name)
    payload["profile"] = profile
    payload["deck"] = deck
    payload["flagged"] = names
    return payload


def copied_flagged_mp3s(scan_dir: Path, flagged: list[str]) -> list[str]:
    found = []
    for name in flagged:
        if (scan_dir / name).is_file():
            found.append(name)
    return found


def list_scan_folders(scan_data_dir: Path = SCAN_DATA_DIR) -> list[Path]:
    if not scan_data_dir.is_dir():
        return []

    folders = []
    for profile_dir in sorted(scan_data_dir.iterdir(), key=lambda path: path.name.casefold()):
        if not profile_dir.is_dir() or profile_dir.name.startswith("."):
            continue
        for deck_dir in sorted(profile_dir.iterdir(), key=lambda path: path.name.casefold()):
            if not deck_dir.is_dir() or deck_dir.name.startswith("."):
                continue
            report_path = deck_dir / REPORT_NAME
            if not report_path.is_file():
                continue
            try:
                report = read_scan_report(deck_dir)
            except RuntimeError:
                continue
            if copied_flagged_mp3s(deck_dir, report["flagged"]):
                folders.append(deck_dir)
    return folders


def resolve_scan_dir(raw_value: str | None) -> Path:
    if raw_value:
        scan_dir = Path(raw_value).expanduser().resolve()
        if not scan_dir.is_dir():
            raise RuntimeError(f"No encuentro la carpeta del scan: {scan_dir}")
        return scan_dir

    folders = list_scan_folders()
    if not folders:
        raise RuntimeError(
            "No encontré carpetas de scan-deck-silence con MP3 copiados.\n"
            "Copia primero los marcados y vuelve a ejecutar."
        )
    labels = []
    for folder in folders:
        try:
            label = str(folder.relative_to(SCAN_DATA_DIR))
        except ValueError:
            label = str(folder)
        labels.append(label)
    choice = ask_scan_folder(labels)
    return folders[labels.index(choice)]


def empty_file_state() -> dict:
    return {
        "copied": False,
        "srt": False,
        "split": None,
        "cut": False,
        "returned": False,
        "error": None,
    }


def new_progress(scan_dir: Path, report: dict) -> dict:
    files = {name: empty_file_state() for name in report["flagged"]}
    return {
        "scan_dir": str(scan_dir),
        "profile": report["profile"],
        "deck": report["deck"],
        "files": files,
    }


def clear_work_dir(work_dir: Path) -> None:
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)


def prepare_progress(scan_dir: Path, report: dict, work_dir: Path) -> dict | None:
    saved = load_progress(work_dir)
    if saved is None:
        work_dir.mkdir(parents=True, exist_ok=True)
        progress = new_progress(scan_dir, report)
        save_progress(work_dir, progress)
        return progress

    complete = all(
        item.get("returned") or item.get("error")
        for item in saved.get("files", {}).values()
    ) and bool(saved.get("files"))
    choice = ask_scan_batch_resume(complete)
    if choice == "Salir":
        return None
    if choice == "Empezar de nuevo":
        clear_work_dir(work_dir)
        progress = new_progress(scan_dir, report)
        save_progress(work_dir, progress)
        return progress
    return saved


def copy_batch_files(scan_dir: Path, work_dir: Path, progress: dict) -> None:
    for name, state in progress["files"].items():
        source = scan_dir / name
        destination = work_dir / name
        if destination.is_file():
            state["copied"] = True
            state["error"] = None
            continue
        if not source.is_file():
            state["copied"] = False
            state["error"] = "No está copiado en la carpeta del scan."
            print_warn(f"Falta {name} en la carpeta del scan.")
            continue
        copy_mp3_to_raw(source, work_dir)
        state["copied"] = True
        state["error"] = None
        print_ok(f"[ok]Copié[/ok] {name}")
    save_progress(work_dir, progress)


def choose_scan_work_srt(mp3_path: Path, model) -> Path:
    work_srt = mp3_path.with_suffix(".srt")
    generated = generated_srt_path(mp3_path)
    leftover = leftover_generated_srt_path(mp3_path)
    if generated.exists():
        generated.unlink()
    if leftover.exists():
        leftover.unlink()

    with generating_srt():
        make_work_srt(mp3_path, generated, model=model)

    if work_srt.is_file():
        print_muted("Ya había un SRT. Compara el anterior con el nuevo y elige cuál usar.")
        show_srt_compare(work_srt, generated)
        choice = ask_which_srt()
        if choice.endswith("nuevo"):
            generated.replace(work_srt)
        else:
            generated.unlink()
        return work_srt

    generated.replace(work_srt)
    show_srt(work_srt)
    return work_srt


def decide_scan_split(work_dir: Path, name: str, progress: dict) -> None:
    state = progress["files"][name]
    if state.get("split") in {"keep", "lines"}:
        return
    srt_path = (work_dir / name).with_suffix(".srt")
    cues = read_srt_cues(srt_path)
    if len(cues) <= 1:
        state["split"] = "keep"
        save_progress(work_dir, progress)
        return
    pause_scan_multi_phrase(work_dir / name, srt_path, len(cues))
    state["split"] = ask_scan_line_split(name)
    save_progress(work_dir, progress)


def generate_batch_srts(work_dir: Path, progress: dict) -> None:
    pending = [
        name
        for name, state in progress["files"].items()
        if state.get("copied") and not state.get("srt")
    ]
    if not pending:
        print_muted("Los SRT de esta tanda ya estaban hechos.")
    else:
        print_muted(f"Voy a generar {len(pending)} SRT de trabajo con Whisper.")
        model = load_whisper_model()
        for index, name in enumerate(pending, start=1):
            mp3_path = work_dir / name
            print_muted(f"SRT {index}/{len(pending)}: {name}")
            try:
                choose_scan_work_srt(mp3_path, model)
            except RuntimeError as exc:
                progress["files"][name]["error"] = str(exc)
                print_warn(f"No pude crear el SRT de {name}: {exc}")
                save_progress(work_dir, progress)
                continue
            progress["files"][name]["srt"] = True
            progress["files"][name]["error"] = None
            save_progress(work_dir, progress)

    for name, state in progress["files"].items():
        if not state.get("copied") or not state.get("srt"):
            continue
        if state.get("cut") and state.get("split") not in {"keep", "lines"}:
            state["split"] = "keep"
            save_progress(work_dir, progress)
            continue
        decide_scan_split(work_dir, name, progress)


def batch_output_choices(work_dir: Path, progress: dict) -> tuple[bool, str, bool]:
    saved = progress.get("outputs")
    if isinstance(saved, dict) and "tsv" in saved and "zip" in saved:
        return bool(saved["tsv"]), str(saved.get("translator") or "none"), bool(saved["zip"])
    from translate_audios import resolve_guided_outputs

    create_tsv, kind, create_zip = resolve_guided_outputs()
    progress["outputs"] = {
        "tsv": create_tsv,
        "translator": kind,
        "zip": create_zip,
    }
    save_progress(work_dir, progress)
    return create_tsv, kind, create_zip


def cut_one_file(
    work_dir: Path,
    name: str,
    start_padding: float,
    end_padding: float,
    create_tsv: bool,
    engine: dict,
    args,
) -> tuple[list[Path], list[list[str]], int]:
    from anki_export import cut_audio_name
    from cut_audio import cut_clip, padded_bounds, read_srt_bounds
    from make_srt import audio_duration
    from translate_audios import translate_jobs

    if start_padding < 0 or end_padding < 0:
        raise RuntimeError("Los márgenes tienen que ser 0 o mayores.")

    mp3_path = work_dir / name
    srt_path = mp3_path.with_suffix(".srt")
    if not mp3_path.is_file() or not srt_path.is_file():
        raise RuntimeError(f"Faltan el MP3 o el SRT de {name}.")

    cues = read_srt_cues(srt_path)
    split = progress_split(work_dir, name)
    use_lines = len(cues) > 1 and split == "lines"
    output_root = output_root_for(work_dir)
    output_root.mkdir(parents=True, exist_ok=True)
    clear_scan_cut(work_dir, name)
    duration = audio_duration(mp3_path)
    jobs = []
    if use_lines:
        cue_count = len(cues)
        for cue in cues:
            start, end = padded_bounds(
                cue["start"],
                cue["end"],
                duration,
                start_padding,
                end_padding,
            )
            audio_name = cut_audio_name(mp3_path.stem, cue["index"], cue_count)
            output_audio = output_root / audio_name
            if output_audio.exists():
                raise RuntimeError(
                    f"El lote ya tiene {audio_name}. "
                    "Dos audios no pueden dejar el mismo nombre de corte."
                )
            cut_clip(mp3_path, start, end - start, output_audio)
            jobs.append({
                "index": cue["index"],
                "text": cue["text"],
                "audio_name": audio_name,
                "audio_path": output_audio,
            })
    else:
        cue_start, cue_end = read_srt_bounds(srt_path)
        start, end = padded_bounds(
            cue_start,
            cue_end,
            duration,
            start_padding,
            end_padding,
        )
        output_audio = output_root / mp3_path.name
        if output_audio.exists():
            raise RuntimeError(
                f"El lote ya tiene {output_audio.name}. "
                "Dos audios no pueden dejar el mismo nombre de corte."
            )
        cut_clip(mp3_path, start, end - start, output_audio)
        jobs.append({
            "index": 1,
            "text": cues[0]["text"],
            "audio_name": output_audio.name,
            "audio_path": output_audio,
        })

    rows: list[list[str]] = []
    failed = 0
    if create_tsv:
        rows, failed = translate_jobs(engine, jobs, args.source, args.target)
    return [job["audio_path"] for job in jobs], rows, failed


def progress_split(work_dir: Path, name: str) -> str:
    progress = load_progress(work_dir) or {}
    state = progress.get("files", {}).get(name, {})
    split = state.get("split")
    if split in {"keep", "lines"}:
        return split
    return "keep"


def cut_batch_files(
    work_dir: Path,
    progress: dict,
    args,
) -> None:
    pending = []
    for name, state in progress["files"].items():
        if not state.get("copied") or not state.get("srt"):
            continue
        if state.get("cut") and cut_outputs(work_dir, name):
            continue
        pending.append(name)

    if not pending:
        print_muted("Los recortes de esta tanda ya estaban hechos.")
        finish_scan_outputs(work_dir, progress)
        return

    create_tsv, kind, _create_zip = batch_output_choices(work_dir, progress)
    from translate_audios import build_guided_engine

    engine = build_guided_engine(args, kind)
    print_muted(f"Voy a recortar {len(pending)} MP3.")
    failed = 0
    for index, name in enumerate(pending, start=1):
        print_muted(f"Corte {index}/{len(pending)}: {name}")
        try:
            _outputs, rows, file_failed = cut_one_file(
                work_dir,
                name,
                args.start_padding,
                args.end_padding,
                create_tsv,
                engine,
                args,
            )
        except RuntimeError as exc:
            progress["files"][name]["cut"] = False
            progress["files"][name]["error"] = str(exc)
            print_warn(f"No pude recortar {name}: {exc}")
            save_progress(work_dir, progress)
            continue
        progress["files"][name]["cut"] = True
        progress["files"][name]["rows"] = rows
        progress["files"][name]["error"] = None
        failed += file_failed
        save_progress(work_dir, progress)
    if failed:
        print_warn(f"Líneas sin traducción: {failed}")
    finish_scan_outputs(work_dir, progress)


def ready_names(work_dir: Path, progress: dict) -> list[str]:
    names = []
    for name, state in progress["files"].items():
        if state.get("cut") and cut_outputs(work_dir, name):
            names.append(name)
    return names


def skipped_count(progress: dict) -> int:
    return sum(1 for state in progress["files"].values() if state.get("error"))


def search_ready_mp3s(work_dir: Path, progress: dict, query: str) -> list[Path]:
    ready = set(ready_names(work_dir, progress))
    matches = []
    for path in search_mp3s(work_dir, query):
        if path.name in ready:
            matches.append(path)
    return matches


def recut_one_file(
    work_dir: Path,
    progress: dict,
    args,
) -> None:
    mp3_path = ask_mp3_name(lambda query: search_ready_mp3s(work_dir, progress, query))
    srt_path = mp3_path.with_suffix(".srt")
    show_srt(srt_path)
    pause_to_fix_srt(srt_path)
    progress["files"][mp3_path.name]["split"] = None
    decide_scan_split(work_dir, mp3_path.name, progress)
    create_tsv, kind, _create_zip = batch_output_choices(work_dir, progress)
    from translate_audios import build_guided_engine

    engine = build_guided_engine(args, kind)
    try:
        outputs, rows, _failed = cut_one_file(
            work_dir,
            mp3_path.name,
            args.start_padding,
            args.end_padding,
            create_tsv,
            engine,
            args,
        )
    except RuntimeError as exc:
        progress["files"][mp3_path.name]["cut"] = False
        progress["files"][mp3_path.name]["error"] = str(exc)
        save_progress(work_dir, progress)
        raise
    progress["files"][mp3_path.name]["cut"] = True
    progress["files"][mp3_path.name]["rows"] = rows
    progress["files"][mp3_path.name]["returned"] = False
    progress["files"][mp3_path.name]["error"] = None
    save_progress(work_dir, progress)
    finish_scan_outputs(work_dir, progress)
    show_cut_result(outputs[0])


def return_batch_to_anki(work_dir: Path, progress: dict) -> tuple[int, int]:
    from translate_audios import copy_one_cut

    returned = 0
    kept = 0
    profile = progress["profile"]
    for name in ready_names(work_dir, progress):
        state = progress["files"][name]
        if state.get("returned"):
            returned += 1
            continue
        copied_all = True
        for output_mp3 in cut_outputs(work_dir, name):
            status, _destination, _backup = copy_one_cut(profile, output_mp3)
            if status != "copied":
                copied_all = False
                print_warn(f"{output_mp3.name}: el recorte se quedó en la carpeta de trabajo.")
            else:
                print_ok(f"[ok]Copié[/ok] {output_mp3.name}")
        if not copied_all:
            kept += 1
            state["error"] = "El recorte se quedó en la carpeta de trabajo."
            save_progress(work_dir, progress)
            continue
        state["returned"] = True
        state["error"] = None
        returned += 1
        save_progress(work_dir, progress)
    return returned, kept


def run_scan_batch_flow(args) -> None:
    show_scan_batch_banner()
    scan_dir = resolve_scan_dir(args.from_scan)
    report = read_scan_report(scan_dir)
    if not report["flagged"]:
        raise RuntimeError("Ese informe no tiene MP3 marcados.")

    work_dir = work_dir_for(report["profile"], report["deck"])
    progress = prepare_progress(scan_dir, report, work_dir)
    if progress is None:
        print_muted("No cambié nada.")
        return

    copy_batch_files(scan_dir, work_dir, progress)
    generate_batch_srts(work_dir, progress)
    cut_batch_files(work_dir, progress, args)

    while True:
        ready = ready_names(work_dir, progress)
        show_scan_batch_summary(
            progress["profile"],
            progress["deck"],
            work_dir,
            len(progress["files"]),
            len(ready),
            skipped_count(progress),
        )
        if not ready:
            raise RuntimeError("No quedó ningún recorte para revisar.")

        choice = ask_scan_batch_next()
        if choice == "Parar y guardar":
            save_progress(work_dir, progress)
            print_muted("Guardé el avance. Anki no cambia.")
            return
        if choice == "Corregir un archivo":
            recut_one_file(work_dir, progress, args)
            continue
        break

    if not ask_return_batch_to_anki():
        show_scan_batch_kept(work_dir)
        return

    from translate_audios import wait_until_anki_closed

    wait_until_anki_closed()
    returned, kept = return_batch_to_anki(work_dir, progress)
    show_scan_batch_returned(work_dir, returned, kept)
