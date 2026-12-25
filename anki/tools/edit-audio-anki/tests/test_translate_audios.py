"""Unit tests for pairing, padding plans, and output layout."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pysrt

from translate_audios import (
    batch_tsv_path,
    batch_zip_path,
    cut_batch_file,
    list_batch_folders,
    list_media,
    pair_cut_inputs,
    plan_cuts,
    prepare_batch_output,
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

    def test_batch_uses_one_tsv_and_one_zip_name(self):
        output = Path("/tmp/output_files/lesson")
        self.assertEqual(batch_tsv_path(output, "lesson"), output / "lesson_anki.tsv")
        self.assertEqual(batch_zip_path(output, "lesson"), output / "lesson_package.zip")

    def test_batch_output_replaces_old_per_file_folders(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            output = root / "batches"
            old = output / "episode"
            old.mkdir(parents=True)
            touch(old / "episode.mp3")
            touch(old / "episode_anki.tsv")
            source = root / "episode.mp3"
            touch(source)
            replaced = prepare_batch_output(output, [source])
            leftovers = list(output.iterdir())
        self.assertTrue(replaced)
        self.assertEqual(leftovers, [])

    def test_batch_input_inside_output_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "batches"
            output.mkdir()
            source = output / "episode.mp3"
            touch(source)
            with self.assertRaises(SystemExit):
                prepare_batch_output(output, [source])


class BatchCutTests(unittest.TestCase):
    def test_two_files_share_one_folder_and_one_tsv(self):
        from argparse import Namespace

        from anki_export import write_tsv

        one_line = "1\n00:00:00,100 --> 00:00:00,400\nHello there\n"
        two_lines = (
            "1\n00:00:00,100 --> 00:00:00,300\nFirst line\n\n"
            "2\n00:00:00,400 --> 00:00:00,600\nSecond line\n"
        )

        def fake_cut(_src, _start, _duration, output_audio):
            output_audio.write_bytes(b"mp3")

        def fake_translate(_engine, jobs, _source, _target):
            rows = [[job["text"], "", f"[sound:{job['audio_name']}]"] for job in jobs]
            return rows, 0

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            output = root / "batches"
            output.mkdir()
            first_mp3 = root / "alpha.mp3"
            second_mp3 = root / "beta.mp3"
            first_srt = root / "alpha.srt"
            second_srt = root / "beta.srt"
            touch(first_mp3)
            touch(second_mp3)
            first_srt.write_text(one_line, encoding="utf-8")
            second_srt.write_text(two_lines, encoding="utf-8")
            args = Namespace(
                start_padding=0.15,
                end_padding=0.20,
                source="en",
                target="es",
            )
            with (
                patch("cut_audio.cut_clip", side_effect=fake_cut),
                patch("make_srt.audio_duration", return_value=2.0),
                patch("translate_audios.translate_jobs", side_effect=fake_translate),
            ):
                first_cuts, first_rows, _failed = cut_batch_file(
                    first_mp3, first_srt, output, args, {"kind": "none"}, True
                )
                second_cuts, second_rows, _failed = cut_batch_file(
                    second_mp3, second_srt, output, args, {"kind": "none"}, True
                )
            tsv_path = batch_tsv_path(output, "batches")
            write_tsv(tsv_path, first_rows + second_rows)
            names = sorted(path.name for path in output.iterdir())
            tsv_text = tsv_path.read_text(encoding="utf-8")
            cut_names = [path.name for path in first_cuts + second_cuts]

        self.assertEqual(
            names,
            [
                "alpha.mp3",
                "batches_anki.tsv",
                "beta_Line_0001.mp3",
                "beta_Line_0002.mp3",
            ],
        )
        self.assertEqual(
            cut_names,
            ["alpha.mp3", "beta_Line_0001.mp3", "beta_Line_0002.mp3"],
        )
        self.assertEqual(
            tsv_text,
            "Hello there\t\t[sound:alpha.mp3]\n"
            "First line\t\t[sound:beta_Line_0001.mp3]\n"
            "Second line\t\t[sound:beta_Line_0002.mp3]\n",
        )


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
