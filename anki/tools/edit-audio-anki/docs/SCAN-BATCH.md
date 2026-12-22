# Recorte por lotes desde scan-deck-silence

Este documento es el plan del flujo nuevo. El uso paso a paso está en [USAGE-scan-batch.md](USAGE-scan-batch.md). El flujo de un solo audio no cambia: sigue en `README.md` y en [USAGE-stage-5.md](USAGE-stage-5.md).

`scan-deck-silence` no se modifica. Solo se lee su carpeta de resultados.

## Qué hay hoy

`scan-deck-silence` deja, por perfil y deck:

- `scan-report.json` con perfil, deck y lista `flagged`
- `scan-report.md`
- los MP3 copiados, con el mismo nombre que en Anki

Ejemplo listo: `../scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription/` con 71 MP3.

`edit-audio-anki` hoy procesa un audio:

- `python3 translate_audios.py` copia, genera SRT, pausa, recorta el corto o parte el largo, y si el corto vino de Anki puede devolverlo
- al devolver, el original pasa a `nombre_old.mp3` y el recorte queda con el nombre original
- `python3 translate_audios.py --cut` sigue cortando por líneas

Ese recorte corto ya quita silencio de inicio y de fin: usa el primer y el último tiempo del SRT, con 0,10 s de margen. En audio corto, Whisper pone el texto y ffmpeg marca el habla.

## Cómo encaja sin cambiar el uso actual

`python3 translate_audios.py` y `--cut` se quedan igual. El lote entra por un comando nuevo, para no meter decenas de MP3 en `data/` y romper el emparejado actual.

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
python3 translate_audios.py --from-scan
```

Si pasas la carpeta, ponla entre comillas. El nombre lleva `|`, y zsh lo toma como tubería si no hay comillas:

```bash
python3 translate_audios.py --from-scan '../scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription'
```

Usa el `.venv` de `edit-audio-anki`, no el de `scan-deck-silence`. Pasa la carpeta del deck, no `data/Ghost/`.

Si omites la ruta, el programa lista las carpetas de `../scan-deck-silence/data/` que tengan `scan-report.json` y MP3 copiados, y eliges con flechas.

```mermaid
flowchart TD
    scanOut[Carpeta de scan-deck-silence] --> readJson[Leer scan-report.json]
    readJson --> copyWork[Copiar MP3 a carpeta de trabajo de edit-audio-anki]
    copyWork --> whisperAll[Whisper y SRT de todos]
    whisperAll --> cutAll[Recortar todos como audio corto]
    cutAll --> review[Escuchar y corregir solo los que queden mal]
    review --> recut[Recortar otra vez ese archivo]
    recut --> review
    review --> confirm[Confirmar la tanda]
    confirm --> ankiReturn[Renombrar original a _old y copiar el recorte]
```

## Decisiones

- Tratar todos los marcados como audio corto: un MP3 con el nombre original. El corte por líneas cambiaría el nombre y Anki dejaría de encontrar el audio.
- SRT siempre con Whisper.
- Recorte con el margen actual de 0,10 s.
- No escribir nada dentro de `scan-deck-silence`. Solo leer JSON y copiar MP3.
- Trabajar en `data/scan-batches/<perfil>/<deck>/`, fuera de `data/` suelto, porque el flujo actual no entra en subcarpetas.
- Tras generar y cortar toda la tanda, revisas y corriges solo los que queden mal. El SRT se edita a mano; el programa recorta otra vez ese archivo.
- Al aceptar la tanda, devolver a Anki igual que ahora: original a `nombre_old.mp3` y recorte con el nombre original. Si ya existe `_old`, no se pisa y ese recorte se queda en la carpeta de trabajo.
- Pedir una confirmación de la tanda antes de escribir en `collection.media`, y pedir Anki cerrado.
- Guardar avance del lote para parar y retomar.
- Cargar el modelo Whisper una vez por tanda, solo en este flujo nuevo.

## Archivos de este flujo

- `translate_audios.py`: flag `--from-scan`. Sin ese flag, el flujo guiado y `--cut` siguen igual.
- `scan_batch.py`: leer el informe, copiar MP3, generar SRT, cortar, recortar de nuevo y devolver a Anki.
- `terminal_ui.py`: banner, lista de la tanda, pausa de revisión y menús de corregir o devolver.
- `make_srt.py`: reutilizar un modelo ya cargado, sin cambiar el resultado del flujo de un archivo.
- `anki_media.py`: reutilizar la devolución actual a Anki.
- `README.md` y `docs/USAGE-scan-batch.md`.

## Flujo de uso

1. Cierras Anki.
2. En `scan-deck-silence` ya tienes el JSON, el Markdown y los MP3 copiados.
3. En `edit-audio-anki` ejecutas `--from-scan`.
4. El programa copia los MP3 a su carpeta de trabajo, genera un SRT Whisper por archivo y recorta todos.
5. Te deja escuchar. Si uno quedó mal, corriges su SRT y pide recortar solo ese.
6. Cuando la tanda está bien, confirmas y cada original de Anki pasa a `nombre_old.mp3`; el recorte queda con el nombre original.

## Cómo comprobar que el flujo actual no cambió

- `python3 translate_audios.py` sigue preguntando Anki o `data`, un solo MP3, corto o largo, SRT, pausa y recorte.
- `python3 translate_audios.py --cut` sigue igual.
- Un audio corto de Anki sigue pudiendo volver con `nombre_old.mp3`.

## Prueba del lote

Usar la carpeta ya copiada de `Refold English::1k English | Transcription`. Comprobar que los originales siguen en `collection.media` hasta aceptar la devolución, que cada recorte conserva el nombre, y que un SRT corregido recorta otra vez solo ese archivo.
