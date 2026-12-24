"""Unit tests for SRT timing, line splits, and generated paths."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from make_srt import (
    assign_text_to_spans,
    format_timestamp,
    generated_srt_path,
    leftover_generated_srt_path,
    nearest_span_index,
    speech_line_spans,
    write_srt,
)


class FormatTimestampTests(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(format_timestamp(0), "00:00:00,000")

    def test_speech_example(self):
        self.assertEqual(format_timestamp(0.402), "00:00:00,402")
        self.assertEqual(format_timestamp(1.486), "00:00:01,486")

    def test_negative_clamps_to_zero(self):
        self.assertEqual(format_timestamp(-1.5), "00:00:00,000")

    def test_hours(self):
        self.assertEqual(format_timestamp(3661.007), "01:01:01,007")


class GeneratedPathTests(unittest.TestCase):
    def test_hidden_generated_name(self):
        mp3 = Path("/tmp/episode.mp3")
        self.assertEqual(generated_srt_path(mp3).name, ".episode.generated.srt")

    def test_leftover_generated_name(self):
        mp3 = Path("/tmp/episode.mp3")
        self.assertEqual(leftover_generated_srt_path(mp3).name, "episode.generated.srt")


class WriteSrtTests(unittest.TestCase):
    def test_writes_cues_and_fallback_text(self):
        with tempfile.TemporaryDirectory() as folder:
            srt_path = Path(folder) / "episode.srt"
            write_srt(srt_path, [(0.4, 1.5, "  ")], fallback="episode")
            text = srt_path.read_text(encoding="utf-8")
        self.assertIn("1\n00:00:00,400 --> 00:00:01,500\nepisode\n", text)


class SpanTextTests(unittest.TestCase):
    def test_nearest_span_uses_containing_or_closest(self):
        spans = [(0.0, 1.0), (2.0, 3.0)]
        self.assertEqual(nearest_span_index(spans, 0.4), 0)
        self.assertEqual(nearest_span_index(spans, 2.5), 1)
        self.assertEqual(nearest_span_index(spans, 1.6), 1)

    def test_one_span_joins_all_words(self):
        cues = assign_text_to_spans(
            [(0.4, 1.5)],
            [(0.4, 0.8, "You're"), (0.8, 1.5, "sweating")],
            "episode",
        )
        self.assertEqual(cues, [(0.4, 1.5, "You're sweating")])

    def test_words_go_to_the_span_of_their_midpoint(self):
        cues = assign_text_to_spans(
            [(0.0, 1.0), (2.0, 3.0)],
            [(0.1, 0.4, "Hello"), (2.1, 2.5, "there")],
            "episode",
        )
        self.assertEqual(
            cues,
            [(0.0, 1.0, "Hello"), (2.0, 3.0, "there")],
        )


class SpeechLineSpanTests(unittest.TestCase):
    def test_short_internal_pause_stays_one_line(self):
        with patch("make_srt.detect_speech_bounds", return_value=(0.2, 2.0)):
            with patch("make_srt.detect_silence_spans", return_value=[]) as detect:
                spans = speech_line_spans(Path("episode.mp3"))
        detect.assert_called_once()
        self.assertEqual(detect.call_args.args[1], 0.45)
        self.assertEqual(spans, [(0.2, 2.0)])

    def test_pause_of_045_or_more_splits_lines(self):
        with patch("make_srt.detect_speech_bounds", return_value=(0.2, 3.0)):
            with patch(
                "make_srt.detect_silence_spans",
                return_value=[(1.0, 1.5)],
            ) as detect:
                spans = speech_line_spans(Path("episode.mp3"))
        self.assertEqual(detect.call_args.args[1], 0.45)
        self.assertEqual(spans, [(0.2, 1.0), (1.5, 3.0)])

    def test_leading_and_trailing_silence_do_not_split(self):
        with patch("make_srt.detect_speech_bounds", return_value=(0.4, 2.0)):
            with patch(
                "make_srt.detect_silence_spans",
                return_value=[(0.0, 0.4), (2.0, 2.5)],
            ):
                spans = speech_line_spans(Path("episode.mp3"))
        self.assertEqual(spans, [(0.4, 2.0)])


if __name__ == "__main__":
    unittest.main()
