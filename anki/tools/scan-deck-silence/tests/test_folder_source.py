"""Unit tests for listing loose MP3 files in the input folder."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from folder_source import (
    INPUT_DECK,
    INPUT_DIR,
    INPUT_PROFILE,
    ensure_input_dir,
    list_input_mp3s,
)
from report_writer import report_dir


class InputFolderTest(unittest.TestCase):
    def test_output_names_match_the_planned_report_folder(self) -> None:
        self.assertEqual(INPUT_PROFILE, "output-files")
        self.assertEqual(INPUT_DECK, "input")
        self.assertEqual(INPUT_DIR.name, "input")
        self.assertEqual(
            report_dir(INPUT_PROFILE, INPUT_DECK).as_posix().endswith(
                "data/output-files/input"
            ),
            True,
        )

    def test_ensure_input_dir_creates_a_missing_folder(self) -> None:
        with tempfile.TemporaryDirectory() as raw_folder:
            folder = Path(raw_folder) / "input"
            created = ensure_input_dir(folder)
            self.assertEqual(created, folder)
            self.assertTrue(folder.is_dir())

    def test_lists_only_loose_mp3_files(self) -> None:
        with tempfile.TemporaryDirectory() as raw_folder:
            folder = Path(raw_folder)
            (folder / "zeta.mp3").write_bytes(b"mp3")
            (folder / "Alpha.MP3").write_bytes(b"mp3")
            (folder / "notes.txt").write_text("skip", encoding="utf-8")
            (folder / "clip.webm").write_bytes(b"webm")
            (folder / ".hidden.mp3").write_bytes(b"mp3")
            nested = folder / "lesson-a"
            nested.mkdir()
            (nested / "nested.mp3").write_bytes(b"mp3")

            found = list_input_mp3s(folder)

        self.assertEqual([item.filename for item in found], ["Alpha.MP3", "zeta.mp3"])
        self.assertTrue(all(item.exists for item in found))

    def test_empty_folder_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as raw_folder:
            self.assertEqual(list_input_mp3s(Path(raw_folder)), [])

    def test_missing_folder_returns_empty_list(self) -> None:
        missing = Path("/tmp/scan-deck-silence-missing-input-folder")
        self.assertEqual(list_input_mp3s(missing), [])


if __name__ == "__main__":
    unittest.main()
