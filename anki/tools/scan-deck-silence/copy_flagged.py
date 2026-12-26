"""Copy flagged MP3 files into the deck work folder without changing Anki."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from report_writer import report_dir

COPY_STATUSES = {
    "copied",
    "not_copied",
    "cancelled",
    "nothing_to_copy",
    "waiting",
}


@dataclass(frozen=True)
class CopyItem:
    filename: str
    status: str
    destination: str | None
    error: str | None = None


@dataclass(frozen=True)
class CopyReport:
    status: str
    destination: str
    copied_count: int
    skipped_count: int
    error_count: int
    items: tuple[CopyItem, ...]


def work_destination(profile: str, deck_name: str) -> Path:
    return report_dir(profile, deck_name)


def existing_flagged_copies(profile: str, deck_name: str, filenames: list[str]) -> list[str]:
    """Return flagged names that already have a file in the work folder."""
    destination = work_destination(profile, deck_name)
    found: list[str] = []
    for filename in filenames:
        safe_name = _safe_mp3_name(filename)
        if safe_name is None:
            continue
        if (destination / safe_name).is_file():
            found.append(filename)
    return found


def waiting_copy_report(profile: str, deck_name: str) -> CopyReport:
    return _empty_report("waiting", profile, deck_name)


def nothing_to_copy_report(profile: str, deck_name: str) -> CopyReport:
    return _empty_report("nothing_to_copy", profile, deck_name)


def declined_copy_report(profile: str, deck_name: str, filenames: list[str]) -> CopyReport:
    return _status_report("not_copied", profile, deck_name, filenames, "not_copied")


def cancelled_copy_report(profile: str, deck_name: str, filenames: list[str]) -> CopyReport:
    return _status_report("cancelled", profile, deck_name, filenames, "cancelled")


def copy_flagged_files(
    *,
    profile: str,
    deck_name: str,
    media_folder: Path,
    filenames: list[str],
    replace_existing: bool,
    on_progress=None,
    source_name: str = "collection.media",
) -> CopyReport:
    """Copy flagged MP3s into the work folder and leave the originals."""
    destination = work_destination(profile, deck_name)
    destination.mkdir(parents=True, exist_ok=True)
    media_root = media_folder.resolve()
    items: list[CopyItem] = []

    for index, filename in enumerate(filenames, start=1):
        items.append(
            _copy_one(
                filename=filename,
                media_root=media_root,
                destination=destination,
                replace_existing=replace_existing,
                source_name=source_name,
            )
        )
        if on_progress is not None:
            on_progress(index, len(filenames), filename)

    return CopyReport(
        status="copied",
        destination=str(destination),
        copied_count=sum(1 for item in items if item.status == "copied"),
        skipped_count=sum(1 for item in items if item.status == "skipped"),
        error_count=sum(1 for item in items if item.status == "error"),
        items=tuple(items),
    )


def copy_report_payload(report: CopyReport) -> dict:
    return {
        "status": report.status,
        "destination": report.destination,
        "copied_count": report.copied_count,
        "skipped_count": report.skipped_count,
        "error_count": report.error_count,
        "items": [
            {
                "filename": item.filename,
                "status": item.status,
                "destination": item.destination,
                "error": item.error,
            }
            for item in report.items
        ],
    }


def _copy_one(
    *,
    filename: str,
    media_root: Path,
    destination: Path,
    replace_existing: bool,
    source_name: str = "collection.media",
) -> CopyItem:
    safe_name = _safe_mp3_name(filename)
    if safe_name is None:
        return CopyItem(filename, "error", None, "nombre de archivo no válido")

    source = (media_root / safe_name).resolve()
    target = destination / safe_name
    if not _is_inside(source, media_root):
        return CopyItem(filename, "error", None, f"el origen queda fuera de {source_name}")
    if not source.is_file():
        return CopyItem(filename, "error", None, f"el original ya no está en {source_name}")
    if target.is_file() and not replace_existing:
        return CopyItem(filename, "skipped", str(target), None)

    temporary = target.with_name(target.name + ".copying")
    try:
        shutil.copy2(source, temporary)
        temporary.replace(target)
    except OSError as error:
        if temporary.exists():
            temporary.unlink()
        return CopyItem(filename, "error", None, str(error))

    if not source.is_file():
        return CopyItem(filename, "error", str(target), "el original desapareció durante la copia")
    if not target.is_file() or target.stat().st_size != source.stat().st_size:
        return CopyItem(filename, "error", str(target), "la copia no coincide con el original")
    return CopyItem(filename, "copied", str(target), None)


def _safe_mp3_name(filename: str) -> str | None:
    name = Path(filename).name
    if name != filename or name in {"", ".", ".."}:
        return None
    if not name.lower().endswith(".mp3"):
        return None
    return name


def _is_inside(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder)
    except ValueError:
        return False
    return True


def _empty_report(status: str, profile: str, deck_name: str) -> CopyReport:
    return CopyReport(
        status=status,
        destination=str(work_destination(profile, deck_name)),
        copied_count=0,
        skipped_count=0,
        error_count=0,
        items=(),
    )


def _status_report(
    status: str,
    profile: str,
    deck_name: str,
    filenames: list[str],
    item_status: str,
) -> CopyReport:
    destination = work_destination(profile, deck_name)
    items = tuple(
        CopyItem(filename, item_status, None, None) for filename in filenames
    )
    return CopyReport(
        status=status,
        destination=str(destination),
        copied_count=0,
        skipped_count=0,
        error_count=0,
        items=items,
    )
