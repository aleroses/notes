"""Write the Anki TSV and the optional ZIP."""

from __future__ import annotations

import csv
import zipfile
from pathlib import Path


def line_audio_name(base_name: str, index: int) -> str:
    return f"{base_name}_Line_{index:04d}.mp3"


def cut_audio_name(base_name: str, index: int, cue_count: int) -> str:
    if cue_count == 1:
        return f"{base_name}.mp3"
    return line_audio_name(base_name, index)


def write_tsv(tsv_path: Path, rows: list[list[str]]) -> None:
    with tsv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        # No header.
        # Column 1 = subtitle text
        # Column 2 = translation
        # Column 3 = [sound:file.mp3]
        writer.writerows(rows)


def write_zip(zip_path: Path, audio_dir: Path, tsv_path: Path | None = None) -> None:
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for audio in sorted(audio_dir.glob("*.mp3")):
            archive.write(audio, arcname=f"output_files/{audio.name}")
        if tsv_path is not None:
            archive.write(tsv_path, arcname=tsv_path.name)
