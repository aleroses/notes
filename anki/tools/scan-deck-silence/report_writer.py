"""Write the stage reports and scan progress for one profile and deck."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from anki_collection import Mp3Ref
from silence_detect import NOISE_DB, SilenceMeasure, current_min_silence_seconds

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / "data"
DEFAULT_BATCH_SIZE = 10
CHECKPOINT_SIZE = 10
PROGRESS_NAME = "scan-progress.json"


def folder_slug(name: str) -> str:
    """Make a profile or deck name safe for a folder path."""
    slug = name.replace("::", "-").replace("/", "-").replace("\\", "-")
    slug = "-".join(part for part in slug.split() if part)
    return slug or "unnamed"


def report_dir(profile: str, deck_name: str) -> Path:
    return DATA_DIR / folder_slug(profile) / folder_slug(deck_name)


def progress_path(profile: str, deck_name: str) -> Path:
    return report_dir(profile, deck_name) / PROGRESS_NAME


def load_progress(profile: str, deck_name: str) -> dict | None:
    """Return saved progress, or None when it is missing or unreadable."""
    path = progress_path(profile, deck_name)
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    if payload.get("profile") != profile or payload.get("deck") != deck_name:
        return None
    return payload


def progress_is_corrupt(profile: str, deck_name: str) -> bool:
    path = progress_path(profile, deck_name)
    return path.is_file() and load_progress(profile, deck_name) is None


def clear_progress(profile: str, deck_name: str) -> None:
    """Delete only this deck's saved progress."""
    path = progress_path(profile, deck_name)
    if path.is_file():
        path.unlink()


def measures_from_progress(payload: dict) -> dict[str, SilenceMeasure]:
    raw_measures = payload.get("measures")
    if not isinstance(raw_measures, dict):
        return {}

    measures: dict[str, SilenceMeasure] = {}
    for filename, item in raw_measures.items():
        if not isinstance(filename, str) or not isinstance(item, dict):
            continue
        measures[filename] = SilenceMeasure(
            filename=filename,
            duration=_optional_float(item.get("duration")),
            leading_silence=float(item.get("leading_silence") or 0.0),
            trailing_silence=float(item.get("trailing_silence") or 0.0),
            flagged=bool(item.get("flagged")),
            error=item.get("error") if isinstance(item.get("error"), str) else None,
        )
    return measures


def reviewed_from_progress(payload: dict) -> list[str]:
    reviewed = payload.get("reviewed")
    if not isinstance(reviewed, list):
        return []
    names: list[str] = []
    seen: set[str] = set()
    for item in reviewed:
        if not isinstance(item, str) or item in seen:
            continue
        seen.add(item)
        names.append(item)
    return names


def progress_matches_settings(payload: dict) -> bool:
    """Return True when saved measures used the current silence settings."""
    return (
        payload.get("noise_db") == NOISE_DB
        and payload.get("min_silence_seconds") == current_min_silence_seconds()
    )


def write_progress(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    reviewed: list[str],
    measures: dict[str, SilenceMeasure],
    batch_size: int,
    review_all: bool,
) -> Path:
    """Save completed batches so a later run can skip reviewed files."""
    output_dir = report_dir(profile, deck_name)
    output_dir.mkdir(parents=True, exist_ok=True)

    pending = pending_filenames(mp3s, reviewed)
    current_measures = {
        filename: measures[filename]
        for filename in reviewed
        if filename in measures
    }
    flagged = [
        filename
        for filename in reviewed
        if filename in current_measures and current_measures[filename].flagged
    ]
    payload = {
        "stage": 3,
        "profile": profile,
        "deck": deck_name,
        "updated_at": _now(),
        "batch_size": batch_size,
        "review_all": review_all,
        "noise_db": NOISE_DB,
        "min_silence_seconds": current_min_silence_seconds(),
        "silence_checked": not pending,
        "reviewed_count": len(reviewed),
        "pending_count": len(pending),
        "flagged_count": len(flagged),
        "reviewed": reviewed,
        "pending": pending,
        "flagged": flagged,
        "measures": {
            filename: _measure_payload(current_measures[filename])
            for filename in reviewed
            if filename in current_measures
        },
    }
    path = progress_path(profile, deck_name)
    _atomic_write(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return path


def write_reports(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    reviewed: list[str],
    measures: dict[str, SilenceMeasure],
    batch_size: int,
    review_all: bool,
    copy_report: dict | None = None,
) -> tuple[Path, Path]:
    """Replace the JSON and Markdown reports for this profile and deck."""
    output_dir = report_dir(profile, deck_name)
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_at = _now()
    missing = [item.filename for item in mp3s if not item.exists]
    pending = pending_filenames(mp3s, reviewed)
    reviewed_set = set(reviewed)
    measured = [
        measures[filename]
        for filename in reviewed
        if filename in measures
    ]
    flagged = [item for item in measured if item.flagged]
    errors = [item.filename for item in measured if item.error]
    payload = {
        "stage": 3,
        "profile": profile,
        "deck": deck_name,
        "generated_at": generated_at,
        "silence_checked": not pending,
        "batch_size": batch_size,
        "review_all": review_all,
        "noise_db": NOISE_DB,
        "min_silence_seconds": current_min_silence_seconds(),
        "mp3_count": len(mp3s),
        "measured_count": len(measured),
        "reviewed_count": len(reviewed),
        "pending_count": len(pending),
        "flagged_count": len(flagged),
        "missing_count": len(missing),
        "error_count": len(errors),
        "flagged": [item.filename for item in flagged],
        "pending": pending,
        "mp3s": [
            _mp3_payload(item, measures.get(item.filename), item.filename in reviewed_set)
            for item in mp3s
        ],
        "copy": copy_report,
    }

    json_path = output_dir / "scan-report.json"
    md_path = output_dir / "scan-report.md"
    _atomic_write(json_path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    _atomic_write(md_path, _markdown_report(payload))
    return json_path, md_path


def pending_filenames(mp3s: list[Mp3Ref], reviewed: list[str]) -> list[str]:
    reviewed_set = set(reviewed)
    return [
        item.filename
        for item in mp3s
        if item.exists and item.filename not in reviewed_set
    ]


def reconcile_reviewed(mp3s: list[Mp3Ref], reviewed: list[str]) -> list[str]:
    """Keep reviewed names that still belong to this deck."""
    current = {item.filename for item in mp3s}
    return [filename for filename in reviewed if filename in current]


def _measure_payload(measure: SilenceMeasure) -> dict:
    return {
        "duration": _round(measure.duration),
        "leading_silence": _round(measure.leading_silence),
        "trailing_silence": _round(measure.trailing_silence),
        "flagged": measure.flagged,
        "error": measure.error,
    }


def _mp3_payload(
    item: Mp3Ref,
    measure: SilenceMeasure | None,
    reviewed: bool,
) -> dict:
    payload = {
        "filename": item.filename,
        "exists": item.exists,
        "reviewed": reviewed,
        "duration": None,
        "leading_silence": None,
        "trailing_silence": None,
        "flagged": False,
        "error": None,
    }
    if measure is None:
        return payload
    payload.update(
        {
            "duration": _round(measure.duration),
            "leading_silence": _round(measure.leading_silence),
            "trailing_silence": _round(measure.trailing_silence),
            "flagged": measure.flagged,
            "error": measure.error,
        }
    )
    return payload


def _round(value: float | None) -> float | None:
    if value is None:
        return None
    return round(value, 3)


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _atomic_write(path: Path, text: str) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _markdown_report(payload: dict) -> str:
    complete = "sí" if payload["silence_checked"] else "no"
    min_silence = payload["min_silence_seconds"]
    batch_label = "todo de una vez" if payload.get("review_all") else f"`{payload['batch_size']}` MP3"
    lines = [
        "# Informe de silencios del deck",
        "",
        f"- Perfil: `{payload['profile']}`",
        f"- Deck: `{payload['deck']}`",
        f"- Fecha: `{payload['generated_at']}`",
        f"- Revisión completa: {complete}",
        f"- MP3 encontrados: {payload['mp3_count']}",
        f"- MP3 revisados: {payload['reviewed_count']}",
        f"- MP3 pendientes: {payload['pending_count']}",
        f"- MP3 medidos: {payload['measured_count']}",
        f"- MP3 marcados: {payload['flagged_count']}",
        f"- MP3 faltantes: {payload['missing_count']}",
        f"- Errores de medición: {payload['error_count']}",
        f"- Tanda: {batch_label}",
        f"- Ruido: `{payload['noise_db']}dB`",
        f"- Silencio mínimo: `{min_silence}` segundos",
        f"- Criterio: {min_silence} segundos o más al inicio o al final. El silencio del medio no marca.",
        "",
    ]
    lines.extend(_copy_summary_lines(payload.get("copy")))
    lines.extend(["## Marcados", ""])
    flagged_rows = [item for item in payload["mp3s"] if item["flagged"]]
    copy_by_name = _copy_status_by_name(payload.get("copy"))
    if not flagged_rows:
        lines.append(
            f"Ningún MP3 revisado tiene {min_silence} segundos o más de silencio al inicio o al final."
        )
        lines.append("")
    else:
        if copy_by_name:
            lines.extend(
                [
                    "| Archivo | Duración | Inicio | Final | Copia |",
                    "| --- | --- | --- | --- | --- |",
                ]
            )
        else:
            lines.extend(
                [
                    "| Archivo | Duración | Inicio | Final |",
                    "| --- | --- | --- | --- |",
                ]
            )
        for item in flagged_rows:
            if copy_by_name:
                lines.append(
                    "| `{filename}` | {duration} | {leading} | {trailing} | {copy} |".format(
                        filename=item["filename"],
                        duration=_seconds(item["duration"]),
                        leading=_seconds(item["leading_silence"]),
                        trailing=_seconds(item["trailing_silence"]),
                        copy=_copy_label(copy_by_name.get(item["filename"])),
                    )
                )
            else:
                lines.append(
                    "| `{filename}` | {duration} | {leading} | {trailing} |".format(
                        filename=item["filename"],
                        duration=_seconds(item["duration"]),
                        leading=_seconds(item["leading_silence"]),
                        trailing=_seconds(item["trailing_silence"]),
                    )
                )
        lines.append("")

    if not payload["mp3s"]:
        lines.append("Este deck no tiene MP3 en sus notas.")
        lines.append("")
        return "\n".join(lines)

    missing_rows = [item for item in payload["mp3s"] if not item["exists"]]
    if missing_rows:
        lines.extend(["## Faltantes", ""])
        for item in missing_rows:
            lines.append(f"- `{item['filename']}`")
        lines.append("")

    error_rows = [item for item in payload["mp3s"] if item["error"]]
    if error_rows:
        lines.extend(["## Errores de medición", ""])
        for item in error_rows:
            lines.append(f"- `{item['filename']}`: {item['error']}")
        lines.append("")

    return "\n".join(lines)


def _copy_summary_lines(copy_report: object) -> list[str]:
    if not isinstance(copy_report, dict):
        return []
    status = copy_report.get("status")
    labels = {
        "copied": "copiado",
        "not_copied": "no se copió en esta corrida",
        "cancelled": "cancelado",
        "nothing_to_copy": "nada que copiar",
        "waiting": "espera a que la revisión esté completa",
    }
    lines = [
        "## Copia",
        "",
        f"- Resultado: {labels.get(status, status)}",
        f"- Copiados: {copy_report.get('copied_count', 0)}",
        f"- Omitidos: {copy_report.get('skipped_count', 0)}",
        f"- Errores de copia: {copy_report.get('error_count', 0)}",
        f"- Carpeta: `{copy_report.get('destination', '')}`",
        "",
    ]
    error_items = [
        item
        for item in copy_report.get("items", [])
        if isinstance(item, dict) and item.get("status") == "error"
    ]
    if error_items:
        lines.append("Errores:")
        lines.append("")
        for item in error_items:
            lines.append(f"- `{item.get('filename')}`: {item.get('error')}")
        lines.append("")
    return lines


def _copy_status_by_name(copy_report: object) -> dict[str, str]:
    if not isinstance(copy_report, dict):
        return {}
    statuses: dict[str, str] = {}
    for item in copy_report.get("items", []):
        if isinstance(item, dict) and isinstance(item.get("filename"), str):
            statuses[item["filename"]] = str(item.get("status") or "")
    return statuses


def _copy_label(status: str | None) -> str:
    labels = {
        "copied": "copiado",
        "skipped": "omitido",
        "error": "error",
        "not_copied": "no copiado",
        "cancelled": "cancelado",
    }
    if not status:
        return "—"
    return labels.get(status, status)


def _seconds(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.3f} s"
