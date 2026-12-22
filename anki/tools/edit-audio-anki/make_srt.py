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
WHISPER_MODEL = "small"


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


def detect_speech_bounds(mp3_path: Path) -> tuple[float, float]:
    duration = audio_duration(mp3_path)
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(mp3_path),
            "-af",
            f"silencedetect=noise={SILENCE_NOISE}:d={SILENCE_DURATION}",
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


def write_srt(srt_path: Path, cues: list[tuple[float, float, str]]) -> Path:
    blocks = []
    for index, (start, end, text) in enumerate(cues, start=1):
        clean = " ".join(text.split()) or mp3_fallback_text(srt_path)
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


def make_srt(mp3_path: Path, mode: str, audio_kind: str) -> Path:
    srt_path = mp3_path.with_suffix(".srt")
    if mode == "silence":
        return make_silence_srt(mp3_path, srt_path)
    return make_whisper_srt(mp3_path, srt_path, one_cue=(audio_kind == "short"))
