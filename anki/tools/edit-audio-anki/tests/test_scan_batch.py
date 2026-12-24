"""Unit tests for scan-batch folder names and reports."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scan_batch import (
    folder_slug,
    read_scan_report,
    safe_mp3_name,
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


if __name__ == "__main__":
    unittest.main()
