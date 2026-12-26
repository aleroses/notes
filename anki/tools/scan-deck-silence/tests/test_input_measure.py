"""Unit tests for measuring input MP3s and writing reports."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import report_writer
import scan_deck_silence as app
from anki_collection import Mp3Ref
from folder_source import INPUT_DECK, INPUT_PROFILE
from silence_detect import SilenceMeasure


def fake_measure(path: Path, filename: str) -> SilenceMeasure:
    flagged = filename == "lead.mp3"
    return SilenceMeasure(
        filename=filename,
        duration=2.0,
        leading_silence=0.8 if flagged else 0.0,
        trailing_silence=0.0,
        flagged=flagged,
        error=None,
    )


class InputMeasureTest(unittest.TestCase):
    def test_input_scan_writes_reports_and_leaves_originals(self) -> None:
        with tempfile.TemporaryDirectory() as raw_root:
            root = Path(raw_root)
            input_dir = root / "input"
            data_dir = root / "data"
            input_dir.mkdir()
            (input_dir / "lead.mp3").write_bytes(b"lead")
            (input_dir / "clean.mp3").write_bytes(b"clean")

            with (
                patch.object(report_writer, "DATA_DIR", data_dir),
                patch.object(app, "measure_edge_silence", side_effect=fake_measure),
                patch.object(app, "choose_review_mode", return_value=("all", 2)),
                patch.object(app, "offer_copy") as offer_copy,
                patch.object(app, "copy_flagged_files") as copy_files,
            ):
                app.scan_in_batches(
                    INPUT_PROFILE,
                    INPUT_DECK,
                    [
                        Mp3Ref(filename="clean.mp3", exists=True),
                        Mp3Ref(filename="lead.mp3", exists=True),
                    ],
                    media_folder=input_dir,
                    copy_after=True,
                    from_input=True,
                )

            report_folder = data_dir / "output-files" / "input"
            report = json.loads((report_folder / "scan-report.json").read_text(encoding="utf-8"))
            markdown = (report_folder / "scan-report.md").read_text(encoding="utf-8")

            self.assertEqual(report["profile"], "output-files")
            self.assertEqual(report["deck"], "input")
            self.assertEqual(report["flagged"], ["lead.mp3"])
            self.assertTrue(report["silence_checked"])
            self.assertIn("lead.mp3", markdown)
            self.assertTrue((input_dir / "lead.mp3").is_file())
            self.assertTrue((input_dir / "clean.mp3").is_file())
            offer_copy.assert_called_once()
            self.assertEqual(offer_copy.call_args.kwargs["media_folder"], input_dir)
            self.assertTrue(offer_copy.call_args.kwargs["from_input"])
            copy_files.assert_not_called()

    def test_anki_scan_still_reads_collection_media(self) -> None:
        with tempfile.TemporaryDirectory() as raw_root:
            root = Path(raw_root)
            media_folder = root / "collection.media"
            data_dir = root / "data"
            media_folder.mkdir()
            (media_folder / "deck.mp3").write_bytes(b"deck")
            measured_paths: list[Path] = []

            def capture_measure(path: Path, filename: str) -> SilenceMeasure:
                measured_paths.append(path)
                return fake_measure(path, filename)

            with (
                patch.object(report_writer, "DATA_DIR", data_dir),
                patch.object(app, "media_dir", return_value=media_folder),
                patch.object(app, "measure_edge_silence", side_effect=capture_measure),
                patch.object(app, "choose_review_mode", return_value=("all", 1)),
                patch.object(app, "offer_copy") as offer_copy,
            ):
                app.scan_in_batches(
                    "Ghost",
                    "Sample Deck",
                    [Mp3Ref(filename="deck.mp3", exists=True)],
                )

            self.assertEqual(measured_paths, [media_folder / "deck.mp3"])
            self.assertTrue((data_dir / "Ghost" / "Sample-Deck" / "scan-report.json").is_file())
            offer_copy.assert_called_once()


if __name__ == "__main__":
    unittest.main()
