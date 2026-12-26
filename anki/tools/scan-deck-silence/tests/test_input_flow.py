"""Unit tests for the stage 1 source menu and input listing flow."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import scan_deck_silence as app
from anki_collection import Mp3Ref
from folder_source import list_input_mp3s
from terminal_ui import choose_source


class ChooseSourceTest(unittest.TestCase):
    def test_anki_choice_returns_anki(self) -> None:
        prompt = Mock()
        prompt.ask.return_value = "Anki"
        with patch("terminal_ui.questionary.select", return_value=prompt) as select:
            self.assertEqual(choose_source(), "anki")
        select.assert_called_once()
        self.assertEqual(select.call_args.args[0], "¿De dónde salen los MP3?")
        self.assertEqual(select.call_args.kwargs["choices"], ["Anki", "Carpeta input"])

    def test_input_choice_returns_input(self) -> None:
        prompt = Mock()
        prompt.ask.return_value = "Carpeta input"
        with patch("terminal_ui.questionary.select", return_value=prompt):
            self.assertEqual(choose_source(), "input")

    def test_cancelled_choice_exits(self) -> None:
        prompt = Mock()
        prompt.ask.return_value = None
        with patch("terminal_ui.questionary.select", return_value=prompt):
            with self.assertRaises(SystemExit):
                choose_source()


class MainRoutingTest(unittest.TestCase):
    def test_missing_ffmpeg_stops_before_the_source_menu(self) -> None:
        with (
            patch.object(app, "require_tty"),
            patch.object(app, "show_banner"),
            patch.object(app, "ffmpeg_available", return_value=False),
            patch.object(app, "print_error") as error,
            patch.object(app, "choose_source") as choose,
            patch.object(app, "run_input_scan") as listing,
            patch.object(app, "run_anki_scan") as anki,
        ):
            self.assertEqual(app.main(), 1)

        error.assert_called_once()
        choose.assert_not_called()
        listing.assert_not_called()
        anki.assert_not_called()

    def test_input_choice_lists_input_and_skips_anki(self) -> None:
        with (
            patch.object(app, "require_tty"),
            patch.object(app, "show_banner"),
            patch.object(app, "ffmpeg_available", return_value=True),
            patch.object(app, "choose_source", return_value="input"),
            patch.object(app, "run_input_scan", return_value=0) as listing,
            patch.object(app, "run_anki_scan", return_value=0) as anki,
        ):
            self.assertEqual(app.main(), 0)

        listing.assert_called_once_with()
        anki.assert_not_called()

    def test_anki_choice_keeps_the_anki_scan(self) -> None:
        with (
            patch.object(app, "require_tty"),
            patch.object(app, "show_banner"),
            patch.object(app, "ffmpeg_available", return_value=True),
            patch.object(app, "choose_source", return_value="anki"),
            patch.object(app, "run_input_scan", return_value=0) as listing,
            patch.object(app, "run_anki_scan", return_value=0) as anki,
        ):
            self.assertEqual(app.main(), 0)

        anki.assert_called_once_with()
        listing.assert_not_called()


class InputListingTest(unittest.TestCase):
    def test_empty_input_warns_and_does_not_measure(self) -> None:
        with tempfile.TemporaryDirectory() as raw_folder:
            folder = Path(raw_folder)
            with (
                patch.object(app, "ensure_input_dir", return_value=folder),
                patch.object(app, "list_input_mp3s", side_effect=list_input_mp3s),
                patch.object(app, "show_input_folder"),
                patch.object(app, "show_input_mp3s") as show_mp3s,
                patch.object(app, "print_warn") as warn,
                patch.object(app, "measure_edge_silence") as measure,
                patch.object(app, "list_profiles") as profiles,
                patch.object(app, "scan_in_batches") as scan,
            ):
                self.assertEqual(app.run_input_scan(), 0)

        warn.assert_called_once()
        show_mp3s.assert_not_called()
        measure.assert_not_called()
        profiles.assert_not_called()
        scan.assert_not_called()

    def test_input_scan_measures_loose_mp3s_without_copying(self) -> None:
        with tempfile.TemporaryDirectory() as raw_folder:
            folder = Path(raw_folder)
            (folder / "clip.mp3").write_bytes(b"mp3")
            nested = folder / "lesson-a"
            nested.mkdir()
            (nested / "nested.mp3").write_bytes(b"mp3")

            with (
                patch.object(app, "ensure_input_dir", return_value=folder),
                patch.object(app, "list_input_mp3s", side_effect=list_input_mp3s),
                patch.object(app, "show_input_folder") as show_folder,
                patch.object(app, "show_input_mp3s") as show_mp3s,
                patch.object(app, "print_warn") as warn,
                patch.object(app, "print_muted"),
                patch.object(app, "choose_min_silence", return_value=0.3),
                patch.object(app, "set_min_silence_seconds"),
                patch.object(app, "show_min_silence"),
                patch.object(app, "list_profiles") as profiles,
                patch.object(app, "scan_in_batches") as scan,
                patch.object(app, "offer_copy") as offer_copy,
            ):
                self.assertEqual(app.run_input_scan(), 0)

        show_folder.assert_called_once()
        shown = show_mp3s.call_args.args[0]
        self.assertEqual(shown, [Mp3Ref(filename="clip.mp3", exists=True)])
        warn.assert_not_called()
        profiles.assert_not_called()
        offer_copy.assert_not_called()
        scan.assert_called_once()
        args, kwargs = scan.call_args
        self.assertEqual(args[0], "output-files")
        self.assertEqual(args[1], "input")
        self.assertEqual(args[2], [Mp3Ref(filename="clip.mp3", exists=True)])
        self.assertEqual(kwargs["media_folder"], folder)
        self.assertFalse(kwargs["copy_after"])
        self.assertTrue(kwargs["from_input"])


class AnkiScanGuardTest(unittest.TestCase):
    def test_anki_scan_still_requires_a_profile(self) -> None:
        with (
            patch.object(app, "list_profiles", return_value=[]),
            patch.object(app, "print_error") as error,
            patch.object(app, "choose_profile") as choose_profile,
            patch.object(app, "list_input_mp3s") as listing,
        ):
            self.assertEqual(app.run_anki_scan(), 1)

        error.assert_called_once()
        choose_profile.assert_not_called()
        listing.assert_not_called()


if __name__ == "__main__":
    unittest.main()
