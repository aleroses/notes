# Etapa 2 — Detectar silencio al inicio o al final

Esta etapa mide el silencio de los MP3 que ya lista la etapa 1. Marca los que tengan silencio al inicio o al final. El mínimo por defecto es **0.3 segundos**, y se puede elegir otro tiempo. Se puede revisar de 10 en 10, con otra cantidad o todo de una vez. También se puede pausar y retomar otro día. Todavía no copia archivos y no recorta audio.

El código ya incluye esas opciones. La etapa quedó revisada el 2026-12-20. El uso está en [USAGE-stage-2.md](USAGE-stage-2.md).

## Qué hace

1. Repite el flujo de la etapa 1: perfil, deck, MP3 del deck y subdecks.
2. Pregunta el tiempo mínimo de silencio. Por defecto, 0.3 segundos.
3. Lee el progreso guardado de ese perfil y deck, si existe.
4. Pregunta cómo revisar: de 10 en 10, todo de una vez, u otra cantidad.
5. Mide solo los MP3 pendientes.
6. Calcula el silencio al inicio y el silencio al final.
7. Marca el archivo si cualquiera de esos dos tramos dura el tiempo mínimo elegido o más.
8. Ignora el silencio que esté solo en medio del audio.
9. Al terminar cada tanda, muestra los hallazgos de esa tanda y el acumulado.
10. Si no se eligió todo de una vez, pregunta con flechas si continuar o parar.
11. Guarda el progreso para poder seguir otro día.
12. Actualiza `scan-report.json` y `scan-report.md`.

## Qué no hace

- No copia, mueve ni borra audios.
- No recorta silencios.
- No escribe en Anki.
- No usa Whisper.
- No modifica `edit-audio-anki`.
- No vuelve a medir un MP3 que ya quedó revisado en ese deck, salvo que se pida empezar de nuevo o que cambie el umbral de silencio.

## Cómo se mide

Se usa `ffmpeg` con el filtro `silencedetect`, que ya está en esta máquina. `ffprobe` lee la duración total.

Parámetros de esta etapa:

- Ruido: `-40dB`.
- Duración mínima del tramo detectado: `0.3` segundos por defecto. Se puede elegir otro valor.
- Tanda por defecto: `10` MP3.

Reglas:

- Silencio inicial: un tramo que empieza al comienzo del archivo, en `0` segundos o muy cerca.
- Silencio final: un tramo que llega al final de la duración del archivo.
- Si el archivo entero es silencio y dura el tiempo mínimo elegido o más, se marca.
- Un silencio del tiempo mínimo, o más, solo en el medio no marca el archivo.
- El tiempo se pide en segundos, no en milisegundos. `0.3` son 300 milisegundos.
- Un MP3 faltante no se mide. Sigue en el informe como faltante y no entra en las tandas.

La detección de `silencedetect` mira el volumen, no el texto hablado. Por eso no hace falta Whisper.

## Tandas y reanudación

Después de elegir el deck, se pregunta el tiempo mínimo. Luego, si ya había avance, se retoma o se empieza de nuevo. Después:

1. Pregunta con flechas:
   - `Revisar de 10 en 10`
   - `Revisar todo de una vez`
   - `Elegir otra cantidad`
2. Si eliges otra cantidad, escribes un número. Ese número pasa a ser la tanda. Con `50`, se revisa de 50 en 50.
3. Si no hay progreso, empieza por los primeros pendientes.
4. Si hay progreso compatible, dice cuántos ya se revisaron y cuántos faltan, y sigue por los pendientes.
5. Mide la tanda actual.
6. Muestra si esa tanda encontró algo o no.
7. Si no se eligió todo de una vez, pregunta con flechas:
   - `Continuar con los siguientes N`
   - `Parar y guardar`
8. Si elige continuar y no quedan pendientes, termina.
9. Si elige parar, guarda y sale. Otro día se retoma en el mismo punto.

`Revisar todo de una vez` mide todos los pendientes sin preguntar entre tandas. Sigue mostrando el progreso. Cada 10 archivos guarda el avance, por si se corta a mitad.

Si una tanda no encuentra nada, igual se puede continuar. Si encuentra algo, también se puede continuar o parar ahí.

Al volver a abrir el mismo perfil y deck, si la revisión quedó a medias, se ofrece:

- `Retomar donde se dejó`
- `Empezar de nuevo`

Si el deck ya se revisó por completo, el programa lo dice y ofrece:

- `Retomar donde se dejó`: muestra el informe anterior, sin volver a medir.
- `Empezar de nuevo`: mide otra vez todos los MP3 de ese deck.
- `Salir`: no cambia nada.

Empezar de nuevo borra solo el progreso de ese deck, no los audios de Anki.

Si el avance guardado se midió con otro umbral, no se reutiliza. Hay que medir otra vez con el tiempo elegido.

## Terminal

- Mismo banner, paneles y menús de la etapa 1.
- El subtítulo pasa a `etapa 2`.
- Mientras mide, muestra progreso: archivo actual y cuántos van.
- Tras cada tanda, tabla de los marcados de esa tanda y resumen acumulado.
- Si una tanda no marca ninguno, lo dice con claridad.
- Las preguntas de modo, continuar, parar, retomar o empezar de nuevo usan flechas.
- La cantidad personalizada se escribe.

## Informes y progreso

Carpeta: `data/<perfil>/<deck>/`.

- `scan-progress.json`: revisados, marcados, pendientes y medidas. Sirve para no repetir trabajo.
- `scan-report.json`: detalle interno del estado actual, aunque la revisión esté a medias.
- `scan-report.md`: resumen y solo los MP3 marcados. Si hay faltantes o errores, también los lista.

El progreso incluye:

- Todo lo de la etapa 1.
- `silence_checked` en verdadero solo cuando no quedan pendientes.
- Umbral de ruido, duración mínima y tamaño de tanda.
- Para cada MP3 medido: duración, silencio inicial, silencio final y si quedó marcado.
- Lista de marcados.
- Faltantes, sin medición.

`scan-report.md` no lista cada MP3 del deck. Muestra el resumen, los marcados y, si hace falta, faltantes o errores.

Una tanda terminada se guarda antes de preguntar si continuar. Si el programa se cierra a mitad de una tanda, esa tanda incompleta se vuelve a medir.

Los informes y el progreso no se suben a Git.

## Instalación

No hace falta un paquete nuevo si el entorno de la etapa 1 ya está creado. `ffmpeg` y `ffprobe` ya están instalados.

Si el entorno no existe, los comandos quedan en [USAGE-stage-2.md](USAGE-stage-2.md). La instalación la haces tú.

## Criterio de aceptación

- El tiempo mínimo por defecto es 0.3 segundos, y se puede elegir otro valor en segundos.
- Un MP3 con silencio al inicio igual o mayor que el tiempo elegido aparece.
- Un MP3 con silencio al final igual o mayor que el tiempo elegido aparece.
- Un MP3 sin esos silencios no aparece.
- Un silencio igual o mayor que el tiempo elegido, solo en el medio, no lo marca.
- Se puede revisar de 10 en 10, con otra cantidad o todo de una vez.
- Tras una tanda se puede continuar o parar, salvo cuando se elige todo de una vez.
- Al retomar, no se vuelven a medir los ya revisados.
- Los informes muestran el mismo listado de marcados.
- No se copia ningún archivo.
- Anki no cambia.
- La etapa no se da por revisada hasta ejecutar el comando y comprobar los modos de revisión, pausa y reanudación.

## Revisión del 2026-12-20

Se ejecutó `python3 scan_deck_silence.py` con Anki cerrado y el perfil `Ghost`.

- Deck `Refold English::1k English | Transcription`.
- Primero se midió de 10 en 10, con pausa y reanudación.
- Después se midió el deck entero: 998 MP3, 0 faltantes.
- Con umbral de 3 segundos no marcó ninguno. El silencio más largo al inicio fue de 1.447 segundos.
- Con umbral de 0.3 segundos marcó archivos con silencio corto al inicio o al final.
- La última corrida usó `0.4` segundos y `todo de una vez`: 998 revisados, 111 marcados.
- Al retomar ese deck ya completo, el informe conservó `0.4` segundos y `todo de una vez`.
- `scan-report.md` lista solo los marcados y coincide con el JSON.
- No se copió ningún archivo. Anki no cambió.
