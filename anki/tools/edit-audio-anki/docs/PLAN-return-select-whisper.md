# Plan: devolver a Anki, elegir varios archivos y procesar con Whisper

Este archivo es el plan de ataque. No cambia el programa todavía. El uso diario sigue en `README.md`.

Rama de trabajo: `notes/edit-audio-anki-return-and-batch-review`.

Cuando apruebes este plan, cada etapa se implementa, se prueba y se commitea por separado. El código de una etapa no se escribe hasta que esa etapa esté aprobada.

No quedan preguntas abiertas. Lee las decisiones y después las etapas.

## Objetivo

1. En todos los cortes, de un archivo o de un lote, ofrecer copiar el resultado a Anki. Si no quieres, el resultado se queda en la carpeta de trabajo.
2. Poder trabajar con un archivo o con varios. Un solo archivo se elige en `data/`. Los lotes van en `data/batches/`.
3. Dejar de pedir si el audio es corto o largo. El programa lo detecta por dentro y siempre transcribe con Whisper.
4. Si el corte deja un solo MP3, sin TSV y sin ZIP, el resultado va sin carpeta padre. Si deja varios archivos, un TSV o un ZIP, va dentro de una carpeta.
5. El SRT de entrada es opcional. El programa siempre genera un SRT de trabajo.
6. Las decisiones de la terminal usan menús con flechas. TSV, traducción y ZIP se marcan con casillas.
7. El margen por defecto pasa a 0,15 s al inicio y 0,20 s al final.
8. Al final, corregir los hallazgos del README y actualizar la documentación solo donde el comportamiento cambie.

## Qué hay hoy

Hay tres comandos:

| Comando | Qué hace |
| --- | --- |
| `python3 translate_audios.py` | Un audio: copia o lee `data/`, genera SRT, pausa, recorta o parte por líneas |
| `python3 translate_audios.py --cut` | Corta con MP3 y SRT ya listos. También acepta una pareja en la línea de comandos |
| `python3 translate_audios.py --from-scan` | Recorta la tanda de `scan-deck-silence` |

### Cuándo un corte vuelve a Anki, hoy

Este cuadro describe el programa **como está ahora**, antes de los cambios. No es la regla nueva.

| Caso | ¿Hoy pregunta si copiar a Anki? | Dónde queda el resultado hoy |
| --- | --- | --- |
| Flujo de un audio, corto, vino de Anki | Sí | `data/output_files/<nombre>/<nombre>.mp3` |
| Flujo de un audio, corto, ya estaba en `data/` | No. Lo deja en la carpeta de salida y termina | `data/output_files/<nombre>/<nombre>.mp3` |
| Flujo de un audio, largo, vino o no de Anki | No. Lo deja en la carpeta de salida y termina | `data/output_files/<nombre>/` con `*_Line_NNNN.mp3`, TSV y ZIP opcional |
| `--cut`, uno o varios pares | No. Lo deja en la carpeta de salida y termina | `data/output_files/<nombre>/` con cortes por línea |
| `--from-scan` | Sí, la tanda entera | `data/scan-batches/<perfil>/<deck>/output/<nombre>/<nombre>.mp3` |

Hoy solo pregunta en dos casos. En los demás corta, deja los archivos en la carpeta de trabajo y no ofrece copiarlos a Anki.

Cuando hoy sí copia a Anki, **copia**. No mueve. En `collection.media/` el original pasa a `nombre_old.mp3` y el recorte queda con el nombre original. El recorte de trabajo se queda donde se generó.

Hoy `replace_anki_media` solo reemplaza un archivo que **ya existe** en `collection.media/`.

### Regla nueva, para todos los cortes

Todo lo que el programa genere te da dos opciones:

1. Copiar el resultado a Anki, en `collection.media/`.
2. No copiarlo. El resultado se queda en la carpeta de trabajo.

Eso vale para un audio de una o varias líneas, venga o no de Anki, para `--cut` y para cualquier lote.

### El SRT sí guía el corte

Hoy el corte lee los tiempos del SRT.

1. Al crear el SRT, Whisper pone el texto. ffmpeg marca el inicio y el fin del habla.
2. En la pausa puedes corregir esos tiempos en el `.srt`.
3. Al cortar, el programa lee el SRT otra vez.
4. Un audio de una línea usa el inicio y el final de esa línea.
5. Un audio de varias líneas usa el inicio y el final de cada línea.
6. ffmpeg corta ese tramo, más el margen.

Si cambias un tiempo del SRT y repites solo el corte, el MP3 nuevo usa ese tiempo, más el margen. Si cambias solo el texto, el corte no cambia. El SRT no guarda el margen.

La pausa para revisar el SRT se mantiene.

### Cómo se detecta una línea o varias

No se cuentan palabras. Tampoco se usa solo el número de líneas que saca Whisper.

1. Whisper transcribe el texto.
2. ffmpeg `silencedetect` busca silencios en medio del audio.
3. Si no hay una pausa interna de **0,45 s** o más, el audio queda en una sola línea y el MP3 conserva el nombre original.
4. Si hay pausas internas de 0,45 s o más, cada tramo de habla es una línea, y los archivos se numeran `Line_0001`, `Line_0002`, etc.
5. El texto de Whisper se reparte en esas líneas.
6. El inicio de la primera línea y el final de la última se alinean con el habla.

ffmpeg, por defecto, solo avisa de silencios de 2 s. Eso es demasiado largo para separar frases. El programa ya usa 0,30 s para marcar el habla. Para partir un audio en varias líneas se usa 0,45 s, para no cortar una frase por una respiración corta.

Fuentes consultadas el 2026-12-23:

- [FFmpeg Filters Documentation, silencedetect](https://ffmpeg.org/ffmpeg-filters.html), duración por defecto 2 s.
- [A Large-Scale Multilingual Study of Silent Pause Duration](https://www.isca-archive.org/speechprosody_2002/campione02_speechprosody.pdf), pausas breves por debajo de 200 ms y pausas medias entre 200 y 1000 ms.
- [Pausing in Dialogues and Read Speech in Swedish](https://www.isca-archive.org/prosody_2001/megyesi01_prosody.pdf), pausas dentro de frase de unos 300 a 600 ms, y pausas entre frases de 1 a 2 s.

## Decisiones ya tomadas

### Copia a Anki

1. En todos los cortes se pregunta si se copia el resultado a Anki o se deja en la carpeta de trabajo.
2. Al aceptar, se **copia**. El recorte de trabajo se queda.
3. Si el nombre ya existe en `collection.media/`, el actual pasa a `nombre_old.mp3` y se copia el nuevo.
4. Si el nombre no existe, se copia con el nombre original.
5. Si el audio no vino de Anki, se listan los perfiles y se elige uno con flechas.
6. Si ya existe `nombre_old.mp3`, el programa avisa y pregunta si se reemplaza o si se deja para revisarlo y hacerlo a mano.
7. Antes de copiar, Anki tiene que estar cerrado.
8. Los archivos `Line_0001`, `Line_0002`, etc. se copian con ese nombre.
9. Crear las tarjetas queda fuera de este programa.

### Un archivo o un lote

10. Al empezar se elige trabajar con un solo archivo o con varios.
11. Un solo archivo se busca en `data/`.
12. Varios archivos se trabajan desde `data/batches/`.
13. Si `data/batches/` tiene carpetas y no tiene MP3 sueltos, se listan las carpetas y se elige una con flechas.
14. Si `data/batches/` solo tiene MP3 sueltos y no tiene carpetas, el programa avisa y trabaja con esos MP3.
15. Si `data/batches/` tiene a la vez MP3 sueltos y carpetas, el programa pide ordenar: dejar cada lote en su carpeta, o quitar los archivos sueltos. Espera la limpieza. Con Enter se continúa, y entonces vuelve a revisar la carpeta.

### SRT, Whisper y corte

16. Se quitan las preguntas de corto o largo, y de silencio o Whisper.
17. Siempre se transcribe con Whisper.
18. El SRT de trabajo se genera siempre.
19. Si ya existe un SRT, se pregunta si se usa ese o se genera uno nuevo. La consola muestra los dos para compararlos. Después se elige con flechas cuál usar para el corte.
20. Una línea deja un MP3 con el nombre original. Varias líneas dejan archivos numerados.
21. En un lote se detecta, archivo por archivo, si es de una línea o de varias.
22. En el lote de scan, si un clip parece tener varias frases, el programa avisa, pausa y pregunta con flechas si se deja con el nombre original o se parte en `Line_0001`, etc.

### TSV, traducción y ZIP

23. Siempre aparece un menú de casillas: `TSV`, `Traducción en TSV` y `ZIP`. Se puede marcar ninguna, una o varias.
24. Si se marca `Traducción en TSV`, se marca también `TSV`. La traducción no se ofrece sola, porque va en la segunda columna del TSV.
25. Si se marca `ZIP` y no se marca `TSV`, el ZIP lleva solo los MP3.
26. Si se marcan `ZIP` y `TSV`, el ZIP lleva los MP3 y el TSV.
27. Si no se marca ninguna casilla, no se crea TSV, no se traduce y no se crea ZIP.

### Salida y margen

28. Un solo MP3, sin TSV y sin ZIP, queda suelto, sin carpeta padre.
29. Si hay varios MP3 del mismo audio, un TSV o un ZIP, todo va dentro de una carpeta.
30. Un lote deja sus resultados en una carpeta del lote.
31. Sin flags, el margen es 0,15 s al inicio y 0,20 s al final en los tres flujos. `--start-padding` y `--end-padding` siguen pudiendo cambiarlo.

### Documentación y alcance

32. La documentación se actualiza al final.
33. `scan-deck-silence` no se modifica.
34. Las decisiones se eligen con flechas y Enter. El nombre del MP3 se escribe para buscar. La clave de DeepL se escribe oculta.

## Etapas y commits

Cada etapa termina con tu prueba en la terminal. El commit lo ejecutas tú. Un commit por etapa. `.obsidian/` no entra.

### Etapa 0. Este plan

Solo este archivo. Sin código.

Commit propuesto:

```text
docs(edit-audio-anki): add the plan for Anki return, file selection, and Whisper
```

### Etapa 1. Margen por defecto y casillas en `--cut`

- Sin flags, el margen pasa a 0,15 s al inicio y 0,20 s al final en los tres flujos.
- `--cut` deja de preguntar traducción y ZIP escribiendo la opción.
- Aparece el menú de casillas: `TSV`, `Traducción en TSV` y `ZIP`.
- Marcar `Traducción en TSV` marca también `TSV`.
- `--translator`, `--zip` y `--no-zip` pueden seguir evitando la pregunta.
- El corte de `--cut` todavía no cambia de forma en esta etapa.

Prueba: `--cut` con una pareja. El margen nuevo se aplica. Las casillas se marcan en la terminal.

Commit propuesto:

```text
feat(edit-audio-anki): change default padding and use checkboxes in --cut
```

### Etapa 2. Whisper siempre, SRT de trabajo y detección de una o varias líneas

- Quitar los menús `Corto` / `Largo` y `Silencio` / `Whisper`.
- Transcribir siempre con Whisper.
- Partir en varias líneas solo si hay una pausa interna de 0,45 s o más.
- Generar siempre el SRT de trabajo.
- Si ya existe un SRT, mostrar el anterior y el nuevo, y elegir con flechas cuál usar.
- Mantener la pausa de revisión.
- Una línea deja el nombre original. Varias líneas dejan `Line_0001`, `Line_0002`, etc.
- Mostrar el menú de casillas.

Prueba: un audio de una frase sale con el nombre original. Un audio con pausas internas de 0,45 s o más sale numerado. Un MP3 sin SRT genera el SRT. Un MP3 con SRT previo muestra los dos y deja elegir.

Commit propuesto:

```text
feat(edit-audio-anki): detect single or multi-line cuts and always use Whisper
```

### Etapa 3. Salida suelta o en carpeta

- Un solo MP3, sin TSV y sin ZIP: archivo suelto.
- Varios archivos, un TSV o un ZIP: carpeta padre.
- Un lote: carpeta del lote.

Prueba: un recorte de una línea, sin TSV ni ZIP, queda suelto. Un corte de varias líneas, o uno con TSV o ZIP, queda en carpeta.

Commit propuesto:

```text
feat(edit-audio-anki): write a single cut MP3 without a parent folder
```

### Etapa 4. Un archivo en `data/` y lotes en `data/batches/`

- Al empezar se elige un solo archivo o varios.
- Un solo archivo se busca en `data/`.
- Varios archivos usan `data/batches/`.
- Si hay carpetas y no hay MP3 sueltos, se listan las carpetas.
- Si solo hay MP3 sueltos, se trabaja con esos MP3.
- Si hay las dos cosas, se pide limpiar `data/batches/` y se espera Enter.
- Si falta el SRT, se genera.
- En cada archivo se detecta si es de una línea o de varias.
- `--cut` deja de exigir que tú traigas el SRT.

Prueba: un MP3 en `data/`. Un lote en una carpeta de `data/batches/`. MP3 sueltos en `data/batches/` sin subcarpetas. El aviso cuando hay carpetas y MP3 sueltos a la vez.

Commit propuesto:

```text
feat(edit-audio-anki): process one file from data or a batch from data/batches
```

### Etapa 5. Copiar a Anki en todos los cortes

- Tras aceptar el corte, preguntar si se copia a Anki o se deja en la carpeta de trabajo.
- Vale para un audio, para `--cut`, para un lote de `data/batches/` y para el lote de scan.
- Si el audio no vino de Anki, elegir perfil.
- Si el nombre no existe en `collection.media/`, copiarlo como archivo nuevo.
- Si existe, pasar el actual a `nombre_old.mp3`.
- Si `_old` ya existe, avisar y preguntar si se reemplaza o se deja para hacerlo a mano.
- Esperar a que Anki esté cerrado.
- Los `Line_0001` se copian con ese nombre.

Prueba: aceptar y rechazar en un audio de Anki, en un audio que no vino de Anki, en `--cut` y en un lote. Probar también un `_old` que ya exista.

Commit propuesto:

```text
feat(edit-audio-anki): offer to copy every finished cut into Anki
```

### Etapa 6. El lote de scan-deck-silence

- Mantener `--from-scan`.
- Aplicar el margen nuevo, el SRT de trabajo, las casillas y la copia a Anki.
- Si un clip parece tener varias frases, avisar, pausar y preguntar con flechas si se deja con el nombre original o se parte en `Line_0001`, etc.
- No modificar `scan-deck-silence`.

Prueba: una tanda corta conocida. Un clip de una frase sigue con el nombre original. Si aparece un clip con varias frases, sale el aviso y el menú de flechas.

Commit propuesto:

```text
feat(edit-audio-anki): align scan batches with the new cut and Anki copy rules
```

### Etapa 7. Documentación

Se hace al final. No se reescribe lo que no cambió.

1. En `## 1. Instalar`, decir que primero hay que clonar el repositorio de GitHub. El remoto es `git@github.com:aleroses/notes.git`. La carpeta del programa queda en `anki/tools/edit-audio-anki`.
2. En el flujo de un audio de Anki, `#### Pasos` no debe presentar `Ya está en data` como parte de ese flujo. Eso se explica en el flujo de archivos ya listos.
3. En el gráfico, `¿Devolver a Anki?` debe nombrar `collection.media/`.
4. Cada flujo lleva solo sus pasos.
5. Mejorar la frase de los menús con flechas.
6. Documentar el margen 0,15 / 0,20, el SRT de trabajo, la detección interna, `data/batches/`, las casillas, la salida suelta o en carpeta, y la copia a Anki.

Archivo principal: `README.md`.

Commit propuesto:

```text
docs(edit-audio-anki): document clone steps, Anki copy, and the updated flows
```

## Orden para leer y aprobar

1. Lee `## Decisiones ya tomadas`.
2. Lee `## Etapas y commits`.
3. Si el plan te sirve, di `aplica` o pide el commit de este plan.
4. El commit de la etapa 0 solo guarda este archivo. Todavía no cambia el programa.
5. Después se implementa la etapa 1. Tú la pruebas. Si está bien, te doy el commit de esa etapa.

## Fuera de este plan

- No se modifica `scan-deck-silence`.
- No se crean notas nuevas en Anki al copiar medios.
- No se traduce la documentación.
- No se abre el explorador de archivos para elegir lotes.
