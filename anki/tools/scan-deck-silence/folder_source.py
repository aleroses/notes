"""List loose MP3 files from the local input folder."""

from __future__ import annotations

from pathlib import Path

from anki_collection import Mp3Ref
from report_writer import SCRIPT_DIR

INPUT_DIR = SCRIPT_DIR / "input"
INPUT_PROFILE = "output-files"
INPUT_DECK = "input"


def ensure_input_dir(folder: Path = INPUT_DIR) -> Path:
    """Create the input folder when it is missing."""
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def list_input_mp3s(folder: Path = INPUT_DIR) -> list[Mp3Ref]:
    """Return loose MP3 files in the first level of the input folder."""
    if not folder.is_dir():
        return []

    names: list[str] = []
    for path in folder.iterdir():
        if not path.is_file() or path.name.startswith("."):
            continue
        if path.suffix.lower() != ".mp3":
            continue
        names.append(path.name)

    names.sort(key=str.casefold)
    return [Mp3Ref(filename=name, exists=True) for name in names]
