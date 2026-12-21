# Etapa 3 — Copiar los MP3 marcados

Esta etapa copia a la carpeta de trabajo los MP3 que la etapa 2 ya marcó. Los originales se quedan en Anki. No recorta audio.

El código de esta etapa ya está escrito y revisado. El uso está en [USAGE-stage-3.md](USAGE-stage-3.md).

## Qué hace

1. Repite el flujo de la etapa 2: perfil, deck, tiempo mínimo, tandas y reanudación.
2. Copia solo cuando la revisión de ese deck está completa.
3. Si la revisión quedó a medias, guarda el avance y no copia.
4. Si no hay ningún MP3 marcado, lo dice y no copia nada.
5. Si hay marcados, pregunta con flechas:
   - `Copiar los MP3 marcados`
   - `No copiar ahora`
6. Copia cada marcado desde `collection.media` a `data/<perfil>/<deck>/`.
7. Conserva el nombre original del archivo.
8. Deja en esa misma carpeta los informes y el progreso.
9. Si un archivo ya existe en la carpeta de trabajo, no lo pisa sin avisar.
10. Si un marcado ya no está en `collection.media`, lo anota y sigue con el resto.
11. Muestra cuántos se copiaron, cuántos se omitieron y dónde quedaron.
12. Actualiza `scan-report.json` y `scan-report.md` con qué se copió y dónde quedó.

Si el deck ya estaba revisado por completo y se elige `Retomar donde se dejó`, muestra el informe anterior y ofrece la misma copia.

## Qué no hace

- No copia mientras queden MP3 pendientes.
- No copia archivos que no estén marcados.
- No mueve, renombra ni borra audios de `collection.media`.
- No escribe en `collection.anki2`.
- No recorta silencios.
- No devuelve archivos a Anki.
- No modifica `edit-audio-anki`.
- No borra los MP3 ya copiados cuando se elige `Empezar de nuevo`.

## Carpeta de trabajo

La copia usa la misma carpeta de los informes:

`data/<perfil>/<deck>/`

Ejemplo, con el perfil `Ghost` y el deck `Refold English::1k English | Transcription`:

`data/Ghost/Refold-English-1k-English-|-Transcription/`

Ahí quedan `scan-progress.json`, `scan-report.json`, `scan-report.md` y los MP3 copiados. Los nombres de carpeta siguen la regla de las etapas anteriores: espacios y `::` pasan a `-`.

La copia lee el original y escribe otro archivo. El de Anki no cambia de sitio ni de nombre.

## Si el archivo ya existe

Antes de copiar, el programa mira si algún marcado ya está en la carpeta de trabajo.

Si no hay ninguno, copia todos los marcados.

Si hay alguno, muestra cuántos ya están y pregunta con flechas:

- `Omitir los que ya están`: deja esas copias como están y copia solo los que faltan.
- `Reemplazar los que ya están`: vuelve a copiar esos archivos encima de la copia de trabajo. El original de Anki no se toca.
- `Cancelar la copia`: no copia nada en esa corrida.

Omitir un archivo ya presente cuenta como omitido, no como error.

## Si falta el original

Un MP3 marcado se midió porque existía. Si al copiar ya no está en `collection.media`, el programa lo anota como error de copia, sigue con el resto y lo deja en el informe.

## Empezar de nuevo

`Empezar de nuevo` borra solo el progreso de ese deck. Los MP3 ya copiados se quedan en la carpeta de trabajo. La siguiente copia vuelve a avisar si esos archivos ya están.

Si cambia el tiempo mínimo, el avance anterior no se reutiliza. Las copias anteriores tampoco se borran.

## Terminal

- Mismo banner, paneles y menús de las etapas anteriores.
- El subtítulo pasa a `etapa 3`.
- Mientras copia, muestra progreso: archivo actual y cuántos van.
- Las preguntas de copiar, omitir, reemplazar o cancelar usan flechas.
- Al terminar, un panel dice cuántos se copiaron, cuántos se omitieron, cuántos fallaron y la carpeta de destino.
- Si la revisión quedó a medias, el resumen dice que la copia espera a que no queden pendientes.

## Informes

Carpeta: `data/<perfil>/<deck>/`.

`scan-report.json` y `scan-report.md` siguen mostrando el resumen y los marcados. Cuando hay una copia, o un intento de copia, anotan también:

- Si se copió, se omitió o se canceló.
- Cuántos se copiaron, se omitieron o fallaron.
- La carpeta de destino.
- Para cada marcado, si quedó copiado, omitido porque ya estaba, o con error.

`scan-report.md` no lista cada MP3 del deck. En la sección de marcados puede indicar el resultado de la copia de cada archivo marcado.

Si se elige `No copiar ahora`, los informes dejan constancia de que esa corrida no copió.

Los informes, el progreso y los MP3 copiados no se suben a Git.

## Instalación

No hace falta un paquete nuevo. El entorno de las etapas anteriores alcanza.

Si el entorno no existe, los comandos quedan en [USAGE-stage-3.md](USAGE-stage-3.md). La instalación la haces tú.

## Criterio de aceptación

- Solo se copian MP3 marcados, y solo con la revisión completa.
- Cada archivo copiado está en `data/<perfil>/<deck>/` con el nombre original.
- Ese mismo archivo sigue en `collection.media` con el mismo nombre.
- Un archivo que ya estaba en la carpeta de trabajo no se pisa sin avisar.
- Los informes dicen qué se copió y dónde quedó.
- La terminal muestra cuántos se copiaron y la carpeta de destino.
- Anki no cambia.
- La etapa no se da por revisada hasta ejecutar el comando y comprobar la copia, el aviso de archivo existente y que el original sigue en Anki.

## Revisión del 2026-12-20

Se ejecutó `python3 scan_deck_silence.py` con Anki cerrado y el perfil `Ghost`.

- Deck `Refold English::1k English | Transcription`, ya revisado con `0.4` segundos: 998 MP3, 111 marcados.
- La primera copia dejó 111 MP3 en `data/Ghost/Refold-English-1k-English-|-Transcription/`.
- Esos 111 archivos siguen en `collection.media`, con el mismo nombre y el mismo tamaño.
- Al volver a copiar, el programa avisó que ya estaban y se omitieron los 111. Las copias y los originales no cambiaron.
- `scan-report.md` anota la copia y coincide con el JSON.
- Anki no cambió.
