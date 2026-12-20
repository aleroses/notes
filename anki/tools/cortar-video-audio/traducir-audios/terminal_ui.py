"""Arrow-key menus and the review pause."""

from __future__ import annotations

import sys
from pathlib import Path

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.theme import Theme

SCRIPT_DIR = Path(__file__).resolve().parent
THEME = Theme({
    "info": "cyan",
    "ok": "green",
    "warn": "yellow",
    "muted": "dim",
})
CONSOLE = Console(theme=THEME)


def markup(text: str) -> str:
    """Escape user text so rich does not treat it as style markup."""
    return escape(text).replace("{", "(").replace("}", ")")


def display_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(SCRIPT_DIR))
    except ValueError:
        return str(resolved)


def ensure_questionary():
    try:
        import questionary
    except ImportError as exc:
        raise RuntimeError(
            "Falta questionary.\n"
            "Instálalo con:\n"
            "    python3 -m pip install questionary"
        ) from exc
    return questionary


def menu_style():
    questionary = ensure_questionary()
    return questionary.Style([
        ("qmark", "fg:#00bcd4 bold"),
        ("question", "bold"),
        ("answer", "fg:#00bcd4 bold"),
        ("pointer", "fg:#00bcd4 bold"),
        ("highlighted", "fg:#00bcd4 bold"),
        ("instruction", "fg:#888888"),
    ])


def require_tty() -> None:
    if not sys.stdin.isatty():
        raise RuntimeError("Este paso necesita una terminal interactiva.")


def print_ok(message: str) -> None:
    CONSOLE.print(message)


def print_warn(message: str) -> None:
    CONSOLE.print(f"[warn]{markup(message)}[/warn]")


def print_muted(message: str) -> None:
    CONSOLE.print(f"[muted]{markup(message)}[/muted]")


def show_prepare_banner() -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        "[bold]Copia el audio, crea el SRT y pausa para revisar[/bold]\n"
        "[muted]Todavía no corta ni devuelve nada a Anki[/muted]",
        title="traducir-audios",
        subtitle="etapa 1",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def generating_srt():
    return CONSOLE.status("[info]Generando el SRT...[/info]", spinner="dots")


def ask_select(message: str, choices: list[str]) -> str:
    require_tty()
    questionary = ensure_questionary()
    answer = questionary.select(
        message,
        choices=choices,
        style=menu_style(),
    ).ask()
    if answer is None:
        raise KeyboardInterrupt
    return answer


def ask_text(message: str) -> str:
    require_tty()
    questionary = ensure_questionary()
    answer = questionary.text(message, style=menu_style()).ask()
    if answer is None:
        raise KeyboardInterrupt
    return answer.strip()


def ask_mp3_name(search) -> Path:
    while True:
        typed = ask_text("Nombre o parte del nombre del MP3:")
        matches = search(typed)
        if not matches:
            print_warn("No encontré coincidencias. Escribe otra parte del nombre.")
            continue
        if len(matches) == 1:
            print_ok(f"[ok]Encontré:[/ok] {markup(matches[0].name)}")
            return matches[0]
        if len(matches) > 30:
            print_warn(
                f"Hay {len(matches)} coincidencias. "
                "Escribe más letras del nombre para reducir la lista."
            )
            continue
        labels = [path.name for path in matches]
        labels.append("Escribir otra búsqueda")
        choice = ask_select("Elige el archivo:", labels)
        if choice == "Escribir otra búsqueda":
            continue
        for path in matches:
            if path.name == choice:
                return path


def show_srt(srt_path: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        markup(srt_path.read_text(encoding="utf-8").rstrip()),
        title="SRT",
        subtitle=markup(display_path(srt_path)),
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def pause_for_review(mp3_path: Path, srt_path: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]MP3[/ok]  {markup(display_path(mp3_path))}\n"
        f"[ok]SRT[/ok]  {markup(display_path(srt_path))}\n"
        "[muted]Abre esos archivos, corrige el SRT si hace falta y vuelve aquí.[/muted]",
        title="Pausa para revisar",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
    while True:
        choice = ask_select(
            "Cuando termines de revisar:",
            ["Continuar", "Volver a mostrar el SRT"],
        )
        if choice == "Volver a mostrar el SRT":
            show_srt(srt_path)
            continue
        return


def show_prepare_ready(mp3_path: Path, srt_path: Path, audio_kind: str) -> None:
    kind_label = "corto" if audio_kind == "short" else "largo"
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]MP3[/ok]  {markup(display_path(mp3_path))}\n"
        f"[ok]SRT[/ok]  {markup(display_path(srt_path))}\n"
        f"[muted]Audio {kind_label}. El corte todavía no se hace en esta etapa.[/muted]",
        title="Listo para la etapa 2",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
