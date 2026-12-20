# Etapa 1 — Perfil, deck y MP3 del deck

Esta etapa elige el perfil y el deck, y lista los MP3 de esas notas. Todavía no mide silencios y no copia archivos.

El código de esta etapa ya está escrito y revisado. El uso está en [USAGE-stage-1.md](USAGE-stage-1.md).

## Qué hace

1. Busca los perfiles en `/home/ghost/.local/share/Anki2/`.
2. Si hay varios, los muestra en un menú de flechas. Si hay uno solo, lo usa y lo indica.
3. Pide un fragmento del nombre del deck.
4. Si hay una coincidencia, usa ese deck. Si hay varias, las lista y se elige con flechas. Si no hay ninguna, pide el fragmento otra vez.
5. Si hay más de 30 coincidencias, pide un fragmento más largo.
6. Lee `collection.anki2` en solo lectura.
7. Toma las notas del deck elegido y de sus subdecks.
8. Extrae cada `[sound:….mp3]`. Un mismo archivo se lista una sola vez.
9. Comprueba si el MP3 existe en `collection.media`.
10. Muestra el listado en la terminal.
11. Escribe `scan-report.json` y `scan-report.md`.

## Qué no hace

- No mide silencio.
- No copia, mueve ni borra audios.
- No escribe en `collection.anki2` ni en `collection.media`.
- No usa Whisper.
- No modifica `edit-audio-anki`.

## Diseño de la terminal

El diseño debe ser moderno:

- Banner al abrir el programa.
- Paneles para el perfil, el deck y el resumen.
- Menús de flechas con estilo actual, no listas numeradas para teclear.
- Tabla o lista clara de los MP3 encontrados.
- Colores para acierto, aviso y dato secundario.
- Rutas legibles, sin volcar texto plano sin estructura.

Paquetes previstos: `rich` para el aspecto y `questionary` para los menús de flechas.

## Anki abierto

Antes de leer la colección, avisa si el proceso de Anki está abierto y pide cerrarlo. Si quedan archivos temporales de la colección y Anki ya está cerrado, intenta leer igual. Si la colección no se puede leer, se detiene y no escribe informes a medias.

## Informes

Carpeta: `data/<perfil>/<deck>/`.

En el nombre de carpeta, espacios y `::` pasan a `-`. El nombre real del perfil y del deck queda dentro de los informes.

`scan-report.md` incluye:

- Perfil y deck.
- Fecha de la corrida.
- Cuántos MP3 se encontraron.
- Lista de archivos, y si falta alguno en `collection.media`.
- Nota: esta etapa todavía no revisa silencios.

`scan-report.json` guarda los mismos datos para las etapas siguientes.

Una corrida nueva del mismo perfil y deck reemplaza los informes anteriores. Los informes no se suben a Git.

## Terminal

- Mensajes en castellano.
- Perfil y coincidencias de deck con flechas y Enter.
- El fragmento del deck se escribe.

## Instalación

Hace falta un entorno propio de este proyecto. No se usa el entorno de `edit-audio-anki`.

La instalación la haces tú. El comando queda en [USAGE-stage-1.md](USAGE-stage-1.md).

## Criterio de aceptación

- Con un deck real, la lista coincide con los MP3 de esas notas y de sus subdecks.
- Un perfil único no pide menú. Varios perfiles sí.
- Un fragmento con varias coincidencias abre el menú de flechas.
- La terminal se ve moderna: banner, paneles, menús de flechas y listado claro.
- Los dos informes quedan escritos y se pueden revisar.
- No cambia ningún archivo de Anki.
- La etapa no se da por revisada hasta ejecutar `python3 scan_deck_silence.py` y comprobar el flujo.

## Revisión del 2026-12-20

Se instaló el entorno del proyecto y se ejecutó `python3 scan_deck_silence.py` con Anki cerrado.

Primera corrida:

- Perfil `Ghost`, único perfil, sin menú.
- Fragmento `1k English | transcription`.
- Deck `Refold English::1k English | Transcription`.
- 998 MP3, 0 faltantes.
- Informes en `data/Ghost/Refold-English-1k-English-|-Transcription/`.

Segunda corrida:

- Fragmento `4k`, con varias coincidencias y elección por flechas.
- Deck `Essential English::4k English | Dictation`, con subdecks.
- 3600 MP3, 0 faltantes.
- Informes en `data/Ghost/Essential-English-4k-English-|-Dictation/`.
- El resumen de la terminal coincidió con el Markdown.

No se probó el menú de varios perfiles, porque en esta máquina solo está `Ghost`. Tampoco se probó el aviso con Anki abierto.

La etapa 1 queda lista para commit. La etapa 2 todavía no empieza.
