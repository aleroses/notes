"""Trim every flagged MP3 from a scan-deck-silence work folder."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from anki_media import copy_mp3_to_raw, search_mp3s
from cut_audio import cut_short_audio
from make_srt import load_whisper_model, make_whisper_srt
from terminal_ui import (
    ask_mp3_name,
    ask_return_batch_to_anki,
    ask_scan_batch_next,
    ask_scan_batch_resume,
    ask_scan_folder,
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


def trimmed_path(work_dir: Path, filename: str) -> Path:
    mp3_path = work_dir / filename
    return output_root_for(work_dir) / mp3_path.stem / mp3_path.name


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


def generate_batch_srts(work_dir: Path, progress: dict) -> None:
    pending = [
        name
        for name, state in progress["files"].items()
        if state.get("copied") and not state.get("srt") and not (work_dir / name).with_suffix(".srt").is_file()
    ]
    already = [
        name
        for name, state in progress["files"].items()
        if state.get("copied") and (work_dir / name).with_suffix(".srt").is_file()
    ]
    for name in already:
        progress["files"][name]["srt"] = True
    save_progress(work_dir, progress)

    if not pending:
        print_muted("Los SRT de esta tanda ya estaban hechos.")
        return

    print_muted(f"Voy a generar {len(pending)} SRT con Whisper.")
    model = load_whisper_model()
    for index, name in enumerate(pending, start=1):
        mp3_path = work_dir / name
        srt_path = mp3_path.with_suffix(".srt")
        print_muted(f"SRT {index}/{len(pending)}: {name}")
        try:
            make_whisper_srt(mp3_path, srt_path, one_cue=True, model=model)
        except RuntimeError as exc:
            progress["files"][name]["error"] = str(exc)
            print_warn(f"No pude crear el SRT de {name}: {exc}")
            save_progress(work_dir, progress)
            continue
        progress["files"][name]["srt"] = True
        progress["files"][name]["error"] = None
        save_progress(work_dir, progress)


def cut_one_file(
    work_dir: Path,
    name: str,
    start_padding: float,
    end_padding: float,
) -> Path:
    mp3_path = work_dir / name
    srt_path = mp3_path.with_suffix(".srt")
    if not mp3_path.is_file() or not srt_path.is_file():
        raise RuntimeError(f"Faltan el MP3 o el SRT de {name}.")
    return cut_short_audio(
        mp3_path,
        srt_path,
        output_root_for(work_dir),
        start_padding,
        end_padding,
    )


def cut_batch_files(
    work_dir: Path,
    progress: dict,
    start_padding: float,
    end_padding: float,
) -> None:
    pending = []
    for name, state in progress["files"].items():
        if not state.get("copied") or not state.get("srt"):
            continue
        if state.get("cut") and trimmed_path(work_dir, name).is_file():
            continue
        pending.append(name)

    if not pending:
        print_muted("Los recortes de esta tanda ya estaban hechos.")
        return

    print_muted(f"Voy a recortar {len(pending)} MP3.")
    for index, name in enumerate(pending, start=1):
        print_muted(f"Corte {index}/{len(pending)}: {name}")
        try:
            cut_one_file(work_dir, name, start_padding, end_padding)
        except RuntimeError as exc:
            progress["files"][name]["cut"] = False
            progress["files"][name]["error"] = str(exc)
            print_warn(f"No pude recortar {name}: {exc}")
            save_progress(work_dir, progress)
            continue
        progress["files"][name]["cut"] = True
        progress["files"][name]["error"] = None
        save_progress(work_dir, progress)


def ready_names(work_dir: Path, progress: dict) -> list[str]:
    names = []
    for name, state in progress["files"].items():
        if state.get("cut") and trimmed_path(work_dir, name).is_file():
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
    start_padding: float,
    end_padding: float,
) -> None:
    mp3_path = ask_mp3_name(lambda query: search_ready_mp3s(work_dir, progress, query))
    srt_path = mp3_path.with_suffix(".srt")
    show_srt(srt_path)
    pause_to_fix_srt(srt_path)
    try:
        output_audio = cut_one_file(
            work_dir,
            mp3_path.name,
            start_padding,
            end_padding,
        )
    except RuntimeError as exc:
        progress["files"][mp3_path.name]["cut"] = False
        progress["files"][mp3_path.name]["error"] = str(exc)
        save_progress(work_dir, progress)
        raise
    progress["files"][mp3_path.name]["cut"] = True
    progress["files"][mp3_path.name]["returned"] = False
    progress["files"][mp3_path.name]["error"] = None
    save_progress(work_dir, progress)
    show_cut_result(output_audio)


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
        status, _destination, _backup = copy_one_cut(
            profile,
            trimmed_path(work_dir, name),
        )
        if status != "copied":
            kept += 1
            state["error"] = "El recorte se quedó en la carpeta de trabajo."
            print_warn(f"{name}: el recorte se quedó en la carpeta de trabajo.")
            save_progress(work_dir, progress)
            continue
        state["returned"] = True
        state["error"] = None
        returned += 1
        print_ok(f"[ok]Copié[/ok] {name}")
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
    cut_batch_files(
        work_dir,
        progress,
        args.start_padding,
        args.end_padding,
    )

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
            recut_one_file(
                work_dir,
                progress,
                args.start_padding,
                args.end_padding,
            )
            continue
        break

    if not ask_return_batch_to_anki():
        show_scan_batch_kept(work_dir)
        return

    from translate_audios import wait_until_anki_closed

    wait_until_anki_closed()
    returned, kept = return_batch_to_anki(work_dir, progress)
    show_scan_batch_returned(work_dir, returned, kept)
