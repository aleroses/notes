"""Unit tests for Anki name matching and copying cuts."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from anki_media import (
    ExistingOldBackup,
    copy_cut_to_anki,
    find_mp3,
    fold_name,
    list_profiles,
    normalize_mp3_name,
    old_media_path,
    search_mp3s,
)


def write_mp3(path: Path, content: bytes = b"mp3") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


class NameTests(unittest.TestCase):
    def test_fold_name_matches_typographic_apostrophe(self):
        stored = "5 - It’s No Big Deal. No Sweat.mp3"
        typed = "5 - It's No Big Deal. No Sweat.mp3"
        self.assertEqual(fold_name(stored), fold_name(typed))

    def test_normalize_adds_mp3_suffix(self):
        self.assertEqual(normalize_mp3_name("episode"), "episode.mp3")
        self.assertEqual(normalize_mp3_name('"episode.mp3"'), "episode.mp3")

    def test_old_media_path(self):
        original = Path("/media/episode.mp3")
        self.assertEqual(old_media_path(original).name, "episode_old.mp3")


class SearchTests(unittest.TestCase):
    def test_partial_search_and_apostrophe(self):
        with tempfile.TemporaryDirectory() as folder:
            media = Path(folder)
            write_mp3(media / "5 - It’s No Big Deal. No Sweat.mp3")
            write_mp3(media / "2 - Of Course I Can Have Your Car Repaired By Noon. No Sweat.mp3")
            matches = search_mp3s(media, "It's No Big Deal")
            sweat = search_mp3s(media, "No Sweat")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].name, "5 - It’s No Big Deal. No Sweat.mp3")
        self.assertEqual(len(sweat), 2)

    def test_find_mp3_folds_apostrophe(self):
        with tempfile.TemporaryDirectory() as folder:
            anki_root = Path(folder)
            media = anki_root / "Ghost" / "collection.media"
            write_mp3(media / "5 - It’s No Big Deal. No Sweat.mp3")
            found = find_mp3("Ghost", "5 - It's No Big Deal. No Sweat.mp3", anki_root)
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "5 - It’s No Big Deal. No Sweat.mp3")

    def test_list_profiles_skips_addons(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "addons21").mkdir()
            (root / "Ghost" / "collection.media").mkdir(parents=True)
            (root / "logs").mkdir()
            profiles = list_profiles(root)
        self.assertEqual(profiles, ["Ghost"])


class CopyCutTests(unittest.TestCase):
    def test_missing_name_is_copied_as_new_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            media = root / "Ghost" / "collection.media"
            media.mkdir(parents=True)
            trimmed = root / "episode.mp3"
            write_mp3(trimmed, b"cut")
            destination, backup = copy_cut_to_anki("Ghost", "episode.mp3", trimmed, root)
            self.assertEqual(destination.read_bytes(), b"cut")
            self.assertIsNone(backup)
            self.assertFalse((media / "episode_old.mp3").exists())

    def test_existing_name_becomes_old(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            media = root / "Ghost" / "collection.media"
            write_mp3(media / "episode.mp3", b"original")
            trimmed = root / "episode.mp3"
            write_mp3(trimmed, b"cut")
            destination, backup = copy_cut_to_anki("Ghost", "episode.mp3", trimmed, root)
            self.assertEqual(destination.read_bytes(), b"cut")
            self.assertEqual(backup.name, "episode_old.mp3")
            self.assertEqual((media / "episode_old.mp3").read_bytes(), b"original")

    def test_existing_old_requires_replace(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            media = root / "Ghost" / "collection.media"
            write_mp3(media / "episode.mp3", b"current")
            write_mp3(media / "episode_old.mp3", b"older")
            trimmed = root / "episode.mp3"
            write_mp3(trimmed, b"cut")
            with self.assertRaises(ExistingOldBackup):
                copy_cut_to_anki("Ghost", "episode.mp3", trimmed, root)
            destination, backup = copy_cut_to_anki(
                "Ghost",
                "episode.mp3",
                trimmed,
                root,
                replace_old=True,
            )
            self.assertEqual(destination.read_bytes(), b"cut")
            self.assertEqual(backup.read_bytes(), b"current")
            self.assertEqual((media / "episode_old.mp3").read_bytes(), b"current")


if __name__ == "__main__":
    unittest.main()
