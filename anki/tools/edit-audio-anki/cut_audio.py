"""Trim a short MP3, or cut a long MP3 into one file per SRT cue."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from anki_export import cut_audio_name
from make_srt import audio_duration

START_PADDING = 0.15
END_PADDING = 0.20


def to_seconds(timestamp) -> float:
    return (
        timestamp.hours * 3600
        + timestamp.minutes * 60
        + timestamp.seconds
        + timestamp.milliseconds / 1000
    )


def load_srt(srt_path: Path):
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
    return cues


def read_srt_bounds(srt_path: Path) -> tuple[float, float]:
    cues = load_srt(srt_path)
    start = to_seconds(cues[0].start)
    end = to_seconds(cues[-1].end)
    if end <= start:
        raise RuntimeError(
            f"El SRT no tiene una duración válida "
            f"({start:.3f} → {end:.3f}): {srt_path.name}"
        )
    return start, end


def read_srt_cues(srt_path: Path) -> list[dict]:
    jobs = []
    for index, cue in enumerate(load_srt(srt_path), start=1):
        start = to_seconds(cue.start)
        end = to_seconds(cue.end)
        if end <= start:
            raise RuntimeError(
                f"La línea {index} no tiene duración "
                f"({start:.3f} → {end:.3f})."
            )
        jobs.append({
            "index": index,
            "start": start,
            "end": end,
            "text": " ".join(line.strip() for line in cue.text.splitlines()),
        })
    return jobs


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


def ensure_output_root(output_root: Path) -> Path:
    root = output_root.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def previous_output_paths(output_root: Path, stem: str) -> tuple[Path, Path]:
    root = output_root.expanduser().resolve()
    return root / stem, root / f"{stem}.mp3"


def clear_previous_output(output_root: Path, stem: str) -> bool:
    folder, loose = previous_output_paths(output_root, stem)
    replaced = folder.exists() or loose.exists()
    if folder.exists():
        shutil.rmtree(folder)
    if loose.exists():
        loose.unlink()
    return replaced


def prepare_output_dir(output_root: Path, mp3_path: Path, srt_path: Path) -> Path:
    root = ensure_output_root(output_root)
    run_dir = (root / mp3_path.stem).resolve()
    if root != run_dir.parent:
        raise RuntimeError(f"No puedo usar este nombre de salida: {mp3_path.stem}")

    for source in (mp3_path, srt_path):
        resolved = source.resolve()
        if resolved == run_dir or run_dir in resolved.parents:
            raise RuntimeError(
                "El archivo de entrada está dentro de la carpeta de salida.\n"
                f"    {resolved}\n"
                "Muévelo fuera de data/output_files/ y vuelve a ejecutar."
            )

    clear_previous_output(root, mp3_path.stem)
    run_dir.mkdir(parents=True)
    return run_dir


def prepare_loose_output(output_root: Path, mp3_path: Path, srt_path: Path) -> Path:
    root = ensure_output_root(output_root)
    output_audio = (root / mp3_path.name).resolve()
    if root != output_audio.parent:
        raise RuntimeError(f"No puedo usar este nombre de salida: {mp3_path.name}")

    for source in (mp3_path, srt_path):
        resolved = source.resolve()
        if resolved == output_audio:
            raise RuntimeError(
                "El archivo de entrada coincide con la salida suelta.\n"
                f"    {resolved}\n"
                "Usa otra carpeta de salida y vuelve a ejecutar."
            )

    clear_previous_output(root, mp3_path.stem)
    return output_audio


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
    loose: bool = False,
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
    if loose:
        output_audio = prepare_loose_output(output_root, mp3_path, srt_path)
    else:
        run_dir = prepare_output_dir(output_root, mp3_path, srt_path)
        output_audio = run_dir / mp3_path.name
    cut_clip(mp3_path, start, end - start, output_audio)
    return output_audio


def cut_long_audio(
    mp3_path: Path,
    srt_path: Path,
    output_root: Path,
    start_padding: float = START_PADDING,
    end_padding: float = END_PADDING,
) -> tuple[Path, list[dict]]:
    if start_padding < 0 or end_padding < 0:
        raise RuntimeError("Los márgenes tienen que ser 0 o mayores.")

    cues = read_srt_cues(srt_path)
    duration = audio_duration(mp3_path)
    run_dir = prepare_output_dir(output_root, mp3_path, srt_path)
    jobs = []
    cue_count = len(cues)
    for cue in cues:
        start, end = padded_bounds(
            cue["start"],
            cue["end"],
            duration,
            start_padding,
            end_padding,
        )
        audio_name = cut_audio_name(mp3_path.stem, cue["index"], cue_count)
        output_audio = run_dir / audio_name
        cut_clip(mp3_path, start, end - start, output_audio)
        jobs.append({
            "index": cue["index"],
            "text": cue["text"],
            "audio_name": audio_name,
            "audio_path": output_audio,
        })
    return run_dir, jobs
