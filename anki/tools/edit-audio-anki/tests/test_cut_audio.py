"""Unit tests for SRT reading, padding, and output paths."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from cut_audio import (
    clear_previous_output,
    load_srt,
    padded_bounds,
    previous_output_paths,
    read_srt_bounds,
    read_srt_cues,
)


ONE_LINE_SRT = """1
00:00:01,447 --> 00:00:03,868
You're not even sweating
"""

TWO_LINE_SRT = """1
00:00:00,400 --> 00:00:01,200
Hello there

2
00:00:01,800 --> 00:00:02,600
How are you
"""


class PaddedBoundsTests(unittest.TestCase):
    def test_default_padding_matches_readme_example(self):
        start, end = padded_bounds(1.447, 3.868, duration=10.0)
        self.assertAlmostEqual(start, 1.297)
        self.assertAlmostEqual(end, 4.068)

    def test_custom_padding(self):
        start, end = padded_bounds(
            1.447,
            3.868,
            duration=10.0,
            start_padding=0.20,
            end_padding=0.25,
        )
        self.assertAlmostEqual(start, 1.247)
        self.assertAlmostEqual(end, 4.118)

    def test_clamps_to_file_edges(self):
        start, end = padded_bounds(0.05, 1.90, duration=2.0)
        self.assertEqual(start, 0.0)
        self.assertEqual(end, 2.0)

    def test_rejects_empty_range(self):
        with self.assertRaises(RuntimeError):
            padded_bounds(1.0, 1.0, duration=2.0, start_padding=0.0, end_padding=0.0)


class SrtReadTests(unittest.TestCase):
    def test_one_line_bounds(self):
        with tempfile.TemporaryDirectory() as folder:
            srt_path = Path(folder) / "episode.srt"
            srt_path.write_text(ONE_LINE_SRT, encoding="utf-8")
            start, end = read_srt_bounds(srt_path)
        self.assertAlmostEqual(start, 1.447)
        self.assertAlmostEqual(end, 3.868)

    def test_two_line_cues(self):
        with tempfile.TemporaryDirectory() as folder:
            srt_path = Path(folder) / "episode.srt"
            srt_path.write_text(TWO_LINE_SRT, encoding="utf-8")
            cues = read_srt_cues(srt_path)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0]["text"], "Hello there")
        self.assertEqual(cues[1]["text"], "How are you")

    def test_empty_srt_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            srt_path = Path(folder) / "episode.srt"
            srt_path.write_text("", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                load_srt(srt_path)


class OutputPathTests(unittest.TestCase):
    def test_previous_paths_are_folder_and_loose_mp3(self):
        folder, loose = previous_output_paths(Path("/tmp/output_files"), "episode")
        self.assertEqual(folder, Path("/tmp/output_files/episode"))
        self.assertEqual(loose, Path("/tmp/output_files/episode.mp3"))

    def test_clear_previous_output_removes_folder_and_loose_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "episode").mkdir()
            (root / "episode" / "episode.mp3").write_bytes(b"old")
            (root / "episode.mp3").write_bytes(b"loose")
            replaced = clear_previous_output(root, "episode")
            self.assertTrue(replaced)
            self.assertFalse((root / "episode").exists())
            self.assertFalse((root / "episode.mp3").exists())


if __name__ == "__main__":
    unittest.main()
