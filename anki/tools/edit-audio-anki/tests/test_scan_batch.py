"""Unit tests for scan-batch folder names, reports, and shared output."""

from __future__ import annotations

import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

from scan_batch import (
    cut_one_file,
    cut_outputs,
    finish_scan_outputs,
    folder_slug,
    read_scan_report,
    safe_mp3_name,
    save_progress,
    scan_tsv_path,
    scan_zip_path,
    work_dir_for,
)


class FolderSlugTests(unittest.TestCase):
    def test_spaces_and_nested_decks(self):
        self.assertEqual(
            folder_slug("Refold English::1k English | Transcription"),
            "Refold-English-1k-English-|-Transcription",
        )

    def test_empty_name(self):
        self.assertEqual(folder_slug("   "), "unnamed")


class SafeNameTests(unittest.TestCase):
    def test_plain_mp3_is_kept(self):
        self.assertEqual(safe_mp3_name("episode.mp3"), "episode.mp3")

    def test_path_or_other_suffix_is_rejected(self):
        self.assertIsNone(safe_mp3_name("folder/episode.mp3"))
        self.assertIsNone(safe_mp3_name("episode.wav"))


class ScanReportTests(unittest.TestCase):
    def test_reads_profile_deck_and_flagged_mp3s(self):
        with tempfile.TemporaryDirectory() as folder:
            scan_dir = Path(folder)
            (scan_dir / "scan-report.json").write_text(
                json.dumps({
                    "profile": "Ghost",
                    "deck": "Refold English::1k English | Transcription",
                    "flagged": ["episode.mp3", "notes.txt", "../escape.mp3"],
                }),
                encoding="utf-8",
            )
            report = read_scan_report(scan_dir)
        self.assertEqual(report["profile"], "Ghost")
        self.assertEqual(report["flagged"], ["episode.mp3"])

    def test_work_dir_uses_slugs(self):
        work_dir = work_dir_for("Ghost", "Refold English::1k English | Transcription")
        self.assertEqual(work_dir.name, "Refold-English-1k-English-|-Transcription")
        self.assertEqual(work_dir.parent.name, "Ghost")


def touch(path: Path) -> None:
    path.write_bytes(b"x")


def write_progress(work_dir: Path, files: dict, outputs: dict | None = None) -> None:
    payload = {
        "profile": "Ghost",
        "deck": "Refold English::2.English | Transcription",
        "files": files,
    }
    if outputs is not None:
        payload["outputs"] = outputs
    save_progress(work_dir, payload)


class ScanOutputLayoutTests(unittest.TestCase):
    def test_scan_uses_one_tsv_and_one_zip_name(self):
        work_dir = Path("/tmp/scan-batches/Ghost/Refold-English-2.English-|-Transcription")
        self.assertEqual(
            scan_tsv_path(work_dir),
            work_dir / "output" / "Refold-English-2.English-|-Transcription_anki.tsv",
        )
        self.assertEqual(
            scan_zip_path(work_dir),
            work_dir / "output" / "Refold-English-2.English-|-Transcription_package.zip",
        )

    def test_cut_outputs_finds_loose_lines_and_old_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            work_dir = Path(folder)
            output = work_dir / "output"
            output.mkdir()
            touch(output / "alpha.mp3")
            touch(output / "beta_Line_0001.mp3")
            touch(output / "beta_Line_0002.mp3")
            old = output / "gamma"
            old.mkdir()
            touch(old / "gamma.mp3")
            self.assertEqual(
                [path.name for path in cut_outputs(work_dir, "alpha.mp3")],
                ["alpha.mp3"],
            )
            self.assertEqual(
                [path.name for path in cut_outputs(work_dir, "beta.mp3")],
                ["beta_Line_0001.mp3", "beta_Line_0002.mp3"],
            )
            self.assertEqual(
                [path.name for path in cut_outputs(work_dir, "gamma.mp3")],
                ["gamma.mp3"],
            )

    def test_two_scan_files_share_one_folder_and_one_tsv(self):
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
            work_dir = Path(folder) / "Refold-English-2.English-|-Transcription"
            work_dir.mkdir()
            (work_dir / "alpha.mp3").write_bytes(b"src")
            (work_dir / "beta.mp3").write_bytes(b"src")
            (work_dir / "alpha.srt").write_text(one_line, encoding="utf-8")
            (work_dir / "beta.srt").write_text(two_lines, encoding="utf-8")
            write_progress(
                work_dir,
                {
                    "alpha.mp3": {"split": "keep", "cut": False},
                    "beta.mp3": {"split": "lines", "cut": False},
                },
                {"tsv": True, "translator": "none", "zip": False},
            )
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
                _cuts, alpha_rows, _failed = cut_one_file(
                    work_dir, "alpha.mp3", 0.15, 0.20, True, {"kind": "none"}, args
                )
                _cuts, beta_rows, _failed = cut_one_file(
                    work_dir, "beta.mp3", 0.15, 0.20, True, {"kind": "none"}, args
                )
            progress = {
                "files": {
                    "alpha.mp3": {"cut": True, "error": None, "rows": alpha_rows},
                    "beta.mp3": {"cut": True, "error": None, "rows": beta_rows},
                },
                "outputs": {"tsv": True, "translator": "none", "zip": False},
            }
            finish_scan_outputs(work_dir, progress)
            output = work_dir / "output"
            names = sorted(path.name for path in output.iterdir())
            tsv_text = scan_tsv_path(work_dir).read_text(encoding="utf-8")
            folders = [path.name for path in output.iterdir() if path.is_dir()]

        self.assertEqual(
            names,
            [
                "Refold-English-2.English-|-Transcription_anki.tsv",
                "alpha.mp3",
                "beta_Line_0001.mp3",
                "beta_Line_0002.mp3",
            ],
        )
        self.assertEqual(folders, [])
        self.assertEqual(
            tsv_text,
            "Hello there\t\t[sound:alpha.mp3]\n"
            "First line\t\t[sound:beta_Line_0001.mp3]\n"
            "Second line\t\t[sound:beta_Line_0002.mp3]\n",
        )

    def test_keep_original_multi_line_writes_one_loose_mp3(self):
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
            work_dir = Path(folder)
            (work_dir / "episode.mp3").write_bytes(b"src")
            (work_dir / "episode.srt").write_text(two_lines, encoding="utf-8")
            write_progress(work_dir, {"episode.mp3": {"split": "keep", "cut": False}})
            args = Namespace(source="en", target="es")
            with (
                patch("cut_audio.cut_clip", side_effect=fake_cut),
                patch("make_srt.audio_duration", return_value=2.0),
                patch("translate_audios.translate_jobs", side_effect=fake_translate),
            ):
                cuts, rows, _failed = cut_one_file(
                    work_dir, "episode.mp3", 0.15, 0.20, True, {"kind": "none"}, args
                )
            names = sorted(path.name for path in (work_dir / "output").iterdir())

        self.assertEqual([path.name for path in cuts], ["episode.mp3"])
        self.assertEqual(names, ["episode.mp3"])
        self.assertEqual(rows, [["First line", "", "[sound:episode.mp3]"]])

    def test_old_per_file_folders_become_one_tsv(self):
        with tempfile.TemporaryDirectory() as folder:
            work_dir = Path(folder) / "Refold-English-2.English-|-Transcription"
            output = work_dir / "output"
            first = output / "alpha"
            second = output / "beta"
            first.mkdir(parents=True)
            second.mkdir()
            touch(first / "alpha.mp3")
            touch(second / "beta.mp3")
            (first / "alpha_anki.tsv").write_text(
                "Hello there\tHola\t[sound:alpha.mp3]\n",
                encoding="utf-8",
            )
            (second / "beta_anki.tsv").write_text(
                "See you\tNos vemos\t[sound:beta.mp3]\n",
                encoding="utf-8",
            )
            progress = {
                "files": {
                    "alpha.mp3": {"cut": True, "error": None},
                    "beta.mp3": {"cut": True, "error": None},
                },
                "outputs": {"tsv": True, "translator": "deepl", "zip": False},
            }
            finish_scan_outputs(work_dir, progress)
            names = sorted(path.name for path in output.iterdir())
            tsv_text = scan_tsv_path(work_dir).read_text(encoding="utf-8")
            folders = [path.name for path in output.iterdir() if path.is_dir()]

        self.assertEqual(
            names,
            [
                "Refold-English-2.English-|-Transcription_anki.tsv",
                "alpha.mp3",
                "beta.mp3",
            ],
        )
        self.assertEqual(folders, [])
        self.assertEqual(
            tsv_text,
            "Hello there\tHola\t[sound:alpha.mp3]\n"
            "See you\tNos vemos\t[sound:beta.mp3]\n",
        )
        self.assertEqual(
            progress["files"]["alpha.mp3"]["rows"],
            [["Hello there", "Hola", "[sound:alpha.mp3]"]],
        )


if __name__ == "__main__":
    unittest.main()
