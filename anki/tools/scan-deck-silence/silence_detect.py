"""Measure leading and trailing silence in MP3 files with ffmpeg."""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

NOISE_DB = -40
DEFAULT_MIN_SILENCE_SECONDS = 0.3
MAX_MIN_SILENCE_SECONDS = 30.0
EDGE_TOLERANCE_SECONDS = 0.15
_min_silence_seconds = DEFAULT_MIN_SILENCE_SECONDS

SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END_RE = re.compile(
    r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)"
)


@dataclass(frozen=True)
class SilenceSpan:
    start: float
    end: float
    duration: float


@dataclass(frozen=True)
class SilenceMeasure:
    filename: str
    duration: float | None
    leading_silence: float
    trailing_silence: float
    flagged: bool
    error: str | None = None


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def current_min_silence_seconds() -> float:
    return _min_silence_seconds


def set_min_silence_seconds(value: float) -> None:
    """Set the minimum edge silence used for this run."""
    global _min_silence_seconds
    _min_silence_seconds = round(float(value), 3)


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def detect_silence_spans(path: Path, duration: float) -> list[SilenceSpan]:
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(path),
            "-af",
            f"silencedetect=noise={NOISE_DB}dB:d={current_min_silence_seconds()}",
            "-f",
            "null",
            "-",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip().splitlines()
        message = detail[-1] if detail else "ffmpeg failed"
        raise RuntimeError(message)

    spans: list[SilenceSpan] = []
    pending_start: float | None = None
    for line in result.stderr.splitlines():
        start_match = SILENCE_START_RE.search(line)
        if start_match:
            pending_start = float(start_match.group(1))
            continue
        end_match = SILENCE_END_RE.search(line)
        if end_match and pending_start is not None:
            end = float(end_match.group(1))
            span_duration = float(end_match.group(2))
            spans.append(SilenceSpan(start=pending_start, end=end, duration=span_duration))
            pending_start = None
    if pending_start is not None and duration > pending_start:
        spans.append(
            SilenceSpan(
                start=pending_start,
                end=duration,
                duration=duration - pending_start,
            )
        )
    return spans


def measure_edge_silence(path: Path, filename: str) -> SilenceMeasure:
    """Return leading and trailing silence, ignoring silence in the middle."""
    try:
        duration = probe_duration(path)
        spans = detect_silence_spans(path, duration)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        return SilenceMeasure(
            filename=filename,
            duration=None,
            leading_silence=0.0,
            trailing_silence=0.0,
            flagged=False,
            error=str(error),
        )

    leading = 0.0
    trailing = 0.0
    for span in spans:
        if span.start <= EDGE_TOLERANCE_SECONDS:
            leading = max(leading, span.duration)
        if span.end >= duration - EDGE_TOLERANCE_SECONDS:
            trailing = max(trailing, span.duration)

    min_silence = current_min_silence_seconds()
    flagged = leading >= min_silence or trailing >= min_silence
    return SilenceMeasure(
        filename=filename,
        duration=duration,
        leading_silence=leading,
        trailing_silence=trailing,
        flagged=flagged,
    )
