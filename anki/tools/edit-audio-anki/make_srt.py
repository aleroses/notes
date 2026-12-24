"""Build an SRT from leading silence or from Whisper.

Whisper supplies the text. ffmpeg silence detection supplies the speech
start and end, because Whisper often stamps the first segment at 0 even
when the clip begins with silence.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

SILENCE_NOISE = "-40dB"
SILENCE_DURATION = 0.30
LINE_SPLIT_DURATION = 0.45
WHISPER_MODEL = "small"
MIN_LINE_SPAN = 0.05


def format_timestamp(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def audio_duration(mp3_path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp3_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def detect_silence_spans(
    mp3_path: Path,
    min_duration: float,
) -> list[tuple[float, float]]:
    duration = audio_duration(mp3_path)
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(mp3_path),
            "-af",
            f"silencedetect=noise={SILENCE_NOISE}:d={min_duration}",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    log = result.stderr
    starts = [float(value) for value in re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(value) for value in re.findall(r"silence_end: ([0-9.]+)", log)]
    spans = []
    for index, start in enumerate(starts):
        end = ends[index] if index < len(ends) else duration
        if end < start:
            continue
        spans.append((start, end))
    return spans


def detect_speech_bounds(mp3_path: Path) -> tuple[float, float]:
    duration = audio_duration(mp3_path)
    spans = detect_silence_spans(mp3_path, SILENCE_DURATION)
    starts = [start for start, _end in spans]
    ends = [end for _start, end in spans]

    speech_start = 0.0
    if starts and starts[0] <= 0.05 and ends:
        speech_start = ends[0]

    speech_end = duration
    if starts and starts[-1] > speech_start:
        last_silence_start = starts[-1]
        last_silence_goes_to_end = len(ends) < len(starts) or (
            ends and abs(ends[-1] - duration) < 0.15
        )
        if last_silence_goes_to_end and last_silence_start > speech_start:
            speech_end = last_silence_start

    if speech_end <= speech_start:
        speech_end = duration
    return speech_start, speech_end


def speech_line_spans(mp3_path: Path) -> list[tuple[float, float]]:
    """Split speech on internal pauses of LINE_SPLIT_DURATION or longer."""
    speech_start, speech_end = detect_speech_bounds(mp3_path)
    internal = []
    for start, end in detect_silence_spans(mp3_path, LINE_SPLIT_DURATION):
        if start <= speech_start + 0.05:
            continue
        if end >= speech_end - 0.05:
            continue
        if start >= speech_end or end <= speech_start:
            continue
        internal.append((max(start, speech_start), min(end, speech_end)))

    spans = []
    cursor = speech_start
    for start, end in internal:
        if start - cursor >= MIN_LINE_SPAN:
            spans.append((cursor, start))
        cursor = max(cursor, end)
    if speech_end - cursor >= MIN_LINE_SPAN:
        spans.append((cursor, speech_end))
    if not spans:
        return [(speech_start, speech_end)]
    return spans


def write_srt(
    srt_path: Path,
    cues: list[tuple[float, float, str]],
    fallback: str | None = None,
) -> Path:
    blocks = []
    empty_text = fallback or mp3_fallback_text(srt_path)
    for index, (start, end, text) in enumerate(cues, start=1):
        clean = " ".join(text.split()) or empty_text
        blocks.append(
            f"{index}\n{format_timestamp(start)} --> {format_timestamp(end)}\n{clean}\n"
        )
    srt_path.write_text("\n".join(blocks), encoding="utf-8")
    return srt_path


def mp3_fallback_text(srt_path: Path) -> str:
    return srt_path.stem


def make_silence_srt(mp3_path: Path, srt_path: Path) -> Path:
    start, end = detect_speech_bounds(mp3_path)
    return write_srt(srt_path, [(start, end, mp3_path.stem)])


def align_cues_to_speech(
    cues: list[tuple[float, float, str]],
    speech_start: float,
    speech_end: float,
) -> list[tuple[float, float, str]]:
    aligned = []
    for start, end, text in cues:
        start = max(start, speech_start)
        end = min(end, speech_end)
        if end <= start:
            continue
        aligned.append((start, end, text))

    if not aligned:
        text = " ".join(item[2] for item in cues)
        return [(speech_start, speech_end, text)]

    first_start, first_end, first_text = aligned[0]
    aligned[0] = (speech_start, first_end, first_text)
    last_start, last_end, last_text = aligned[-1]
    aligned[-1] = (last_start, speech_end, last_text)
    if aligned[-1][1] <= aligned[-1][0]:
        aligned[-1] = (speech_start, speech_end, last_text)
    return aligned


def load_whisper_model():
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "Falta faster-whisper.\n"
            "Instálalo con:\n"
            "    python3 -m pip install -r requirements.txt"
        ) from exc

    return WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")


def make_whisper_srt(
    mp3_path: Path,
    srt_path: Path,
    one_cue: bool,
    model=None,
) -> Path:
    if model is None:
        model = load_whisper_model()
    segments, _info = model.transcribe(str(mp3_path), language="en")
    cues = []
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        cues.append((float(segment.start), float(segment.end), text))

    speech_start, speech_end = detect_speech_bounds(mp3_path)
    if not cues:
        cues = [(speech_start, speech_end, mp3_path.stem)]
    elif one_cue:
        text = " ".join(item[2] for item in cues)
        cues = [(speech_start, speech_end, text)]
    else:
        cues = align_cues_to_speech(cues, speech_start, speech_end)

    return write_srt(srt_path, cues)


def collect_whisper_words(segments) -> list[tuple[float, float, str]]:
    words = []
    for segment in segments:
        segment_words = getattr(segment, "words", None)
        if segment_words:
            for word in segment_words:
                text = (word.word or "").strip()
                if not text:
                    continue
                words.append((float(word.start), float(word.end), text))
            continue
        text = (segment.text or "").strip()
        if text:
            words.append((float(segment.start), float(segment.end), text))
    return words


def nearest_span_index(spans: list[tuple[float, float]], moment: float) -> int:
    for index, (start, end) in enumerate(spans):
        if start <= moment <= end:
            return index
    best_index = 0
    best_distance = None
    for index, (start, end) in enumerate(spans):
        distance = start - moment if moment < start else moment - end
        if best_distance is None or distance < best_distance:
            best_index = index
            best_distance = distance
    return best_index


def assign_text_to_spans(
    spans: list[tuple[float, float]],
    words: list[tuple[float, float, str]],
    fallback: str,
) -> list[tuple[float, float, str]]:
    if len(spans) == 1:
        text = " ".join(item[2] for item in words).strip() or fallback
        return [(spans[0][0], spans[0][1], text)]

    buckets: list[list[str]] = [[] for _ in spans]
    for start, end, text in words:
        midpoint = (start + end) / 2.0
        buckets[nearest_span_index(spans, midpoint)].append(text)

    cues = []
    for (start, end), bucket in zip(spans, buckets):
        text = " ".join(bucket).strip() or fallback
        cues.append((start, end, text))
    return cues


def make_work_srt(mp3_path: Path, srt_path: Path, model=None) -> Path:
    """Always transcribe with Whisper and split lines on 0.45 s pauses."""
    if model is None:
        model = load_whisper_model()
    segments, _info = model.transcribe(
        str(mp3_path),
        language="en",
        word_timestamps=True,
    )
    words = collect_whisper_words(segments)
    spans = speech_line_spans(mp3_path)
    cues = assign_text_to_spans(spans, words, mp3_path.stem)
    return write_srt(srt_path, cues, fallback=mp3_path.stem)


def generated_srt_path(mp3_path: Path) -> Path:
    """Hidden comparison file. The leading dot keeps --cut from treating it as a work SRT."""
    return mp3_path.with_name(f".{mp3_path.stem}.generated.srt")


def leftover_generated_srt_path(mp3_path: Path) -> Path:
    return mp3_path.with_name(f"{mp3_path.stem}.generated.srt")


def make_srt(mp3_path: Path, mode: str, audio_kind: str) -> Path:
    srt_path = mp3_path.with_suffix(".srt")
    if mode == "silence":
        return make_silence_srt(mp3_path, srt_path)
    return make_whisper_srt(mp3_path, srt_path, one_cue=(audio_kind == "short"))
