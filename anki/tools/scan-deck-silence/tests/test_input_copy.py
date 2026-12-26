"""Unit tests for copying flagged MP3s from input/."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import report_writer
from copy_flagged import copy_flagged_files
from folder_source import INPUT_DECK, INPUT_PROFILE


class InputCopyTest(unittest.TestCase):
    def test_copies_flagged_mp3_and_leaves_the_original(self) -> None:
        with tempfile.TemporaryDirectory() as raw_root:
            root = Path(raw_root)
            input_dir = root / "input"
            data_dir = root / "data"
            input_dir.mkdir()
            source = input_dir / "lead.mp3"
            source.write_bytes(b"lead-audio")

            with patch.object(report_writer, "DATA_DIR", data_dir):
                report = copy_flagged_files(
                    profile=INPUT_PROFILE,
                    deck_name=INPUT_DECK,
                    media_folder=input_dir,
                    filenames=["lead.mp3"],
                    replace_existing=False,
                    source_name="input",
                )

            copied = data_dir / "output-files" / "input" / "lead.mp3"
            self.assertEqual(report.copied_count, 1)
            self.assertEqual(report.error_count, 0)
            self.assertTrue(copied.is_file())
            self.assertEqual(copied.read_bytes(), b"lead-audio")
            self.assertTrue(source.is_file())
            self.assertEqual(source.read_bytes(), b"lead-audio")

    def test_missing_input_file_is_a_copy_error(self) -> None:
        with tempfile.TemporaryDirectory() as raw_root:
            root = Path(raw_root)
            input_dir = root / "input"
            data_dir = root / "data"
            input_dir.mkdir()

            with patch.object(report_writer, "DATA_DIR", data_dir):
                report = copy_flagged_files(
                    profile=INPUT_PROFILE,
                    deck_name=INPUT_DECK,
                    media_folder=input_dir,
                    filenames=["gone.mp3"],
                    replace_existing=False,
                    source_name="input",
                )

            self.assertEqual(report.error_count, 1)
            self.assertEqual(report.items[0].error, "el original ya no está en input")

    def test_anki_copy_still_rejects_a_file_outside_collection_media(self) -> None:
        with tempfile.TemporaryDirectory() as raw_root:
            root = Path(raw_root)
            media_dir = root / "collection.media"
            outside = root / "outside.mp3"
            data_dir = root / "data"
            media_dir.mkdir()
            outside.write_bytes(b"outside")

            with patch.object(report_writer, "DATA_DIR", data_dir):
                report = copy_flagged_files(
                    profile="Ghost",
                    deck_name="Sample Deck",
                    media_folder=media_dir,
                    filenames=["../outside.mp3"],
                    replace_existing=False,
                )

            self.assertEqual(report.error_count, 1)
            self.assertEqual(report.items[0].error, "nombre de archivo no válido")
            self.assertFalse((data_dir / "Ghost" / "Sample-Deck" / "outside.mp3").exists())

    def test_anki_missing_file_keeps_the_collection_media_message(self) -> None:
        with tempfile.TemporaryDirectory() as raw_root:
            root = Path(raw_root)
            media_dir = root / "collection.media"
            data_dir = root / "data"
            media_dir.mkdir()

            with patch.object(report_writer, "DATA_DIR", data_dir):
                report = copy_flagged_files(
                    profile="Ghost",
                    deck_name="Sample Deck",
                    media_folder=media_dir,
                    filenames=["gone.mp3"],
                    replace_existing=False,
                )

            self.assertEqual(
                report.items[0].error,
                "el original ya no está en collection.media",
            )


if __name__ == "__main__":
    unittest.main()
