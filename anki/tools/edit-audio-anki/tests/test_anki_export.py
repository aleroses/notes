"""Unit tests for Anki audio names, TSV, and ZIP."""

from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from anki_export import cut_audio_name, line_audio_name, write_tsv, write_zip


class AudioNameTests(unittest.TestCase):
    def test_one_line_keeps_original_name(self):
        self.assertEqual(cut_audio_name("episode", 1, 1), "episode.mp3")

    def test_several_lines_use_line_numbers(self):
        self.assertEqual(line_audio_name("episode", 1), "episode_Line_0001.mp3")
        self.assertEqual(cut_audio_name("episode", 2, 3), "episode_Line_0002.mp3")


class TsvAndZipTests(unittest.TestCase):
    def test_tsv_has_no_header_and_three_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            tsv_path = Path(folder) / "episode_anki.tsv"
            write_tsv(
                tsv_path,
                [["Hello", "Hola", "[sound:episode.mp3]"]],
            )
            text = tsv_path.read_text(encoding="utf-8")
        self.assertEqual(text, "Hello\tHola\t[sound:episode.mp3]\n")

    def test_zip_puts_mp3s_in_output_files_and_tsv_at_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            audio_dir = root / "cuts"
            audio_dir.mkdir()
            (audio_dir / "episode.mp3").write_bytes(b"mp3")
            tsv_path = root / "episode_anki.tsv"
            tsv_path.write_text("Hello\tHola\t[sound:episode.mp3]\n", encoding="utf-8")
            zip_path = root / "episode_package.zip"
            write_zip(zip_path, audio_dir, tsv_path)
            with zipfile.ZipFile(zip_path) as archive:
                names = set(archive.namelist())
        self.assertEqual(names, {"output_files/episode.mp3", "episode_anki.tsv"})

    def test_zip_without_tsv_contains_only_mp3s(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            audio_dir = root / "cuts"
            audio_dir.mkdir()
            (audio_dir / "episode.mp3").write_bytes(b"mp3")
            zip_path = root / "episode_package.zip"
            write_zip(zip_path, audio_dir)
            with zipfile.ZipFile(zip_path) as archive:
                names = set(archive.namelist())
        self.assertEqual(names, {"output_files/episode.mp3"})


if __name__ == "__main__":
    unittest.main()
