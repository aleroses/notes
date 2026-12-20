#!/usr/bin/env python3
"""Stage 1: choose an Anki profile and deck, then list that deck's MP3 files."""

from __future__ import annotations

import sqlite3
import sys

from anki_collection import (
    ANKI_ROOT,
    anki_process_running,
    collection_path,
    collection_sidecars_present,
    decks_in_scope,
    list_deck_mp3s,
    list_decks,
    list_profiles,
    match_decks,
    media_dir,
    open_collection,
)
from report_writer import SCRIPT_DIR, write_reports
from terminal_ui import (
    ask_deck_fragment,
    choose_deck,
    choose_profile,
    confirm_anki_closed,
    print_error,
    print_muted,
    print_warn,
    require_tty,
    show_banner,
    show_deck,
    show_mp3_table,
    show_profile,
    show_summary,
)

MAX_DECK_MATCHES = 30


def relative_to_tool(path: object) -> str:
    try:
        return str(path.relative_to(SCRIPT_DIR))
    except ValueError:
        return str(path)


def ensure_anki_closed(profile: str) -> None:
    while anki_process_running():
        print_warn("Cierra Anki para leer la colección con seguridad.")
        if not confirm_anki_closed():
            raise SystemExit(1)
        if anki_process_running():
            print_warn("Anki todavía parece abierto.")
    if collection_sidecars_present(profile):
        print_muted(
            "Quedan archivos temporales de la colección. "
            "Si Anki ya está cerrado, se intenta leer igual."
        )


def choose_deck_interactive(decks):
    while True:
        fragment = ask_deck_fragment()
        if not fragment:
            print_warn("Escribe al menos una letra del deck.")
            continue

        matches = match_decks(decks, fragment)
        if not matches:
            print_warn("No hay decks con ese fragmento. Prueba otra vez.")
            continue
        if len(matches) > MAX_DECK_MATCHES:
            print_warn(
                f"Hay {len(matches)} coincidencias. Escribe un fragmento más largo."
            )
            continue
        if len(matches) == 1:
            return matches[0]
        return choose_deck(matches)


def main() -> int:
    require_tty()
    show_banner()

    profiles = list_profiles()
    if not profiles:
        print_error(f"No encontré perfiles en {ANKI_ROOT}.")
        return 1

    if len(profiles) == 1:
        profile = profiles[0]
        show_profile(profile, automatic=True)
    else:
        profile = choose_profile(profiles)
        show_profile(profile, automatic=False)

    ensure_anki_closed(profile)

    collection = collection_path(profile)
    if not collection.is_file():
        print_error(f"No encontré la colección de {profile}.")
        return 1

    try:
        connection = open_collection(collection)
        decks = list_decks(connection)
    except sqlite3.Error as error:
        print_error(f"No pude leer la colección: {error}")
        print_muted("Cierra Anki y vuelve a ejecutar.")
        return 1

    if not decks:
        connection.close()
        print_error("Ese perfil no tiene decks.")
        return 1

    selected = choose_deck_interactive(decks)
    show_deck(selected.human_name)

    scoped = decks_in_scope(decks, selected)
    try:
        mp3s = list_deck_mp3s(
            connection,
            [deck.deck_id for deck in scoped],
            media_dir(profile),
        )
    except sqlite3.Error as error:
        connection.close()
        print_error(f"No pude leer los MP3 del deck: {error}")
        return 1
    connection.close()

    show_mp3_table(mp3s)
    json_path, md_path = write_reports(
        profile=profile,
        deck_name=selected.human_name,
        mp3s=mp3s,
    )
    show_summary(
        profile=profile,
        deck_name=selected.human_name,
        mp3s=mp3s,
        json_path=relative_to_tool(json_path),
        md_path=relative_to_tool(md_path),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
