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
        "[bold]Copia el audio, genera el SRT con Whisper y corta una o varias líneas[/bold]\n"
        "[muted]Un archivo se elige en data/. Varios archivos salen de data/batches/.[/muted]",
        title="edit-audio-anki",
        subtitle="un audio o un lote",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def generating_srt():
    return CONSOLE.status("[info]Generando el SRT...[/info]", spinner="dots")


def cutting_audio():
    return CONSOLE.status("[info]Recortando el audio...[/info]", spinner="dots")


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


def show_srt(srt_path: Path, title: str = "SRT") -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        markup(srt_path.read_text(encoding="utf-8").rstrip()),
        title=title,
        subtitle=markup(display_path(srt_path)),
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_srt_compare(previous_path: Path, generated_path: Path) -> None:
    show_srt(previous_path, title="SRT anterior")
    show_srt(generated_path, title="SRT nuevo")


def ask_which_srt() -> str:
    return ask_select(
        "¿Qué SRT uso para el corte?",
        ["Usar el SRT anterior", "Usar el SRT nuevo"],
    )


def pause_clean_batches(batch_dir: Path) -> None:
    require_tty()
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[warn]Hay MP3 sueltos y carpetas en[/warn] {markup(display_path(batch_dir))}\n"
        "[muted]Deja cada lote en su carpeta, o quita los MP3 sueltos. Luego pulsa Enter.[/muted]",
        title="Ordena data/batches",
        border_style="yellow",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
    input("Cuando data/batches/ esté ordenada, pulsa Enter: ")


def pause_for_batch_review(folder: Path, names: list[str]) -> None:
    listed = "\n".join(f"[ok]{markup(name)}[/ok]" for name in names)
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Carpeta[/ok]  {markup(display_path(folder))}\n"
        f"{listed}\n"
        "[muted]Abre los MP3 y los SRT, corrige si hace falta y vuelve aquí.[/muted]",
        title="Pausa para revisar el lote",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
    ask_select("Cuando termines de revisar:", ["Continuar"])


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


def show_cut_result(output_audio: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]MP3[/ok]  {markup(display_path(output_audio))}\n"
        "[muted]Ábrelo y comprueba que el habla empieza enseguida.[/muted]",
        title="Audio recortado",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def ask_cut_ok() -> bool:
    choice = ask_select(
        "¿El corte quedó bien?",
        ["Sí, el corte quedó bien", "No, corregir el SRT y repetir el corte"],
    )
    return choice.startswith("Sí")


def pause_to_fix_srt(srt_path: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]SRT[/ok]  {markup(display_path(srt_path))}\n"
        "[muted]Corrige los tiempos, guarda el archivo y vuelve aquí.[/muted]",
        title="Corrige el SRT",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
    while True:
        choice = ask_select(
            "Cuando el SRT esté corregido:",
            ["Repetir solo el corte", "Volver a mostrar el SRT"],
        )
        if choice == "Volver a mostrar el SRT":
            show_srt(srt_path)
            continue
        return


def ask_translator() -> str:
    choice = ask_select(
        "¿Qué traducción quieres?",
        [
            "Ninguna",
            "Google: sin clave",
            "DeepL: con clave",
        ],
    )
    if choice.startswith("Ninguna"):
        return "none"
    if choice.startswith("Google"):
        return "google"
    return "deepl"


def ask_translation_engine() -> str:
    choice = ask_select(
        "¿Qué traducción quieres?",
        [
            "Google: sin clave",
            "DeepL: con clave",
        ],
    )
    if choice.startswith("Google"):
        return "google"
    return "deepl"


TSV_ONLY_LABEL = "TSV: oración original y [sound:archivo.mp3]"
TSV_TRANSLATE_LABEL = "TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]"
ZIP_LABEL = "ZIP: todo en un comprimido"
NONE_LABEL = "Nada: solo los MP3 cortados"


def ask_cut_outputs() -> tuple[bool, bool, bool]:
    """Return whether to write TSV, translate into the TSV, and create the ZIP.

    One arrow-key choice:
    - TSV only: TSV, no translation, no ZIP
    - TSV plus translation: TSV and translation, no ZIP
    - ZIP: TSV, translation, and ZIP
    - Nada: cut MP3s only
    """
    choice = ask_select(
        "¿Qué quieres crear?",
        [TSV_ONLY_LABEL, TSV_TRANSLATE_LABEL, ZIP_LABEL, NONE_LABEL],
    )
    if choice == NONE_LABEL:
        return False, False, False
    if choice == ZIP_LABEL:
        return True, True, True
    if choice == TSV_TRANSLATE_LABEL:
        return True, True, False
    if choice == TSV_ONLY_LABEL:
        return True, False, False
    raise RuntimeError(f"Opción desconocida: {choice}")


def ask_zip() -> bool:
    choice = ask_select(
        "¿Crear el ZIP?",
        ["Sí, crear el ZIP", "No, dejar solo los MP3 y el TSV"],
    )
    return choice.startswith("Sí")


def ask_deepl_key() -> str:
    from translate_text import load_deepl_key, save_deepl_key

    key = load_deepl_key()
    if key:
        print_muted(
            "DeepL usará la clave ya indicada. "
            "No hace falta escribirla otra vez."
        )
        return key

    require_tty()
    questionary = ensure_questionary()
    answer = questionary.password(
        "Clave de API de DeepL",
        style=menu_style(),
    ).ask()
    if answer is None:
        raise KeyboardInterrupt
    key = answer.strip()
    if not key:
        raise RuntimeError("La clave de DeepL está vacía.")
    save_deepl_key(key)
    print_muted(
        "La clave queda guardada en esta carpeta, fuera de Git. "
        "Las siguientes traducciones con DeepL la reutilizan."
    )
    return key


def ask_return_to_anki() -> bool:
    choice = ask_select(
        "¿Copio el audio a Anki?",
        ["Sí, copiar el audio a Anki", "No, dejarlo en la carpeta de trabajo"],
    )
    return choice.startswith("Sí")


def ask_replace_old_backup(backup_name: str) -> bool:
    choice = ask_select(
        f"Ya existe {backup_name}. ¿Qué hago?",
        [
            "Reemplazar el _old y copiar el recorte",
            "Dejarlo para revisarlo y hacerlo a mano",
        ],
    )
    return choice.startswith("Reemplazar")


def show_kept_in_output(output_audio: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Recorte[/ok]  {markup(display_path(output_audio))}\n"
        "[muted]El archivo se queda en la carpeta de trabajo. Anki no cambia.[/muted]",
        title="Listo",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_anki_replaced(
    anki_mp3: Path,
    backup_mp3: Path | None,
    output_audio: Path,
) -> None:
    if backup_mp3 is None:
        detail = (
            "[muted]El nombre no estaba en collection.media. "
            "Se copió como archivo nuevo. El recorte de trabajo se queda.[/muted]"
        )
        backup_line = "[muted]No había un archivo anterior que pasar a _old.[/muted]"
    else:
        detail = (
            "[muted]La tarjeta sigue usando el mismo nombre. "
            "El archivo anterior queda como _old. El recorte de trabajo se queda.[/muted]"
        )
        backup_line = f"[ok]Copia anterior[/ok]  {markup(display_path(backup_mp3))}"
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Anki[/ok]  {markup(display_path(anki_mp3))}\n"
        f"{backup_line}\n"
        f"[ok]Recorte[/ok]  {markup(display_path(output_audio))}\n"
        f"{detail}",
        title="Audio copiado a Anki",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_cuts_copied(
    kept_path: Path,
    copied: int,
    kept: int,
) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Copiados[/ok]  {copied}\n"
        f"[ok]Sin copiar[/ok]  {kept}\n"
        f"[ok]Carpeta[/ok]  {markup(display_path(kept_path))}\n"
        "[muted]Los cortes de trabajo se quedan. "
        "Si un nombre ya existía, el anterior quedó como _old.[/muted]",
        title="Cortes copiados a Anki",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_long_cut_result(
    run_dir: Path,
    audio_count: int,
    tsv_path: Path | None,
    zip_path: Path | None,
) -> None:
    tsv_line = (
        f"[ok]TSV[/ok]  {markup(tsv_path.name)}"
        if tsv_path is not None
        else "[muted]TSV no creado[/muted]"
    )
    zip_line = (
        f"[ok]ZIP[/ok]  {markup(zip_path.name)}"
        if zip_path is not None
        else "[muted]ZIP no creado[/muted]"
    )
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Carpeta[/ok]  {markup(display_path(run_dir))}\n"
        f"[ok]Cortes[/ok]  {audio_count} MP3\n"
        f"{tsv_line}\n"
        f"{zip_line}\n"
        "[muted]Abre los MP3 y comprueba que cada línea quedó bien cortada.[/muted]",
        title="Audio cortado",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_long_ready(run_dir: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Carpeta[/ok]  {markup(display_path(run_dir))}\n"
        "[muted]Los cortes se quedan en la carpeta de trabajo. Anki no cambia.[/muted]",
        title="Listo",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_scan_batch_banner() -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        "[bold]Recorta el silencio de inicio y de fin de una tanda[/bold]\n"
        "[muted]Lee la carpeta de scan-deck-silence. El flujo de un solo audio no cambia.[/muted]",
        title="edit-audio-anki",
        subtitle="lote",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_scan_batch_summary(
    profile: str,
    deck: str,
    work_dir: Path,
    total: int,
    ready: int,
    skipped: int,
) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Perfil[/ok]  {markup(profile)}\n"
        f"[ok]Deck[/ok]  {markup(deck)}\n"
        f"[ok]Carpeta[/ok]  {markup(display_path(work_dir))}\n"
        f"[ok]Marcados[/ok]  {total}\n"
        f"[ok]Recortados[/ok]  {ready}\n"
        f"[ok]Omitidos[/ok]  {skipped}\n"
        "[muted]Abre output/: los MP3 están juntos y, si pediste TSV, hay un solo archivo. Los originales de Anki siguen igual.[/muted]",
        title="Tanda recortada",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def ask_scan_folder(choices: list[str]) -> str:
    return ask_select("Elige la carpeta del scan:", choices)


def ask_scan_batch_resume(complete: bool) -> str:
    choices = ["Retomar donde se dejó", "Empezar de nuevo"]
    if complete:
        choices.append("Salir")
    return ask_select("Esta tanda ya tiene avance:", choices)


def ask_scan_batch_next() -> str:
    return ask_select(
        "Cuando termines de escuchar:",
        [
            "La tanda quedó bien",
            "Corregir un archivo",
            "Parar y guardar",
        ],
    )


def pause_scan_multi_phrase(mp3_path: Path, srt_path: Path, line_count: int) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[warn]{markup(mp3_path.name)} parece tener varias frases.[/warn]\n"
        f"[ok]Líneas[/ok]  {line_count}\n"
        f"[ok]MP3[/ok]  {markup(display_path(mp3_path))}\n"
        f"[ok]SRT[/ok]  {markup(display_path(srt_path))}\n"
        "[muted]Escucha el audio original y revisa el SRT antes de elegir.[/muted]",
        title="Varias frases",
        border_style="yellow",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
    while True:
        choice = ask_select(
            "Cuando hayas escuchado el audio original:",
            ["Continuar", "Volver a mostrar el SRT"],
        )
        if choice == "Volver a mostrar el SRT":
            show_srt(srt_path)
            continue
        return


def ask_scan_line_split(filename: str) -> str:
    choice = ask_select(
        f"{filename} parece tener varias frases. ¿Qué hago?",
        [
            "Dejarlo con el nombre original",
            "Partirlo en Line_0001, Line_0002, etc.",
        ],
    )
    if choice.startswith("Partirlo"):
        return "lines"
    return "keep"


def ask_return_batch_to_anki() -> bool:
    choice = ask_select(
        "¿Copio los cortes a Anki?",
        [
            "Sí, copiar los cortes a Anki",
            "No, dejarlos en la carpeta de trabajo",
        ],
    )
    return choice.startswith("Sí")


def pause_anki_closed() -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        "[muted]Cierra Anki antes de copiar los audios. "
        "Si el nombre ya existe, el actual pasa a nombre_old.mp3. "
        "Si no existe, se copia como archivo nuevo.[/muted]",
        title="Anki cerrado",
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
    while True:
        choice = ask_select(
            "Cuando Anki esté cerrado:",
            ["Ya cerré Anki", "Salir"],
        )
        if choice == "Salir":
            raise KeyboardInterrupt
        return


def show_scan_batch_kept(work_dir: Path) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Carpeta[/ok]  {markup(display_path(work_dir))}\n"
        "[muted]Los recortes se quedan en la carpeta de trabajo. Anki no cambia.[/muted]",
        title="Listo",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))


def show_scan_batch_returned(
    work_dir: Path,
    returned: int,
    kept: int,
) -> None:
    CONSOLE.print()
    CONSOLE.print(Panel(
        f"[ok]Devueltos[/ok]  {returned}\n"
        f"[ok]Sin devolver[/ok]  {kept}\n"
        f"[ok]Carpeta[/ok]  {markup(display_path(work_dir))}\n"
        "[muted]Si el nombre ya existía, el anterior quedó como nombre_old.mp3. "
        "Si no existía, el recorte se copió como archivo nuevo. "
        "Los recortes de trabajo se quedan.[/muted]",
        title="Tanda copiada a Anki",
        border_style="green",
        box=box.ROUNDED,
        padding=(1, 2),
    ))
