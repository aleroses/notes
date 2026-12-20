"""Modern terminal presentation for the deck silence scanner."""

from __future__ import annotations

import sys

import questionary
from questionary import Style
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.theme import Theme
from rich.text import Text

from anki_collection import DeckInfo, Mp3Ref

THEME = Theme(
    {
        "info": "cyan",
        "ok": "green",
        "warn": "yellow",
        "muted": "dim",
        "title": "bold cyan",
    }
)
MENU_STYLE = Style(
    [
        ("qmark", "fg:#00bcd4 bold"),
        ("question", "bold"),
        ("answer", "fg:#00bcd4 bold"),
        ("pointer", "fg:#00bcd4 bold"),
        ("highlighted", "fg:#00bcd4 bold"),
        ("selected", "fg:#00bcd4"),
    ]
)

console = Console(theme=THEME)


def require_tty() -> None:
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        console.print(
            "[warn]Esta herramienta necesita una terminal interactiva "
            "para los menús de flechas.[/warn]"
        )
        raise SystemExit(1)


def show_banner() -> None:
    body = Text.assemble(
        ("Lista los MP3 de un deck.\n", "info"),
        ("Todavía no mide silencios ni copia archivos.", "muted"),
    )
    console.print(
        Panel(
            body,
            title="[title]scan-deck-silence[/title]",
            subtitle="etapa 1",
            border_style="cyan",
        )
    )


def print_ok(message: str) -> None:
    console.print(f"[ok]{message}[/ok]")


def print_warn(message: str) -> None:
    console.print(f"[warn]{message}[/warn]")


def print_muted(message: str) -> None:
    console.print(f"[muted]{message}[/muted]")


def print_error(message: str) -> None:
    console.print(f"[red]{message}[/red]")


def choose_profile(profiles: list[str]) -> str:
    selected = questionary.select(
        "Elige el perfil de Anki",
        choices=profiles,
        style=MENU_STYLE,
    ).ask()
    if not selected:
        raise SystemExit(1)
    return selected


def ask_deck_fragment() -> str:
    fragment = questionary.text(
        "Escribe el nombre del deck o un fragmento",
        style=MENU_STYLE,
    ).ask()
    if fragment is None:
        raise SystemExit(1)
    return fragment.strip()


def choose_deck(decks: list[DeckInfo]) -> DeckInfo:
    labels = [deck.human_name for deck in decks]
    selected = questionary.select(
        "Hay varias coincidencias. Elige el deck",
        choices=labels,
        style=MENU_STYLE,
    ).ask()
    if not selected:
        raise SystemExit(1)
    for deck in decks:
        if deck.human_name == selected:
            return deck
    raise SystemExit(1)


def confirm_anki_closed() -> bool:
    answer = questionary.select(
        "Anki parece estar abierto. Ciérralo antes de continuar.",
        choices=["Ya cerré Anki", "Salir"],
        style=MENU_STYLE,
    ).ask()
    return answer == "Ya cerré Anki"


def show_profile(profile: str, automatic: bool) -> None:
    detail = "único perfil encontrado" if automatic else "perfil elegido"
    console.print(
        Panel(
            f"[info]{profile}[/info]\n[muted]{detail}[/muted]",
            title="Perfil",
            border_style="cyan",
        )
    )


def show_deck(deck_name: str) -> None:
    console.print(
        Panel(
            f"[info]{deck_name}[/info]\n[muted]incluye subdecks[/muted]",
            title="Deck",
            border_style="cyan",
        )
    )


def show_mp3_table(mp3s: list[Mp3Ref]) -> None:
    table = Table(title="MP3 del deck", border_style="cyan", show_lines=False)
    table.add_column("#", style="muted", justify="right")
    table.add_column("Archivo")
    table.add_column("En collection.media")
    for index, item in enumerate(mp3s, start=1):
        status = "[ok]sí[/ok]" if item.exists else "[warn]faltante[/warn]"
        table.add_row(str(index), item.filename, status)
    if mp3s:
        console.print(table)
    else:
        print_warn("Este deck no tiene MP3 en sus notas.")


def show_summary(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    json_path: str,
    md_path: str,
) -> None:
    missing = sum(1 for item in mp3s if not item.exists)
    body = (
        f"Perfil: [info]{profile}[/info]\n"
        f"Deck: [info]{deck_name}[/info]\n"
        f"MP3: [ok]{len(mp3s)}[/ok]\n"
        f"Faltantes: [warn]{missing}[/warn]\n"
        f"JSON: [muted]{json_path}[/muted]\n"
        f"Markdown: [muted]{md_path}[/muted]\n"
        "[muted]Esta etapa todavía no revisa silencios ni copia archivos.[/muted]"
    )
    console.print(Panel(body, title="Resumen", border_style="green"))
