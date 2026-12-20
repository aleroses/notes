"""Write the stage reports for one profile and deck scan."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from anki_collection import Mp3Ref

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / "data"


def folder_slug(name: str) -> str:
    """Make a profile or deck name safe for a folder path."""
    slug = name.replace("::", "-").replace("/", "-").replace("\\", "-")
    slug = "-".join(part for part in slug.split() if part)
    return slug or "unnamed"


def report_dir(profile: str, deck_name: str) -> Path:
    return DATA_DIR / folder_slug(profile) / folder_slug(deck_name)


def write_reports(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
) -> tuple[Path, Path]:
    """Replace the JSON and Markdown reports for this profile and deck."""
    output_dir = report_dir(profile, deck_name)
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    missing = [item.filename for item in mp3s if not item.exists]
    payload = {
        "stage": 1,
        "profile": profile,
        "deck": deck_name,
        "generated_at": generated_at,
        "silence_checked": False,
        "mp3_count": len(mp3s),
        "missing_count": len(missing),
        "mp3s": [
            {"filename": item.filename, "exists": item.exists}
            for item in mp3s
        ],
    }

    json_path = output_dir / "scan-report.json"
    md_path = output_dir / "scan-report.md"
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    md_path.write_text(_markdown_report(payload), encoding="utf-8")
    return json_path, md_path


def _markdown_report(payload: dict) -> str:
    lines = [
        "# Informe de MP3 del deck",
        "",
        f"- Perfil: `{payload['profile']}`",
        f"- Deck: `{payload['deck']}`",
        f"- Fecha: `{payload['generated_at']}`",
        f"- MP3 encontrados: {payload['mp3_count']}",
        f"- MP3 faltantes: {payload['missing_count']}",
        "- Silencios: esta etapa todavía no los revisa.",
        "",
        "## Archivos",
        "",
    ]
    if not payload["mp3s"]:
        lines.append("Este deck no tiene MP3 en sus notas.")
        lines.append("")
        return "\n".join(lines)

    lines.extend(
        [
            "| Archivo | En collection.media |",
            "| --- | --- |",
        ]
    )
    for item in payload["mp3s"]:
        status = "sí" if item["exists"] else "faltante"
        lines.append(f"| `{item['filename']}` | {status} |")
    lines.append("")
    return "\n".join(lines)
