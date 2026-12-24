"""Unit tests for pairing, padding plans, and output layout."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pysrt

from translate_audios import (
    list_batch_folders,
    list_media,
    pair_cut_inputs,
    plan_cuts,
    uses_parent_folder,
)


def touch(path: Path) -> None:
    path.write_bytes(b"x")


class PairingTests(unittest.TestCase):
    def test_one_mp3_and_one_srt_pair_even_if_names_differ(self):
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder)
            mp3 = raw / "episode.mp3"
            srt = raw / "audio.srt"
            touch(mp3)
            touch(srt)
            pairs = pair_cut_inputs([mp3], raw)
        self.assertEqual(pairs, [(mp3, srt)])

    def test_several_files_pair_by_stem(self):
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder)
            first = raw / "one.mp3"
            second = raw / "two.mp3"
            touch(first)
            touch(second)
            touch(raw / "one.srt")
            pairs = pair_cut_inputs([first, second], raw)
        self.assertEqual(pairs[0][1].name, "one.srt")
        self.assertIsNone(pairs[1][1])

    def test_generated_srt_is_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder)
            touch(raw / "episode.mp3")
            touch(raw / "episode.srt")
            touch(raw / "episode.generated.srt")
            touch(raw / ".episode.generated.srt")
            names = [path.name for path in list_media(raw, ".srt")]
        self.assertEqual(names, ["episode.srt"])


class LayoutTests(unittest.TestCase):
    def test_one_mp3_without_extras_stays_loose(self):
        self.assertFalse(uses_parent_folder(1, False, False))

    def test_tsv_zip_or_several_lines_use_a_folder(self):
        self.assertTrue(uses_parent_folder(1, True, False))
        self.assertTrue(uses_parent_folder(1, False, True))
        self.assertTrue(uses_parent_folder(2, False, False))

    def test_batch_folders_need_mp3s(self):
        with tempfile.TemporaryDirectory() as folder:
            batch = Path(folder)
            empty = batch / "empty"
            ready = batch / "lesson"
            empty.mkdir()
            ready.mkdir()
            touch(ready / "episode.mp3")
            folders = list_batch_folders(batch)
        self.assertEqual([path.name for path in folders], ["lesson"])


class PlanCutsTests(unittest.TestCase):
    def test_default_padding_matches_readme_example(self):
        with tempfile.TemporaryDirectory() as folder:
            srt_path = Path(folder) / "episode.srt"
            srt_path.write_text(
                "1\n00:00:01,447 --> 00:00:03,868\nHello\n",
                encoding="utf-8",
            )
            subs = pysrt.open(str(srt_path), encoding="utf-8")
            jobs = plan_cuts(subs, 0.15, 0.20)
        self.assertAlmostEqual(jobs[0]["start"], 1.297)
        self.assertAlmostEqual(jobs[0]["duration"], 4.068 - 1.297)


class DefaultsTests(unittest.TestCase):
    def test_cli_defaults(self):
        from translate_audios import END_PADDING, START_PADDING, parse_args

        with patch("sys.argv", ["translate_audios.py"]):
            args = parse_args()
        self.assertEqual(START_PADDING, 0.15)
        self.assertEqual(END_PADDING, 0.20)
        self.assertEqual(args.start_padding, 0.15)
        self.assertEqual(args.end_padding, 0.20)
        self.assertEqual(args.source, "en")
        self.assertEqual(args.target, "es")
        self.assertFalse(args.cut)
        self.assertIsNone(args.from_scan)


class NegativePaddingCliTests(unittest.TestCase):
    def test_negative_padding_is_rejected_at_startup(self):
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "edit_audio_anki.py", "--start-padding", "-1"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        combined = result.stdout + result.stderr
        self.assertIn("márgenes", combined.casefold())


if __name__ == "__main__":
    unittest.main()
