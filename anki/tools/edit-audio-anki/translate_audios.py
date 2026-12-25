#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cut an MP3 from an SRT, optionally translate, and write Anki files.

The current command is python3 edit_audio_anki.py.
This module still holds the program and can also be run as
python3 translate_audios.py.

Reads data/ and writes data/output_files/<name>/.
A MP3 and an SRT can also be passed on the command line.

Translation is optional: --translator none, google, or deepl.
Google needs no key. A DeepL key is asked once and then reused from a local file that Git ignores.
The ZIP is optional. Without --zip or --no-zip, the script asks in the terminal.

TSV columns, without a header:
    1. Subtitle text
    2. Translation
    3. Anki audio, as [sound:file.mp3]

Usage:
    python3 edit_audio_anki.py
    python3 edit_audio_anki.py --cut
    python3 edit_audio_anki.py episode.mp3 episode.srt

The guide is README.md.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_RAW_DIR = SCRIPT_DIR / "data"
DEFAULT_OUTPUT_ROOT = SCRIPT_DIR / "data" / "output_files"
DEFAULT_BATCH_DIR = SCRIPT_DIR / "data" / "batches"

START_PADDING = 0.15
END_PADDING = 0.20
SOURCE_LANG = "en"
TARGET_LANG = "es"

CONSOLE = None
ERR = None
BOX = None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Copia el audio, genera el SRT con Whisper y corta una o varias líneas. "
            "El TSV, la traducción y el ZIP son opcionales."
        ),
        epilog=(
            "examples:\n"
            "  python3 edit_audio_anki.py\n"
            "  python3 edit_audio_anki.py --cut --translator none --no-zip\n"
            "  python3 edit_audio_anki.py --cut episode.mp3\n"
            "  python3 edit_audio_anki.py --translator deepl --no-zip\n"
            "  python3 edit_audio_anki.py --from-scan\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "mp3",
        nargs="?",
        type=Path,
        help="MP3 concreto. Si lo omites, el script lee data/",
    )
    parser.add_argument(
        "srt",
        nargs="?",
        type=Path,
        help="SRT de ese MP3. Si lo omites, el script lee data/",
    )
    parser.add_argument(
        "--raw",
        type=Path,
        default=None,
        help="Carpeta de entrada. Por defecto: data/ junto a este script",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Carpeta de generados. Por defecto: data/output_files/ junto a este script",
    )
    parser.add_argument(
        "--translator",
        choices=["none", "google", "deepl"],
        default=None,
        help="none, google (sin clave) o deepl (con clave). Si lo omites, el script pregunta",
    )
    parser.add_argument(
        "--source",
        default=SOURCE_LANG,
        help=f"Código del idioma del subtítulo (por defecto: {SOURCE_LANG})",
    )
    parser.add_argument(
        "--target",
        default=TARGET_LANG,
        help=f"Código del idioma de la traducción (por defecto: {TARGET_LANG})",
    )
    parser.add_argument(
        "--start-padding",
        type=float,
        default=START_PADDING,
        help=f"Segundos extra antes de cada subtítulo (por defecto: {START_PADDING:.2f})",
    )
    parser.add_argument(
        "--end-padding",
        type=float,
        default=END_PADDING,
        help=f"Segundos extra después de cada subtítulo (por defecto: {END_PADDING:.2f})",
    )
    zip_flags = parser.add_mutually_exclusive_group()
    zip_flags.add_argument(
        "--zip",
        dest="create_zip",
        action="store_const",
        const=True,
        help="Crea el ZIP sin preguntar",
    )
    zip_flags.add_argument(
        "--no-zip",
        dest="create_zip",
        action="store_const",
        const=False,
        help="No crea el ZIP y no pregunta",
    )
    parser.add_argument(
        "--cut",
        action="store_true",
        help="Corta el MP3 de data/. Si falta el SRT, lo genera con Whisper",
    )
    parser.add_argument(
        "--from-scan",
        nargs="?",
        const="",
        default=None,
        metavar="CARPETA",
        help=(
            "Recorta la tanda de scan-deck-silence. "
            "Si omites la carpeta, eliges una con las flechas"
        ),
    )
    parser.set_defaults(create_zip=None)
    return parser.parse_args()


def fail(message: str) -> None:
    if ERR is not None and BOX is not None:
        from rich.panel import Panel

        ERR.print(Panel(
            message,
            title="Error",
            border_style="red",
            box=BOX.ROUNDED,
            padding=(1, 2),
        ))
    else:
        print(message, file=sys.stderr)
    raise SystemExit(1)


def ensure_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        fail(
            "Falta ffmpeg.\n"
            "Instálalo y vuelve a ejecutar este script:\n"
            "    sudo apt install ffmpeg"
        )


def ensure_python_packages():
    missing = []
    pysrt = None

    try:
        import pysrt as pysrt_module
        pysrt = pysrt_module
    except ImportError:
        missing.append("pysrt")

    try:
        import rich  # noqa: F401
    except ImportError:
        missing.append("rich")

    if missing:
        names = " ".join(missing)
        fail(
            "Faltan paquetes de Python: " + ", ".join(missing) + "\n\n"
            "En la carpeta edit-audio-anki, instálalos así:\n"
            "    python3 -m venv .venv\n"
            "    source .venv/bin/activate\n"
            "    python3 -m pip install -r requirements.txt\n\n"
            "Si ya activaste el entorno, basta con:\n"
            f"    python3 -m pip install {names}"
        )

    return pysrt


def setup_terminal() -> None:
    global CONSOLE, ERR, BOX
    from rich import box
    from rich.console import Console
    from rich.theme import Theme

    theme = Theme({
        "info": "cyan",
        "ok": "green",
        "warn": "yellow",
        "muted": "dim",
    })
    CONSOLE = Console(theme=theme)
    ERR = Console(stderr=True, theme=theme)
    BOX = box


def display_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(SCRIPT_DIR))
    except ValueError:
        return str(resolved)


def format_elapsed(seconds: float) -> str:
    total = int(round(seconds))
    minutes, secs = divmod(total, 60)
    if minutes:
        return f"{minutes} min {secs} s"
    return f"{secs} s"


def short_text(text: str, limit: int = 48) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1] + "…"


def markup(text: str) -> str:
    """Escape user text so rich does not treat it as style markup."""
    from rich.markup import escape

    return escape(text).replace("{", "(").replace("}", ")")


def show_banner(source: str, target: str) -> None:
    from rich.panel import Panel

    CONSOLE.print()
    CONSOLE.print(Panel(
        "[bold]Corta el audio, traduce cada línea y arma el paquete de Anki[/bold]\n"
        "[muted]data  →  data/output_files[/muted]",
        title="edit-audio-anki",
        subtitle=markup(f"{source} → {target}"),
        border_style="cyan",
        box=BOX.ROUNDED,
        padding=(1, 2),
    ))


def show_pair(
    mp3_file: Path,
    srt_file: Path,
    cues: int,
    source: str,
    target: str,
    start_padding: float,
    end_padding: float,
    translator_kind: str,
) -> None:
    from rich.panel import Panel

    names = f"[ok]MP3[/ok]  {markup(mp3_file.name)}\n[ok]SRT[/ok]  {markup(srt_file.name)}"
    if mp3_file.stem != srt_file.stem:
        names += "\n[muted]Nombres distintos: la salida usa el nombre del MP3[/muted]"
    if translator_kind == "none":
        mode = "sin traducción"
    elif translator_kind == "deepl":
        mode = f"DeepL · {source} → {target}"
    else:
        mode = f"Google · {source} → {target}"
    detail = (
        f"{cues} subtítulos · {mode} · "
        f"margen {start_padding:.2f} s antes y {end_padding:.2f} s después"
    )
    CONSOLE.print(Panel(
        f"{names}\n[muted]{markup(detail)}[/muted]",
        title=markup(mp3_file.stem),
        border_style="cyan",
        box=BOX.ROUNDED,
        padding=(1, 2),
    ))


def show_summary(stats: dict) -> None:
    from rich.panel import Panel
    from rich.table import Table

    failed = stats["failed"]
    border = "yellow" if failed else "green"
    title = "Listo, con avisos" if failed else "Listo"
    table = Table(box=BOX.SIMPLE, show_header=False, pad_edge=False)
    table.add_column(style="muted", min_width=16)
    table.add_column()
    table.add_row("Audios", str(stats["audios"]))
    table.add_row("Traducción", stats["translator_label"])
    table.add_row("Traducidas", str(stats["translated"]))
    table.add_row("Sin traducción", str(failed))
    table.add_row("Tiempo", format_elapsed(stats["elapsed"]))
    table.add_row("Salida", markup(display_path(stats["run_dir"])))
    if stats["tsv_path"] is None:
        table.add_row("TSV", "[muted]no creado[/muted]")
    else:
        table.add_row("TSV", markup(stats["tsv_path"].name))
    if stats["zip_path"] is None:
        table.add_row("ZIP", "[muted]no creado[/muted]")
    else:
        table.add_row("ZIP", markup(stats["zip_path"].name))
    CONSOLE.print(Panel(
        table,
        title=title,
        border_style=border,
        box=BOX.ROUNDED,
        padding=(0, 2),
    ))


def ask_zip() -> bool:
    from rich.prompt import Prompt

    if not sys.stdin.isatty():
        fail(
            "No puedo preguntar si creo el ZIP.\n"
            "Indícalo al ejecutar:\n"
            "    python3 edit_audio_anki.py --zip\n"
            "    python3 edit_audio_anki.py --no-zip"
        )

    CONSOLE.print()
    try:
        answer = Prompt.ask(
            "¿Crear el ZIP?",
            choices=["y", "n"],
            default="y",
            show_default=True,
            show_choices=True,
            case_sensitive=False,
            console=CONSOLE,
        )
    except EOFError:
        fail(
            "La respuesta del ZIP no llegó.\n"
            "    python3 edit_audio_anki.py --zip\n"
            "    python3 edit_audio_anki.py --no-zip"
        )
    return answer.strip().lower() == "y"


def ask_translator() -> str:
    from rich.prompt import Prompt

    if not sys.stdin.isatty():
        fail(
            "No puedo preguntar qué traducción usar.\n"
            "Indícalo al ejecutar:\n"
            "    python3 edit_audio_anki.py --translator none\n"
            "    python3 edit_audio_anki.py --translator google\n"
            "    python3 edit_audio_anki.py --translator deepl"
        )

    CONSOLE.print()
    try:
        answer = Prompt.ask(
            "¿Qué traducción quieres?",
            choices=["none", "google", "deepl"],
            default="google",
            show_default=True,
            show_choices=True,
            case_sensitive=False,
            console=CONSOLE,
        )
    except EOFError:
        fail(
            "La respuesta de la traducción no llegó.\n"
            "    python3 edit_audio_anki.py --translator google"
        )
    return answer.strip().lower()


def deepl_api_key() -> str:
    from rich.prompt import Prompt
    from translate_text import load_deepl_key, save_deepl_key

    key = load_deepl_key()
    if key:
        CONSOLE.print(
            "[muted]DeepL usará la clave ya indicada. "
            "No hace falta escribirla otra vez.[/muted]"
        )
        return key

    if not sys.stdin.isatty():
        fail(
            "Para DeepL hace falta escribir la clave en la terminal, "
            "definir DEEPL_API_KEY en el entorno, "
            "o tener la clave guardada de una ejecución anterior."
        )

    CONSOLE.print()
    try:
        key = Prompt.ask(
            "Clave de API de DeepL",
            password=True,
            console=CONSOLE,
        ).strip()
    except EOFError:
        fail("La clave de DeepL no llegó.")
    if not key:
        fail("La clave de DeepL está vacía.")
    save_deepl_key(key)
    CONSOLE.print(
        "[muted]La clave queda guardada en esta carpeta, fuera de Git. "
        "Las siguientes traducciones con DeepL la reutilizan.[/muted]"
    )
    return key


def build_engine(kind: str, source: str, target: str):
    from translate_text import build_engine as make_engine
    from translate_text import scrub

    secret = deepl_api_key() if kind == "deepl" else ""
    try:
        return make_engine(kind, source, target, secret)
    except RuntimeError as exc:
        fail(scrub(str(exc), secret))


def show_total(pairs_done: int, audios: int, failed: int, elapsed: float) -> None:
    from rich.panel import Panel

    border = "yellow" if failed else "green"
    CONSOLE.print(Panel(
        f"[bold]{pairs_done} audios procesados[/bold]\n"
        f"[muted]{audios} cortes · {failed} sin traducción · {format_elapsed(elapsed)}[/muted]",
        title="Sesión",
        border_style=border,
        box=BOX.ROUNDED,
        padding=(1, 2),
    ))
    CONSOLE.print()


def to_seconds(t) -> float:
    return (
        t.hours * 3600
        + t.minutes * 60
        + t.seconds
        + t.milliseconds / 1000
    )


def require_file(path: Path, suffix: str, label: str) -> Path:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        fail(f"No encuentro el {label}: {path}")
    if resolved.suffix.lower() != suffix:
        fail(f"El {label} tiene que ser un {suffix}: {path}")
    return resolved


def list_media(folder: Path, suffix: str) -> list[Path]:
    return sorted(
        (
            path for path in folder.iterdir()
            if path.is_file()
            and not path.name.startswith(".")
            and not path.name.endswith(".generated.srt")
            and path.suffix.lower() == suffix
        ),
        key=lambda path: path.name.lower(),
    )


def discover_mp3s(raw_dir: Path) -> list[Path]:
    raw_dir = raw_dir.expanduser().resolve()
    if not raw_dir.exists():
        raw_dir.mkdir(parents=True, exist_ok=True)
    if not raw_dir.is_dir():
        fail(f"La entrada no es una carpeta: {raw_dir}")

    mp3s = list_media(raw_dir, ".mp3")
    srts = list_media(raw_dir, ".srt")
    location = display_path(raw_dir)
    if not mp3s and not srts:
        fail(
            f"No hay audio en {location}.\n\n"
            "Copia un archivo .mp3 ahí, y vuelve a ejecutar:\n"
            "    python3 edit_audio_anki.py --cut"
        )
    if not mp3s:
        fail(f"En {location} hay subtítulos. Falta el archivo .mp3.")
    return mp3s


def pair_cut_inputs(mp3s: list[Path], raw_dir: Path) -> list[tuple[Path, Path | None]]:
    srts = list_media(raw_dir, ".srt")
    if len(mp3s) == 1 and len(srts) == 1:
        return [(mp3s[0], srts[0])]

    srt_by_stem = {srt.stem: srt for srt in srts}
    pairs = []
    for mp3 in mp3s:
        pairs.append((mp3, srt_by_stem.get(mp3.stem)))
    return pairs


def resolve_cut_inputs(args: argparse.Namespace) -> list[tuple[Path, Path | None]]:
    has_mp3 = args.mp3 is not None
    has_srt = args.srt is not None
    if has_srt and not has_mp3:
        fail(
            "Pasa el MP3 junto con el SRT, o no pases ninguno para leer data/.\n"
            "    python3 edit_audio_anki.py --cut\n"
            "    python3 edit_audio_anki.py --cut episode.mp3"
        )
    if has_mp3 and has_srt:
        mp3_file = require_file(args.mp3, ".mp3", "MP3")
        srt_file = require_file(args.srt, ".srt", "SRT")
        if mp3_file == srt_file:
            fail("El MP3 y el SRT son el mismo archivo.")
        return [(mp3_file, srt_file)]
    if has_mp3:
        mp3_file = require_file(args.mp3, ".mp3", "MP3")
        sibling = mp3_file.with_suffix(".srt")
        return [(mp3_file, sibling if sibling.is_file() else None)]

    raw_dir = (args.raw if args.raw is not None else DEFAULT_RAW_DIR).expanduser().resolve()
    return pair_cut_inputs(discover_mp3s(raw_dir), raw_dir)


def ensure_cut_srt(mp3_file: Path, srt_file: Path | None) -> Path:
    if srt_file is not None and srt_file.is_file():
        return srt_file
    from make_srt import make_work_srt
    from terminal_ui import generating_srt, print_muted, show_srt

    work_srt = mp3_file.with_suffix(".srt")
    print_muted(f"No hay SRT para {mp3_file.name}. Lo genero con Whisper.")
    with generating_srt():
        make_work_srt(mp3_file, work_srt)
    show_srt(work_srt)
    return work_srt


def load_subtitles(pysrt, srt_file: Path):
    try:
        return pysrt.open(str(srt_file), encoding="utf-8")
    except UnicodeDecodeError:
        fail(
            f"No pude leer {srt_file.name} como UTF-8. "
            "Guarda el SRT en UTF-8 y vuelve a intentar."
        )
    except Exception as exc:
        fail(f"No pude leer el SRT {srt_file.name}: {exc}")


def plan_cuts(subs, start_padding: float, end_padding: float) -> list[dict]:
    jobs = []
    for index, sub in enumerate(subs, start=1):
        original_start = to_seconds(sub.start)
        original_end = to_seconds(sub.end)
        start = max(0.0, original_start - start_padding)
        end = original_end + end_padding
        duration = end - start
        if duration <= 0:
            fail(
                f"La línea {index} no tiene duración "
                f"({original_start:.3f} → {original_end:.3f})."
            )
        jobs.append({
            "index": index,
            "start": start,
            "duration": duration,
            "text": " ".join(line.strip() for line in sub.text.splitlines()),
        })
    return jobs


def uses_parent_folder(audio_count: int, create_tsv: bool, create_zip: bool) -> bool:
    return audio_count > 1 or create_tsv or create_zip


def prepare_run_dir(output_root: Path, base_name: str, inputs: list[Path]) -> tuple[Path, bool]:
    from cut_audio import clear_previous_output, ensure_output_root

    root = ensure_output_root(output_root)
    run_dir = (root / base_name).resolve()
    if root != run_dir.parent:
        fail(f"No puedo usar este nombre de salida: {base_name}")

    for src in inputs:
        if src == run_dir or run_dir in src.parents:
            fail(
                "El archivo de entrada está dentro de la carpeta de salida.\n"
                f"    {src}\n"
                "Muévelo fuera de data/output_files/ y vuelve a ejecutar."
            )

    replaced = clear_previous_output(root, base_name)
    run_dir.mkdir(parents=True)
    return run_dir, replaced


def prepare_loose_run(output_root: Path, mp3_file: Path, inputs: list[Path]) -> tuple[Path, bool]:
    from cut_audio import clear_previous_output, ensure_output_root

    root = ensure_output_root(output_root)
    output_audio = (root / mp3_file.name).resolve()
    if root != output_audio.parent:
        fail(f"No puedo usar este nombre de salida: {mp3_file.name}")

    for src in inputs:
        if src.resolve() == output_audio:
            fail(
                "El archivo de entrada coincide con la salida suelta.\n"
                f"    {src}\n"
                "Usa otra carpeta de salida y vuelve a ejecutar."
            )

    replaced = clear_previous_output(root, mp3_file.stem)
    return output_audio, replaced


def cut_line(mp3_file: Path, start: float, duration: float, output_audio: Path, index: int) -> None:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        f"{start:.3f}",
        "-i",
        str(mp3_file),
        "-t",
        f"{duration:.3f}",
        "-acodec",
        "libmp3lame",
        "-q:a",
        "2",
        str(output_audio),
    ]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as exc:
        fail(
            f"ffmpeg falló en la línea {index} ({output_audio.name}), "
            f"código {exc.returncode}"
        )


def process_pair(
    pair,
    args,
    pysrt,
    engine: dict,
    output_root: Path,
    create_zip: bool,
    create_tsv: bool = True,
) -> dict:
    from anki_export import cut_audio_name, write_tsv, write_zip
    from rich.progress import (
        BarColumn,
        MofNCompleteColumn,
        Progress,
        SpinnerColumn,
        TextColumn,
        TimeElapsedColumn,
    )
    from translate_text import deepl_translations, translate_line

    mp3_file, srt_file = pair
    base_name = mp3_file.stem
    if not base_name or base_name in {".", ".."}:
        fail(f"El MP3 no tiene un nombre utilizable: {mp3_file.name}")

    subs = load_subtitles(pysrt, srt_file)
    if len(subs) == 0:
        fail(f"El SRT no tiene subtítulos: {srt_file.name}")

    jobs = plan_cuts(subs, args.start_padding, args.end_padding)
    show_pair(
        mp3_file,
        srt_file,
        len(jobs),
        args.source,
        args.target,
        args.start_padding,
        args.end_padding,
        engine["kind"],
    )

    loose = not uses_parent_folder(len(jobs), create_tsv, create_zip)
    if loose:
        output_audio, replaced = prepare_loose_run(
            output_root,
            mp3_file,
            [mp3_file, srt_file],
        )
        run_dir = output_audio
    else:
        run_dir, replaced = prepare_run_dir(output_root, base_name, [mp3_file, srt_file])
        output_audio = None
    if replaced:
        CONSOLE.print(
            f"[warn]Reemplacé la salida anterior:[/warn] {markup(display_path(run_dir))}"
        )

    tsv_path = None if loose or not create_tsv else run_dir / f"{base_name}_anki.tsv"
    zip_path = None if loose or not create_zip else run_dir / f"{base_name}_package.zip"
    tsv_rows: list[list[str]] = []
    failed = 0
    translated_count = 0
    prepared = None
    started = time.perf_counter()

    if create_tsv and engine["kind"] == "deepl":
        prepared, deepl_error = deepl_translations(
            engine,
            [job["text"] for job in jobs],
            args.source,
            args.target,
        )
        if deepl_error:
            CONSOLE.print(
                f"[warn]DeepL no tradujo este audio[/warn] [muted]{markup(deepl_error)}[/muted]"
            )

    progress = Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=24, complete_style="cyan", finished_style="green"),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=CONSOLE,
        transient=False,
    )
    task_id = progress.add_task("Preparando", total=len(jobs))

    with progress:
        cue_count = len(jobs)
        for offset, job in enumerate(jobs):
            index = job["index"]
            audio_name = cut_audio_name(base_name, index, cue_count)
            preview = short_text(job["text"], 42)
            label = f"{index:04d}  {preview}" if preview else f"{index:04d}"
            progress.update(task_id, description=markup(label))

            cut_line(
                mp3_file,
                job["start"],
                job["duration"],
                output_audio if loose else run_dir / audio_name,
                index,
            )

            text = job["text"]
            translation = ""
            if create_tsv and engine["kind"] == "google":
                translation, warning = translate_line(engine, text)
                if warning:
                    failed += 1
                    progress.console.print(
                        "[warn]Línea "
                        f"{index} sin traducción[/warn] "
                        f"[muted]{markup(warning)}[/muted]"
                    )
            elif create_tsv and engine["kind"] == "deepl":
                translation = prepared[offset] if prepared is not None else ""
                if not translation:
                    failed += 1

            if translation:
                translated_count += 1

            if create_tsv:
                tsv_rows.append([
                    text,
                    translation,
                    f"[sound:{audio_name}]",
                ])
            progress.advance(task_id)

        progress.update(task_id, description="Cortes listos")

    if tsv_path is not None:
        write_tsv(tsv_path, tsv_rows)
    if zip_path is not None:
        write_zip(zip_path, run_dir, tsv_path)

    labels = {"none": "ninguna", "google": "Google", "deepl": "DeepL"}
    stats = {
        "audios": len(jobs),
        "failed": failed,
        "translated": translated_count,
        "translator_label": labels[engine["kind"]],
        "elapsed": time.perf_counter() - started,
        "run_dir": run_dir,
        "tsv_path": tsv_path,
        "zip_path": zip_path,
    }
    show_summary(stats)
    return stats


def translate_jobs(engine: dict, jobs: list[dict], source: str, target: str) -> tuple[list[list[str]], int]:
    from terminal_ui import print_warn
    from translate_text import deepl_translations, translate_line

    prepared = None
    failed = 0
    if engine["kind"] == "deepl":
        prepared, deepl_error = deepl_translations(
            engine,
            [job["text"] for job in jobs],
            source,
            target,
        )
        if deepl_error:
            print_warn(f"DeepL no tradujo este audio: {deepl_error}")

    rows = []
    for offset, job in enumerate(jobs):
        text = job["text"]
        translation = ""
        if engine["kind"] == "google":
            translation, warning = translate_line(engine, text)
            if warning:
                failed += 1
                print_warn(f"Línea {job['index']} sin traducción: {warning}")
        elif engine["kind"] == "deepl":
            translation = prepared[offset] if prepared is not None else ""
            if text and not translation:
                failed += 1
        rows.append([text, translation, f"[sound:{job['audio_name']}]"])
    return rows, failed


def choose_work_srt(mp3_path: Path) -> Path:
    from make_srt import generated_srt_path, leftover_generated_srt_path, make_work_srt
    from terminal_ui import (
        ask_which_srt,
        generating_srt,
        print_muted,
        show_srt,
        show_srt_compare,
    )

    work_srt = mp3_path.with_suffix(".srt")
    generated = generated_srt_path(mp3_path)
    leftover = leftover_generated_srt_path(mp3_path)
    if generated.exists():
        generated.unlink()
    if leftover.exists():
        leftover.unlink()

    with generating_srt():
        make_work_srt(mp3_path, generated)

    if work_srt.is_file():
        print_muted("Ya había un SRT. Compara el anterior con el nuevo y elige cuál usar.")
        show_srt_compare(work_srt, generated)
        choice = ask_which_srt()
        if choice.endswith("nuevo"):
            generated.replace(work_srt)
        else:
            generated.unlink()
        return work_srt

    generated.replace(work_srt)
    show_srt(work_srt)
    return work_srt


def resolve_guided_outputs() -> tuple[bool, str, bool]:
    from terminal_ui import ask_cut_outputs, ask_translation_engine, print_muted

    create_tsv, want_translate, create_zip = ask_cut_outputs()
    if want_translate:
        kind = ask_translation_engine()
        create_tsv = True
    else:
        kind = "none"

    if not create_tsv:
        print_muted("Sin TSV. Quedan los MP3 cortados.")
    elif kind == "none":
        print_muted("Sin traducción. La columna en español quedará vacía.")
    elif kind == "google":
        print_muted("Traducción con Google Translate, sin clave.")
    else:
        print_muted("Traducción con DeepL.")

    if create_zip and create_tsv:
        print_muted("Se creará el ZIP, con los MP3 y el TSV.")
    elif create_zip:
        print_muted("Se creará el ZIP, solo con los MP3.")
    elif create_tsv:
        print_muted("Sin ZIP. Quedan los MP3 y el TSV.")
    else:
        print_muted("Sin ZIP. Quedan los MP3 cortados.")
    return create_tsv, kind, create_zip


def build_guided_engine(args: argparse.Namespace, kind: str) -> dict:
    from terminal_ui import ask_deepl_key
    from translate_text import build_engine as make_engine
    from translate_text import scrub

    secret = ask_deepl_key() if kind == "deepl" else ""
    try:
        return make_engine(kind, args.source, args.target, secret)
    except RuntimeError as exc:
        fail(scrub(str(exc), secret))


def write_guided_outputs(
    run_dir: Path,
    mp3_path: Path,
    jobs: list[dict],
    engine: dict,
    args: argparse.Namespace,
    create_tsv: bool,
    create_zip: bool,
) -> tuple[Path | None, Path | None]:
    from anki_export import write_tsv, write_zip

    tsv_path = None
    if create_tsv:
        rows, _failed = translate_jobs(engine, jobs, args.source, args.target)
        tsv_path = run_dir / f"{mp3_path.stem}_anki.tsv"
        write_tsv(tsv_path, rows)
    zip_path = run_dir / f"{mp3_path.stem}_package.zip" if create_zip else None
    if zip_path is not None:
        write_zip(zip_path, run_dir, tsv_path)
    return tsv_path, zip_path


def cut_mp3s_from_run(run_dir: Path) -> list[Path]:
    if run_dir.is_file() and run_dir.suffix.lower() == ".mp3":
        return [run_dir]
    if not run_dir.is_dir():
        return []
    return list_media(run_dir, ".mp3")


def wait_until_anki_closed() -> None:
    from anki_media import anki_process_running
    from terminal_ui import pause_anki_closed

    while anki_process_running():
        pause_anki_closed()


def choose_copy_profile(profile: str | None) -> str:
    from anki_media import list_profiles
    from terminal_ui import ask_select

    if profile:
        return profile
    profiles = list_profiles()
    if not profiles:
        raise RuntimeError("No encontré perfiles de Anki con collection.media.")
    return ask_select("Elige el perfil de Anki:", profiles)


def copy_one_cut(profile: str, mp3_path: Path) -> tuple[str, Path | None, Path | None]:
    """Copy one cut. Returns status, Anki path, and backup path."""
    from anki_media import ExistingOldBackup, copy_cut_to_anki
    from terminal_ui import ask_replace_old_backup, print_warn

    try:
        destination, backup = copy_cut_to_anki(profile, mp3_path.name, mp3_path)
        return "copied", destination, backup
    except ExistingOldBackup as exc:
        print_warn(str(exc))
        if not ask_replace_old_backup(exc.backup.name):
            return "kept", None, None
        destination, backup = copy_cut_to_anki(
            profile,
            mp3_path.name,
            mp3_path,
            replace_old=True,
        )
        return "copied", destination, backup
    except RuntimeError as exc:
        print_warn(str(exc))
        return "kept", None, None


def offer_copy_cuts(
    mp3_paths: list[Path],
    profile: str | None,
    kept_path: Path,
    batch: bool = False,
) -> None:
    from terminal_ui import (
        ask_return_batch_to_anki,
        ask_return_to_anki,
        print_muted,
        show_anki_replaced,
        show_cuts_copied,
        show_kept_in_output,
        show_long_ready,
    )

    if not mp3_paths:
        show_long_ready(kept_path)
        return

    if not sys.stdin.isatty():
        print_muted(
            "No pregunté si copiar a Anki. "
            "Los cortes se quedan en la carpeta de trabajo."
        )
        if len(mp3_paths) == 1:
            show_kept_in_output(mp3_paths[0])
        else:
            show_long_ready(kept_path)
        return

    wants_copy = (
        ask_return_batch_to_anki()
        if batch or len(mp3_paths) != 1
        else ask_return_to_anki()
    )
    if not wants_copy:
        if len(mp3_paths) == 1:
            show_kept_in_output(mp3_paths[0])
        else:
            show_long_ready(kept_path)
        return

    chosen = choose_copy_profile(profile)
    wait_until_anki_closed()

    copied = 0
    kept = 0
    last_destination = None
    last_backup = None
    for mp3_path in mp3_paths:
        status, destination, backup = copy_one_cut(chosen, mp3_path)
        if status == "copied":
            copied += 1
            last_destination = destination
            last_backup = backup
        else:
            kept += 1

    if len(mp3_paths) == 1 and copied == 1 and last_destination is not None:
        show_anki_replaced(last_destination, last_backup, mp3_paths[0])
        return
    if len(mp3_paths) == 1:
        show_kept_in_output(mp3_paths[0])
        return
    show_cuts_copied(kept_path, copied, kept)


def run_guided_cut(
    args: argparse.Namespace,
    mp3_path: Path,
    srt_path: Path,
    output_root: Path,
    profile: str | None,
) -> None:
    from cut_audio import cut_long_audio, cut_short_audio, read_srt_cues
    from terminal_ui import (
        ask_cut_ok,
        cutting_audio,
        pause_to_fix_srt,
        print_warn,
        show_cut_result,
        show_long_cut_result,
    )

    create_tsv, kind, create_zip = resolve_guided_outputs()
    engine = build_guided_engine(args, kind)

    while True:
        try:
            cues = read_srt_cues(srt_path)
            with cutting_audio():
                if len(cues) == 1:
                    output_audio = cut_short_audio(
                        mp3_path,
                        srt_path,
                        output_root,
                        args.start_padding,
                        args.end_padding,
                        loose=not uses_parent_folder(1, create_tsv, create_zip),
                    )
                    run_dir = output_audio if not create_tsv and not create_zip else output_audio.parent
                    jobs = [{
                        "index": 1,
                        "text": cues[0]["text"],
                        "audio_name": output_audio.name,
                        "audio_path": output_audio,
                    }]
                else:
                    run_dir, jobs = cut_long_audio(
                        mp3_path,
                        srt_path,
                        output_root,
                        args.start_padding,
                        args.end_padding,
                    )
                    output_audio = jobs[0]["audio_path"]
                tsv_path, zip_path = write_guided_outputs(
                    run_dir,
                    mp3_path,
                    jobs,
                    engine,
                    args,
                    create_tsv,
                    create_zip,
                )
        except RuntimeError as exc:
            print_warn(str(exc))
            pause_to_fix_srt(srt_path)
            continue

        if len(jobs) == 1 and not create_tsv and not create_zip:
            show_cut_result(output_audio)
        else:
            show_long_cut_result(run_dir, len(jobs), tsv_path, zip_path)

        if ask_cut_ok():
            kept_path = output_audio if len(jobs) == 1 else run_dir
            offer_copy_cuts(
                [job["audio_path"] for job in jobs],
                profile,
                kept_path,
            )
            return
        pause_to_fix_srt(srt_path)


def list_batch_folders(batch_dir: Path) -> list[Path]:
    folders = []
    for path in sorted(batch_dir.iterdir(), key=lambda item: item.name.casefold()):
        if not path.is_dir() or path.name.startswith("."):
            continue
        if list_media(path, ".mp3"):
            folders.append(path)
    return folders


def choose_batch_source(batch_dir: Path) -> tuple[Path, str]:
    from terminal_ui import ask_select, pause_clean_batches, print_muted, print_warn

    batch_dir.mkdir(parents=True, exist_ok=True)
    while True:
        folders = list_batch_folders(batch_dir)
        loose = list_media(batch_dir, ".mp3")
        if folders and loose:
            pause_clean_batches(batch_dir)
            continue
        if folders:
            labels = [folder.name for folder in folders]
            choice = ask_select("Elige la carpeta del lote:", labels)
            return batch_dir / choice, choice
        if loose:
            print_warn("No hay carpetas en data/batches/. Trabajo con los MP3 sueltos.")
            return batch_dir, "batches"
        print_muted("No hay MP3 en data/batches/.")
        fail(
            "Copia los MP3 a data/batches/ o a una carpeta dentro de data/batches/, "
            "y vuelve a ejecutar."
        )


def batch_tsv_path(output_dir: Path, batch_name: str) -> Path:
    return output_dir / f"{batch_name}_anki.tsv"


def batch_zip_path(output_dir: Path, batch_name: str) -> Path:
    return output_dir / f"{batch_name}_package.zip"


def prepare_batch_output(output_dir: Path, inputs: list[Path]) -> bool:
    """Replace the batch result folder. Inputs must stay outside it."""
    resolved = output_dir.expanduser().resolve()
    for src in inputs:
        source = src.resolve()
        if source == resolved or resolved in source.parents:
            fail(
                "El archivo de entrada está dentro de la carpeta de salida.\n"
                f"    {source}\n"
                "Muévelo fuera de la carpeta del lote y vuelve a ejecutar."
            )
    replaced = resolved.exists()
    if resolved.is_dir():
        shutil.rmtree(resolved)
    elif resolved.exists():
        resolved.unlink()
    resolved.mkdir(parents=True)
    return replaced


def cut_batch_file(
    mp3_path: Path,
    srt_path: Path,
    output_dir: Path,
    args: argparse.Namespace,
    engine: dict,
    create_tsv: bool,
) -> tuple[list[Path], list[list[str]], int]:
    """Cut one batch MP3 into the shared result folder and return its TSV rows."""
    from anki_export import cut_audio_name
    from cut_audio import cut_clip, padded_bounds, read_srt_cues
    from make_srt import audio_duration

    cues = read_srt_cues(srt_path)
    duration = audio_duration(mp3_path)
    jobs = []
    cue_count = len(cues)
    for cue in cues:
        start, end = padded_bounds(
            cue["start"],
            cue["end"],
            duration,
            args.start_padding,
            args.end_padding,
        )
        audio_name = cut_audio_name(mp3_path.stem, cue["index"], cue_count)
        output_audio = output_dir / audio_name
        if output_audio.exists():
            fail(
                f"El lote ya tiene {audio_name}. "
                "Dos audios no pueden dejar el mismo nombre de corte."
            )
        cut_clip(mp3_path, start, end - start, output_audio)
        jobs.append({
            "index": cue["index"],
            "text": cue["text"],
            "audio_name": audio_name,
            "audio_path": output_audio,
        })

    rows: list[list[str]] = []
    failed = 0
    if create_tsv:
        rows, failed = translate_jobs(engine, jobs, args.source, args.target)
    return [job["audio_path"] for job in jobs], rows, failed


def run_batch_flow(args: argparse.Namespace) -> None:
    from anki_export import write_tsv, write_zip
    from terminal_ui import pause_for_batch_review, print_ok

    source_dir, batch_name = choose_batch_source(DEFAULT_BATCH_DIR)
    mp3s = list_media(source_dir, ".mp3")
    if not mp3s:
        fail(f"No hay MP3 en {display_path(source_dir)}.")

    prepared = []
    for mp3_path in mp3s:
        srt_path = choose_work_srt(mp3_path)
        prepared.append((mp3_path, srt_path))

    pause_for_batch_review(source_dir, [mp3_path.name for mp3_path, _srt in prepared])

    output_root = (
        args.output if args.output is not None else DEFAULT_OUTPUT_ROOT
    ).expanduser().resolve() / batch_name
    create_tsv, kind, create_zip = resolve_guided_outputs()
    engine = build_guided_engine(args, kind)

    inputs = [path for pair in prepared for path in pair]
    if prepare_batch_output(output_root, inputs):
        print_ok(
            f"[warn]Reemplacé la salida anterior del lote:[/warn] "
            f"{markup(display_path(output_root))}"
        )

    cut_mp3s = []
    tsv_rows: list[list[str]] = []
    failed = 0
    for mp3_path, srt_path in prepared:
        if not mp3_path.is_file() or not srt_path.is_file():
            fail(f"Después de la pausa faltan el MP3 o el SRT de {mp3_path.name}.")
        file_mp3s, rows, file_failed = cut_batch_file(
            mp3_path,
            srt_path,
            output_root,
            args,
            engine,
            create_tsv,
        )
        cut_mp3s.extend(file_mp3s)
        tsv_rows.extend(rows)
        failed += file_failed

    tsv_path = None
    if create_tsv:
        tsv_path = batch_tsv_path(output_root, batch_name)
        write_tsv(tsv_path, tsv_rows)
        print_ok(f"[ok]TSV del lote[/ok] {markup(display_path(tsv_path))}")
    zip_path = None
    if create_zip:
        zip_path = batch_zip_path(output_root, batch_name)
        write_zip(zip_path, output_root, tsv_path)
        print_ok(f"[ok]ZIP del lote[/ok] {markup(display_path(zip_path))}")
    if failed:
        print_ok(f"[warn]Líneas sin traducción:[/warn] {failed}")

    print_ok(f"[ok]El lote quedó en[/ok] {markup(display_path(output_root))}")
    offer_copy_cuts(cut_mp3s, None, output_root, batch=True)


def run_prepare_flow(args: argparse.Namespace) -> None:
    from anki_media import (
        copy_mp3_to_raw,
        list_profiles,
        search_anki_mp3s,
        search_raw_mp3s,
    )
    from terminal_ui import (
        ask_mp3_name,
        ask_select,
        pause_for_review,
        print_ok,
        show_prepare_banner,
    )

    raw_dir = (args.raw if args.raw is not None else DEFAULT_RAW_DIR).expanduser().resolve()
    raw_dir.mkdir(parents=True, exist_ok=True)
    show_prepare_banner()

    try:
        mode = ask_select(
            "¿Qué quieres procesar?",
            ["Un solo archivo", "Varios archivos"],
        )
        if mode == "Varios archivos":
            run_batch_flow(args)
            return

        source = ask_select(
            "¿De dónde viene el audio?",
            ["Anki", "Ya está en data"],
        )
        profile = None
        source_mp3 = None
        if source == "Anki":
            profiles = list_profiles()
            if not profiles:
                fail("No encontré perfiles de Anki con collection.media.")
            profile = ask_select("Elige el perfil de Anki:", profiles)
            source_mp3 = ask_mp3_name(lambda name: search_anki_mp3s(profile, name))
            mp3_path = copy_mp3_to_raw(source_mp3, raw_dir)
            print_ok(f"[ok]Copié[/ok] {markup(mp3_path.name)} a data/")
        else:
            mp3_path = ask_mp3_name(lambda name: search_raw_mp3s(raw_dir, name))

        srt_path = choose_work_srt(mp3_path)
        pause_for_review(mp3_path, srt_path)

        if not mp3_path.is_file() or not srt_path.is_file():
            fail("Después de la pausa faltan el MP3 o el SRT en data/.")

        output_root = (
            args.output if args.output is not None else DEFAULT_OUTPUT_ROOT
        )
        run_guided_cut(args, mp3_path, srt_path, output_root, profile)
    except RuntimeError as exc:
        fail(str(exc))


def resolve_cut_outputs(args: argparse.Namespace) -> tuple[bool, str, bool]:
    """Choose TSV, translator, and ZIP for --cut.

    Flags still skip the matching part of the question. If both
    --translator and --zip/--no-zip are set, the output menu is skipped
    and the TSV is written, matching the previous --cut default.
    """
    from terminal_ui import ask_cut_outputs, ask_translation_engine

    if args.translator is not None and args.create_zip is not None:
        return True, args.translator, args.create_zip

    if not sys.stdin.isatty():
        fail(
            "No puedo preguntar qué crear.\n"
            "Indícalo al ejecutar:\n"
            "    python3 edit_audio_anki.py --cut --translator none --no-zip\n"
            "    python3 edit_audio_anki.py --cut --translator google --zip"
        )

    create_tsv, want_translate, create_zip = ask_cut_outputs()
    if args.translator is not None:
        kind = args.translator
        create_tsv = True
    elif want_translate:
        kind = ask_translation_engine()
        create_tsv = True
    else:
        kind = "none"

    if args.create_zip is not None:
        create_zip = args.create_zip
    return create_tsv, kind, create_zip


def run_cut_flow(args: argparse.Namespace) -> None:
    if args.start_padding < 0 or args.end_padding < 0:
        fail("Los márgenes tienen que ser 0 o mayores.")

    pysrt = ensure_python_packages()
    show_banner(args.source, args.target)
    pending = resolve_cut_inputs(args)
    pairs = [(mp3_file, ensure_cut_srt(mp3_file, srt_file)) for mp3_file, srt_file in pending]
    output_root = args.output if args.output is not None else DEFAULT_OUTPUT_ROOT

    raw_dir = (args.raw if args.raw is not None else DEFAULT_RAW_DIR).expanduser().resolve()
    if output_root.expanduser().resolve() == raw_dir and args.mp3 is None:
        fail("La carpeta de salida y data tienen que ser distintas.")

    create_tsv, kind, create_zip = resolve_cut_outputs(args)
    engine = build_engine(kind, args.source, args.target)
    if not create_tsv:
        CONSOLE.print("[muted]Sin TSV. Quedan los MP3 cortados.[/muted]")
    elif kind == "none":
        CONSOLE.print("[muted]Sin traducción. La columna en español quedará vacía.[/muted]")
    elif kind == "google":
        CONSOLE.print("[muted]Traducción con Google Translate, sin clave.[/muted]")
    else:
        CONSOLE.print("[muted]Traducción con DeepL.[/muted]")

    if len(pairs) > 1:
        CONSOLE.print(f"[muted]{len(pairs)} audios en la entrada[/muted]")

    if create_zip and create_tsv:
        CONSOLE.print("[muted]Se creará el ZIP de cada audio, con los MP3 y el TSV.[/muted]")
    elif create_zip:
        CONSOLE.print("[muted]Se creará el ZIP de cada audio, solo con los MP3.[/muted]")
    elif create_tsv:
        CONSOLE.print("[muted]Sin ZIP. Quedan los MP3 y el TSV.[/muted]")
    else:
        CONSOLE.print("[muted]Sin ZIP. Quedan los MP3 cortados.[/muted]")

    started = time.perf_counter()
    total_audios = 0
    total_failed = 0
    cut_mp3s = []
    for pair in pairs:
        stats = process_pair(
            pair,
            args,
            pysrt,
            engine,
            output_root,
            create_zip,
            create_tsv,
        )
        total_audios += stats["audios"]
        total_failed += stats["failed"]
        cut_mp3s.extend(cut_mp3s_from_run(Path(stats["run_dir"])))

    if len(pairs) > 1:
        show_total(len(pairs), total_audios, total_failed, time.perf_counter() - started)
    else:
        CONSOLE.print()

    offer_copy_cuts(
        cut_mp3s,
        None,
        output_root.expanduser().resolve(),
        batch=len(pairs) > 1,
    )


def main() -> None:
    args = parse_args()
    ensure_ffmpeg()
    ensure_python_packages()
    setup_terminal()
    if args.start_padding < 0 or args.end_padding < 0:
        fail("Los márgenes tienen que ser 0 o mayores.")

    if args.from_scan is not None:
        if args.cut or args.mp3 is not None or args.srt is not None:
            fail("Usa --from-scan solo, sin --cut ni archivos sueltos.")
        from scan_batch import run_scan_batch_flow

        try:
            run_scan_batch_flow(args)
        except RuntimeError as exc:
            fail(str(exc))
        return

    if args.srt is not None and args.mp3 is None:
        fail("Pasa también el MP3. El SRT solo no basta.")
    wants_cut = args.cut or (args.mp3 is not None and args.srt is not None)
    if wants_cut:
        run_cut_flow(args)
        return
    run_prepare_flow(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelado.", file=sys.stderr)
        raise SystemExit(130)
