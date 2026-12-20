"""Find Anki profiles and copy one MP3 into raw_data/."""

from __future__ import annotations

import shutil
import unicodedata
from pathlib import Path

ANKI_ROOT = Path.home() / ".local" / "share" / "Anki2"
SKIP_PROFILE_NAMES = {"addons21", "logs"}
APOSTROPHES = str.maketrans({
    "’": "'",
    "‘": "'",
    "`": "'",
    "´": "'",
})


def list_profiles(anki_root: Path = ANKI_ROOT) -> list[str]:
    root = anki_root.expanduser().resolve()
    if not root.is_dir():
        return []

    profiles = []
    for path in sorted(root.iterdir(), key=lambda item: item.name.lower()):
        if not path.is_dir() or path.name.startswith("."):
            continue
        if path.name in SKIP_PROFILE_NAMES:
            continue
        if (path / "collection.media").is_dir():
            profiles.append(path.name)
    return profiles


def media_dir(profile: str, anki_root: Path = ANKI_ROOT) -> Path:
    return (anki_root.expanduser() / profile / "collection.media").resolve()


def fold_name(name: str) -> str:
    text = unicodedata.normalize("NFKC", name).translate(APOSTROPHES)
    return " ".join(text.casefold().split())


def normalize_mp3_name(name: str) -> str:
    cleaned = name.strip().strip('"').strip("'")
    if not cleaned:
        return ""
    if not cleaned.lower().endswith(".mp3"):
        cleaned += ".mp3"
    return cleaned


def list_mp3s(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted(
        (
            path for path in folder.iterdir()
            if path.is_file()
            and not path.name.startswith(".")
            and path.suffix.lower() == ".mp3"
        ),
        key=lambda path: path.name.casefold(),
    )


def find_mp3(profile: str, name: str, anki_root: Path = ANKI_ROOT) -> Path | None:
    filename = normalize_mp3_name(name)
    if not filename:
        return None
    candidate = media_dir(profile, anki_root) / filename
    if candidate.is_file():
        return candidate
    folded = fold_name(filename)
    for path in list_mp3s(media_dir(profile, anki_root)):
        if fold_name(path.name) == folded:
            return path
    return None


def find_raw_mp3(raw_dir: Path, name: str) -> Path | None:
    filename = normalize_mp3_name(name)
    if not filename:
        return None
    candidate = raw_dir / filename
    if candidate.is_file():
        return candidate
    folded = fold_name(filename)
    for path in list_mp3s(raw_dir):
        if fold_name(path.name) == folded:
            return path
    return None


def search_mp3s(folder: Path, query: str) -> list[Path]:
    needle = fold_name(query)
    if needle.endswith(".mp3"):
        needle = needle[:-4].strip()
    if not needle:
        return []

    exact = []
    partial = []
    for path in list_mp3s(folder):
        folded = fold_name(path.name)
        stem = folded[:-4] if folded.endswith(".mp3") else folded
        if folded == needle or stem == needle or folded == f"{needle}.mp3":
            exact.append(path)
        elif needle in folded:
            partial.append(path)
    return exact or partial


def search_anki_mp3s(profile: str, query: str, anki_root: Path = ANKI_ROOT) -> list[Path]:
    return search_mp3s(media_dir(profile, anki_root), query)


def search_raw_mp3s(raw_dir: Path, query: str) -> list[Path]:
    return search_mp3s(raw_dir, query)


def copy_mp3_to_raw(source: Path, raw_dir: Path) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    destination = raw_dir / source.name
    if source.resolve() != destination.resolve():
        shutil.copy2(source, destination)
    return destination
