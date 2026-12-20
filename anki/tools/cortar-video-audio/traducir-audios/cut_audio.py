"""Trim a short MP3 from its SRT and keep the original filename."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from make_srt import audio_duration

START_PADDING = 0.10
END_PADDING = 0.10


def to_seconds(timestamp) -> float:
    return (
        timestamp.hours * 3600
        + timestamp.minutes * 60
        + timestamp.seconds
        + timestamp.milliseconds / 1000
    )


def read_srt_bounds(srt_path: Path) -> tuple[float, float]:
    try:
        import pysrt
    except ImportError as exc:
        raise RuntimeError(
            "Falta pysrt.\n"
            "Instálalo con:\n"
            "    python3 -m pip install -r requirements.txt"
        ) from exc

    try:
        cues = pysrt.open(str(srt_path), encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise RuntimeError(
            f"No pude leer {srt_path.name} como UTF-8. "
            "Guarda el SRT en UTF-8 y vuelve a intentar."
        ) from exc
    except Exception as exc:
        raise RuntimeError(f"No pude leer el SRT {srt_path.name}: {exc}") from exc

    if len(cues) == 0:
        raise RuntimeError(f"El SRT no tiene subtítulos: {srt_path.name}")

    start = to_seconds(cues[0].start)
    end = to_seconds(cues[-1].end)
    if end <= start:
        raise RuntimeError(
            f"El SRT no tiene una duración válida "
            f"({start:.3f} → {end:.3f}): {srt_path.name}"
        )
    return start, end


def padded_bounds(
    cue_start: float,
    cue_end: float,
    duration: float,
    start_padding: float = START_PADDING,
    end_padding: float = END_PADDING,
) -> tuple[float, float]:
    start = max(0.0, cue_start - start_padding)
    end = min(duration, cue_end + end_padding)
    if end <= start:
        raise RuntimeError(
            f"El corte no tiene duración ({start:.3f} → {end:.3f})."
        )
    return start, end


def prepare_output_dir(output_root: Path, mp3_path: Path, srt_path: Path) -> Path:
    root = output_root.expanduser().resolve()
    run_dir = (root / mp3_path.stem).resolve()
    if root != run_dir.parent:
        raise RuntimeError(f"No puedo usar este nombre de salida: {mp3_path.stem}")

    for source in (mp3_path, srt_path):
        resolved = source.resolve()
        if resolved == run_dir or run_dir in resolved.parents:
            raise RuntimeError(
                "El archivo de entrada está dentro de la carpeta de salida.\n"
                f"    {resolved}\n"
                "Muévelo fuera de output_files/ y vuelve a ejecutar."
            )

    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    return run_dir


def cut_clip(mp3_path: Path, start: float, duration: float, output_audio: Path) -> None:
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        f"{start:.3f}",
        "-i",
        str(mp3_path),
        "-t",
        f"{duration:.3f}",
        "-acodec",
        "libmp3lame",
        "-q:a",
        "2",
        str(output_audio),
    ]
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"ffmpeg falló al recortar {output_audio.name}, código {exc.returncode}"
        ) from exc


def cut_short_audio(
    mp3_path: Path,
    srt_path: Path,
    output_root: Path,
    start_padding: float = START_PADDING,
    end_padding: float = END_PADDING,
) -> Path:
    if start_padding < 0 or end_padding < 0:
        raise RuntimeError("Los márgenes tienen que ser 0 o mayores.")

    cue_start, cue_end = read_srt_bounds(srt_path)
    duration = audio_duration(mp3_path)
    start, end = padded_bounds(
        cue_start,
        cue_end,
        duration,
        start_padding,
        end_padding,
    )
    run_dir = prepare_output_dir(output_root, mp3_path, srt_path)
    output_audio = run_dir / mp3_path.name
    cut_clip(mp3_path, start, end - start, output_audio)
    return output_audio
