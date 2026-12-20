"""Read Anki profiles, decks, and note MP3 references without writing to Anki."""

from __future__ import annotations

import html
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

ANKI_ROOT = Path.home() / ".local/share/Anki2"
SOUND_RE = re.compile(r"\[sound:([^\]]+)\]", re.IGNORECASE)
NON_PROFILE_NAMES = {
    "addons21",
    "logs",
    "crash.log",
    "debug_scripts",
    "prefs21.db",
    "README.txt",
}


@dataclass(frozen=True)
class DeckInfo:
    deck_id: int
    native_name: str
    human_name: str


@dataclass(frozen=True)
class Mp3Ref:
    filename: str
    exists: bool


def list_profiles(anki_root: Path = ANKI_ROOT) -> list[str]:
    """Return profile folder names that contain a collection file."""
    if not anki_root.is_dir():
        return []

    profiles: list[str] = []
    for entry in sorted(anki_root.iterdir(), key=lambda path: path.name.casefold()):
        if entry.name in NON_PROFILE_NAMES or not entry.is_dir():
            continue
        if (entry / "collection.anki2").is_file():
            profiles.append(entry.name)
    return profiles


def profile_dir(profile: str, anki_root: Path = ANKI_ROOT) -> Path:
    return anki_root / profile


def collection_path(profile: str, anki_root: Path = ANKI_ROOT) -> Path:
    return profile_dir(profile, anki_root) / "collection.anki2"


def media_dir(profile: str, anki_root: Path = ANKI_ROOT) -> Path:
    return profile_dir(profile, anki_root) / "collection.media"


def anki_process_running() -> bool:
    """Return True when a desktop Anki process is running."""
    proc = Path("/proc")
    if not proc.is_dir():
        return False

    for entry in proc.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            command = (entry / "comm").read_text(encoding="utf-8").strip().casefold()
        except OSError:
            continue
        if command in {"anki", "anki-bin"} or command.startswith("anki"):
            return True
    return False


def collection_sidecars_present(profile: str, anki_root: Path = ANKI_ROOT) -> bool:
    """Return True when WAL or shared-memory files are still next to the collection."""
    folder = profile_dir(profile, anki_root)
    markers = (
        folder / "collection.anki2-wal",
        folder / "collection.anki2-shm",
        folder / ".lock",
    )
    return any(marker.exists() for marker in markers)


def anki_appears_open(profile: str, anki_root: Path = ANKI_ROOT) -> bool:
    """Return True when Anki is running or the collection still looks locked."""
    return anki_process_running() or collection_sidecars_present(profile, anki_root)


def human_deck_name(native_name: str) -> str:
    """Convert Anki's internal deck separator to the name shown in the app."""
    return native_name.replace("\x1f", "::")


def _unicase_compare(left: str, right: str) -> int:
    left_key = left.casefold()
    right_key = right.casefold()
    return (left_key > right_key) - (left_key < right_key)


def open_collection(path: Path) -> sqlite3.Connection:
    """Open a collection read-only and register Anki's unicase collation."""
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    connection.create_collation("unicase", _unicase_compare)
    connection.row_factory = sqlite3.Row
    return connection


def list_decks(connection: sqlite3.Connection) -> list[DeckInfo]:
    rows = connection.execute("SELECT id, name FROM decks").fetchall()
    decks = [
        DeckInfo(
            deck_id=int(row["id"]),
            native_name=str(row["name"]),
            human_name=human_deck_name(str(row["name"])),
        )
        for row in rows
    ]
    decks.sort(key=lambda deck: deck.human_name.casefold())
    return decks


def match_decks(decks: list[DeckInfo], fragment: str) -> list[DeckInfo]:
    needle = fragment.strip().casefold()
    if not needle:
        return []
    return [deck for deck in decks if needle in deck.human_name.casefold()]


def decks_in_scope(decks: list[DeckInfo], selected: DeckInfo) -> list[DeckInfo]:
    """Include the selected deck and its subdecks."""
    prefix = selected.human_name + "::"
    return [
        deck
        for deck in decks
        if deck.human_name == selected.human_name or deck.human_name.startswith(prefix)
    ]


def _mp3_names_from_fields(fields: str) -> list[str]:
    names: list[str] = []
    for match in SOUND_RE.finditer(fields):
        filename = html.unescape(match.group(1)).strip()
        if filename.casefold().endswith(".mp3"):
            names.append(filename)
    return names


def list_deck_mp3s(
    connection: sqlite3.Connection,
    deck_ids: list[int],
    media_folder: Path,
) -> list[Mp3Ref]:
    """Return unique MP3 filenames used by notes in the given decks."""
    if not deck_ids:
        return []

    placeholders = ",".join("?" for _ in deck_ids)
    rows = connection.execute(
        f"""
        SELECT DISTINCT notes.flds
        FROM cards
        JOIN notes ON notes.id = cards.nid
        WHERE cards.did IN ({placeholders})
           OR cards.odid IN ({placeholders})
        """,
        [*deck_ids, *deck_ids],
    ).fetchall()

    seen: set[str] = set()
    filenames: list[str] = []
    for row in rows:
        for filename in _mp3_names_from_fields(str(row["flds"])):
            key = filename.casefold()
            if key in seen:
                continue
            seen.add(key)
            filenames.append(filename)

    filenames.sort(key=str.casefold)
    return [
        Mp3Ref(filename=filename, exists=(media_folder / filename).is_file())
        for filename in filenames
    ]
