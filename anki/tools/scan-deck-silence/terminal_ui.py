"""Modern terminal presentation for the deck silence scanner."""

from __future__ import annotations

import sys

import questionary
from questionary import Style
from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn
from rich.table import Table
from rich.theme import Theme
from rich.text import Text

from anki_collection import DeckInfo, Mp3Ref
from report_writer import DEFAULT_BATCH_SIZE
from silence_detect import (
    DEFAULT_MIN_SILENCE_SECONDS,
    MAX_MIN_SILENCE_SECONDS,
    SilenceMeasure,
    current_min_silence_seconds,
)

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
        (
            (
                "Busca MP3 con silencio al inicio o al final. "
                f"Por defecto, {DEFAULT_MIN_SILENCE_SECONDS} segundos o más.\n"
            ),
            "info",
        ),
        ("Puedes medir de 10 en 10, por otra cantidad o todo de una vez.\n", "info"),
        ("Si la revisión está completa, puedes copiar los MP3 marcados.\n", "info"),
        ("Los originales se quedan en Anki. No recorta archivos.", "muted"),
    )
    console.print(
        Panel(
            body,
            title="[title]scan-deck-silence[/title]",
            subtitle="etapa 3",
            border_style="cyan",
        )
    )


def measure_progress() -> Progress:
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    )


def print_ok(message: str) -> None:
    console.print(f"[ok]{message}[/ok]")


def print_warn(message: str) -> None:
    console.print(f"[warn]{message}[/warn]")


def print_muted(message: str) -> None:
    console.print(f"[muted]{message}[/muted]")


def print_error(message: str) -> None:
    console.print(f"[red]{message}[/red]")


def choose_source() -> str:
    selected = questionary.select(
        "¿De dónde salen los MP3?",
        choices=["Anki", "Carpeta input"],
        style=MENU_STYLE,
    ).ask()
    if selected == "Anki":
        return "anki"
    if selected == "Carpeta input":
        return "input"
    raise SystemExit(1)


def show_input_folder(folder: str) -> None:
    console.print(
        Panel(
            (
                f"[info]{folder}[/info]\n"
                "[muted]Solo se leen los MP3 sueltos de esta carpeta.[/muted]"
            ),
            title="Carpeta input",
            border_style="cyan",
        )
    )


def show_input_mp3s(mp3s: list[Mp3Ref]) -> None:
    table = Table(title="MP3 de input", border_style="cyan", show_lines=False)
    table.add_column("#", style="muted", justify="right")
    table.add_column("Archivo")
    for index, item in enumerate(mp3s, start=1):
        table.add_row(str(index), item.filename)
    console.print(table)
    print_ok(f"Encontré {len(mp3s)} MP3 en input/.")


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


def choose_resume_mode(
    reviewed_count: int,
    pending_count: int,
    flagged_count: int = 0,
    from_input: bool = False,
) -> str:
    complete = pending_count == 0
    subject = "input/" if from_input else "Este deck"
    if complete:
        body = (
            f"{subject} ya se revisó por completo.\n"
            f"Revisados: [info]{reviewed_count}[/info]\n"
            f"Pendientes: [info]{pending_count}[/info]\n"
            f"Marcados: [warn]{flagged_count}[/warn]\n"
            "[muted]Retomar muestra el informe anterior, sin volver a medir.[/muted]\n"
            f"[muted]Empezar de nuevo mide otra vez todos los MP3 de {subject}.[/muted]"
        )
        title = "Revisión completa"
        question = f"{subject} ya estaba revisado. Qué quieres hacer"
        choices = ["Retomar donde se dejó", "Empezar de nuevo", "Salir"]
    else:
        body = (
            f"Revisados: [info]{reviewed_count}[/info]\n"
            f"Pendientes: [info]{pending_count}[/info]\n"
            "[muted]Los ya revisados no se vuelven a medir si retomas.[/muted]"
        )
        title = "Avance guardado"
        question = f"{subject} ya tiene una revisión empezada"
        choices = ["Retomar donde se dejó", "Empezar de nuevo"]

    console.print(Panel(body, title=title, border_style="cyan"))
    selected = questionary.select(
        question,
        choices=choices,
        style=MENU_STYLE,
    ).ask()
    if selected == "Retomar donde se dejó":
        return "resume"
    if selected == "Empezar de nuevo":
        return "restart"
    if selected == "Salir":
        return "exit"
    raise SystemExit(1)


def choose_min_silence() -> float:
    default_label = f"Usar {DEFAULT_MIN_SILENCE_SECONDS} segundos (por defecto)"
    selected = questionary.select(
        "Qué tiempo mínimo de silencio quieres detectar",
        choices=[default_label, "Elegir otro tiempo"],
        style=MENU_STYLE,
    ).ask()
    if selected == default_label:
        return DEFAULT_MIN_SILENCE_SECONDS
    if selected == "Elegir otro tiempo":
        return ask_custom_min_silence()
    raise SystemExit(1)


def ask_custom_min_silence() -> float:
    while True:
        raw = questionary.text(
            "Escribe el tiempo en segundos, por ejemplo 0.5 o 1",
            style=MENU_STYLE,
        ).ask()
        if raw is None:
            raise SystemExit(1)
        text = raw.strip().replace(",", ".")
        try:
            value = float(text)
        except ValueError:
            print_warn("Escribe un número en segundos, por ejemplo 0.5 o 1.")
            continue
        if value <= 0:
            print_warn("El tiempo tiene que ser mayor que 0.")
            continue
        if value > MAX_MIN_SILENCE_SECONDS:
            print_warn(
                f"El máximo es {MAX_MIN_SILENCE_SECONDS:.0f} segundos. "
                "Si pensabas en milisegundos, escribe segundos: 300 ms son 0.3."
            )
            continue
        return round(value, 3)


def show_min_silence(seconds: float) -> None:
    console.print(
        Panel(
            (
                f"[info]{seconds}[/info] segundos o más\n"
                "[muted]Se marca el MP3 si ese silencio está al inicio o al final.[/muted]"
            ),
            title="Silencio mínimo",
            border_style="cyan",
        )
    )


def choose_review_mode(pending_count: int) -> tuple[str, int]:
    selected = questionary.select(
        "Cómo quieres revisar los MP3 pendientes",
        choices=[
            f"Revisar de {DEFAULT_BATCH_SIZE} en {DEFAULT_BATCH_SIZE}",
            "Revisar todo de una vez",
            "Elegir otra cantidad",
        ],
        style=MENU_STYLE,
    ).ask()
    if selected == f"Revisar de {DEFAULT_BATCH_SIZE} en {DEFAULT_BATCH_SIZE}":
        return "fixed", DEFAULT_BATCH_SIZE
    if selected == "Revisar todo de una vez":
        return "all", pending_count
    if selected == "Elegir otra cantidad":
        return "fixed", ask_custom_batch_size()
    raise SystemExit(1)


def ask_custom_batch_size() -> int:
    while True:
        raw = questionary.text(
            "Cuántos MP3 quieres revisar en cada tanda",
            style=MENU_STYLE,
        ).ask()
        if raw is None:
            raise SystemExit(1)
        text = raw.strip()
        if not text.isdigit() or int(text) < 1:
            print_warn("Escribe un número entero mayor que 0.")
            continue
        return int(text)


def choose_copy_flagged(flagged_count: int) -> str:
    selected = questionary.select(
        f"Hay {flagged_count} MP3 marcados. Qué quieres hacer",
        choices=["Copiar los MP3 marcados", "No copiar ahora"],
        style=MENU_STYLE,
    ).ask()
    if selected == "Copiar los MP3 marcados":
        return "copy"
    if selected == "No copiar ahora":
        return "skip"
    raise SystemExit(1)


def choose_existing_copy_action(existing_count: int, from_input: bool = False) -> str:
    original_note = (
        "El original de input/ no cambia."
        if from_input
        else "El original de Anki no cambia."
    )
    console.print(
        Panel(
            (
                f"Ya hay [warn]{existing_count}[/warn] de esos MP3 en la carpeta de trabajo.\n"
                "[muted]Omitir deja esas copias como están.[/muted]\n"
                f"[muted]Reemplazar pisa solo la copia de trabajo. {original_note}[/muted]"
            ),
            title="Archivos ya copiados",
            border_style="yellow",
        )
    )
    selected = questionary.select(
        "Qué hacer con los que ya están",
        choices=[
            "Omitir los que ya están",
            "Reemplazar los que ya están",
            "Cancelar la copia",
        ],
        style=MENU_STYLE,
    ).ask()
    if selected == "Omitir los que ya están":
        return "skip"
    if selected == "Reemplazar los que ya están":
        return "replace"
    if selected == "Cancelar la copia":
        return "cancel"
    raise SystemExit(1)


def show_copy_summary(
    *,
    copied_count: int,
    skipped_count: int,
    error_count: int,
    destination: str,
    from_input: bool = False,
) -> None:
    originals = "input/" if from_input else "collection.media"
    console.print(
        Panel(
            (
                f"Copiados: [ok]{copied_count}[/ok]\n"
                f"Omitidos: [info]{skipped_count}[/info]\n"
                f"Errores: [warn]{error_count}[/warn]\n"
                f"Carpeta: [muted]{destination}[/muted]\n"
                f"[muted]Los originales siguen en {originals}.[/muted]"
            ),
            title="Copia",
            border_style="green",
        )
    )


def choose_continue_or_stop(remaining: int, batch_size: int) -> str:
    next_label = f"Continuar con los siguientes {batch_size}"
    selected = questionary.select(
        f"Quedan {remaining} MP3 pendientes",
        choices=[next_label, "Parar y guardar"],
        style=MENU_STYLE,
    ).ask()
    if selected == next_label:
        return "continue"
    if selected == "Parar y guardar":
        return "stop"
    raise SystemExit(1)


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


def show_batch_header(
    *,
    batch_number: int,
    batch_count: int,
    reviewed_count: int,
    pending_count: int,
) -> None:
    console.print(
        Panel(
            (
                f"Tanda [info]{batch_number}[/info]: [info]{batch_count}[/info] MP3\n"
                f"Ya revisados: [info]{reviewed_count}[/info]\n"
                f"Pendientes al empezar: [info]{pending_count}[/info]"
            ),
            title="Tanda actual",
            border_style="cyan",
        )
    )


def show_flagged_table(
    measures: list[SilenceMeasure],
    *,
    title: str = "MP3 marcados",
    empty_message: str = (
        f"Ningún MP3 tiene {current_min_silence_seconds()} segundos o más de silencio al inicio o al final."
    ),
) -> None:
    flagged = [item for item in measures if item.flagged]
    if not flagged:
        print_ok(empty_message)
        return

    table = Table(title=title, border_style="cyan", show_lines=False)
    table.add_column("#", style="muted", justify="right")
    table.add_column("Archivo")
    table.add_column("Duración", justify="right")
    table.add_column("Inicio", justify="right")
    table.add_column("Final", justify="right")
    for index, item in enumerate(flagged, start=1):
        table.add_row(
            str(index),
            item.filename,
            _seconds(item.duration),
            _seconds(item.leading_silence),
            _seconds(item.trailing_silence),
        )
    console.print(table)


def show_batch_totals(
    *,
    reviewed_count: int,
    pending_count: int,
    flagged_count: int,
    error_count: int,
) -> None:
    console.print(
        Panel(
            (
                f"Revisados: [info]{reviewed_count}[/info]\n"
                f"Pendientes: [info]{pending_count}[/info]\n"
                f"Marcados: [warn]{flagged_count}[/warn]\n"
                f"Errores: [warn]{error_count}[/warn]\n"
                "[muted]Esta tanda ya quedó guardada.[/muted]"
            ),
            title="Acumulado",
            border_style="cyan",
        )
    )


def show_summary(
    *,
    profile: str,
    deck_name: str,
    mp3s: list[Mp3Ref],
    reviewed_count: int,
    pending_count: int,
    flagged_count: int,
    error_count: int,
    json_path: str,
    md_path: str,
    progress_path: str,
    stopped: bool,
    copy_note: str,
) -> None:
    missing = sum(1 for item in mp3s if not item.exists)
    complete = "sí" if pending_count == 0 else "no"
    status = "Pausa guardada" if stopped else "Resumen"
    body = (
        f"Perfil: [info]{profile}[/info]\n"
        f"Deck: [info]{deck_name}[/info]\n"
        f"MP3: [info]{len(mp3s)}[/info]\n"
        f"Revisados: [info]{reviewed_count}[/info]\n"
        f"Pendientes: [info]{pending_count}[/info]\n"
        f"Revisión completa: [info]{complete}[/info]\n"
        f"Marcados: [warn]{flagged_count}[/warn]\n"
        f"Faltantes: [warn]{missing}[/warn]\n"
        f"Errores: [warn]{error_count}[/warn]\n"
        f"JSON: [muted]{json_path}[/muted]\n"
        f"Markdown: [muted]{md_path}[/muted]\n"
        f"Progreso: [muted]{progress_path}[/muted]\n"
        f"[muted]{copy_note}[/muted]"
    )
    console.print(Panel(body, title=status, border_style="green"))


def _seconds(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.2f} s"
