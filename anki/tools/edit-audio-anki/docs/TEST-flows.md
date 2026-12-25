# Pruebas de edit-audio-anki

Esta guía sirve para probar el programa sin olvidar ningún flujo. El uso diario sigue en `README.md`. El plan de cambios está en [PLAN-return-select-whisper.md](PLAN-return-select-whisper.md).

Marca cada prueba cuando la hagas. Si una falla, anota el flujo, el comando y lo que viste.

## Antes de probar

1. Cierra Anki si vas a copiar audio.
2. Entra a la carpeta del programa y activa el entorno:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

3. El prompt tiene que mostrar `edit-audio-anki`. Si muestra `scan-deck-silence`, ejecuta `deactivate` y activa este entorno.
4. Corre las pruebas unitarias:

```bash
python3 -m unittest discover -s tests -v
```

5. Ten a mano:
   - un MP3 de Anki, de una frase
   - un MP3 con más de una frase y una pausa interna de 0,45 s o más
   - un MP3 suelto en `data/` sin `.srt`, para el flujo de un audio
   - un MP3 suelto en `data/` que ya tenga `.srt`, para comparar el SRT anterior y el nuevo
   - un `.mp3` suelto en `data/`, con o sin `.srt`, para `--cut`
   - una carpeta con MP3 dentro de `data/batches/`, para el lote
   - MP3 sueltos en `data/batches/`, sin subcarpetas, para el otro modo de lote
   - una carpeta de `scan-deck-silence` con `scan-report.json` y MP3 copiados, para `--from-scan`

Los menús se usan con flechas y Enter. El menú de archivos extra también se elige con flechas y Enter.

## Qué cambió en la etapa 7

El programa no cambia en esta etapa. El README describe el uso actual:

- Primero hay que clonar `git@github.com:aleroses/notes.git`. El programa queda en `anki/tools/edit-audio-anki`.
- El flujo de un audio de Anki no presenta `Ya está en data` como parte de ese flujo.
- El gráfico de copia nombra `collection.media/`.
- Cada flujo lleva solo sus pasos.
- El margen es 0,15 s antes y 0,20 s después.
- El README documenta el SRT de trabajo, la pausa de 0,45 s, `data/batches/`, el menú de archivos extra, la salida suelta o en carpeta, y la copia a Anki.

## Qué cambió en la etapa 6

Estas pruebas cubren lo que ya está hecho:

- Sin flags, el margen por defecto es 0,15 s al inicio y 0,20 s al final.
- El flujo guiado ya no pregunta si el audio es corto o largo.
- El flujo guiado ya no pregunta silencio o Whisper. Siempre transcribe con Whisper.
- El SRT de trabajo se genera siempre.
- Si ya existe un SRT, la consola muestra el anterior y el nuevo, y se elige con flechas.
- Una pausa interna de 0,45 s o más parte el audio en varias líneas. Una pausa más corta deja una sola línea.
- Una línea deja el MP3 con el nombre original. Varias líneas dejan `Line_0001`, `Line_0002`, etc.
- El flujo guiado y `--cut` muestran el menú `TSV: oración original y [sound:archivo.mp3]`, `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]`, `ZIP: todo en un comprimido` y `Nada: solo los MP3 cortados`. Se elige una opción con flechas y Enter.
- Al empezar, `python3 edit_audio_anki.py` pregunta si procesar un solo archivo o varios.
- Un solo archivo se busca en `data/`, o se copia desde Anki.
- Varios archivos salen de `data/batches/`.
- Si `data/batches/` tiene carpetas y no tiene MP3 sueltos, se listan las carpetas y se elige una con flechas.
- Si `data/batches/` solo tiene MP3 sueltos, avisa y trabaja con esos MP3.
- Si hay carpetas y MP3 sueltos a la vez, pide ordenar la carpeta y espera Enter.
- En un lote, cada archivo se detecta por separado como una línea o varias.
- El resultado del lote queda en `data/output_files/<lote>/`, con todos los MP3 cortados juntos y, si pediste TSV, un solo `<lote>_anki.tsv`.
- `--cut` ya no exige el `.srt`. Si falta, lo genera con Whisper.
- Si el SRT de `--cut` tiene una sola línea, el corte sale con el nombre original.
- Un solo MP3, sin TSV y sin ZIP, queda suelto en `data/output_files/<nombre>.mp3`.
- Si hay varios MP3 de un mismo audio, un TSV o un ZIP, todo va dentro de `data/output_files/<nombre>/`.
- Tras aceptar el corte, un audio, `--cut`, un lote de `data/batches/` y el lote de scan preguntan si se copia el resultado a Anki o se deja en la carpeta de trabajo.
- Si el audio no vino de Anki, se elige el perfil con flechas.
- Si el nombre no existe en `collection.media/`, se copia como archivo nuevo.
- Si el nombre existe, el actual pasa a `nombre_old.mp3` y se copia el recorte.
- Si `nombre_old.mp3` ya existe, avisa y pregunta si se reemplaza o se deja para hacerlo a mano.
- Antes de copiar, Anki tiene que estar cerrado.
- Los archivos `Line_0001`, `Line_0002`, etc. se copian con ese nombre.
- La copia no mueve el recorte: el archivo de trabajo se queda.
- El lote de scan usa el SRT de trabajo, el menú de archivos extra y la copia a Anki.
- Si un clip de scan parece tener varias frases, avisa, pausa para escuchar el original y pregunta con flechas si se deja con el nombre original o se parte en `Line_0001`.
- Un clip de scan de una frase sigue con el nombre original.
- Si eliges dejar el nombre original, el corte usa el inicio de la primera línea y el final de la última.
- Si eliges partirlo, salen `Line_0001`, `Line_0002`, etc. y esos nombres se copian a Anki.
- En el lote de scan, todos los MP3 cortados quedan juntos en `output/`. Si pediste TSV, hay un solo archivo con los textos de toda la tanda.

La etapa 6 ya cubre el lote de scan. El README se actualiza en la etapa 7.

## Flujo 1. Un audio: `python3 edit_audio_anki.py`

Este flujo copia o lee un MP3, genera el SRT con Whisper, pausa, corta una o varias líneas y muestra el menú de archivos extra. Tras aceptar el corte, pregunta si copiar el resultado a Anki.

### Arranque

- [ ] `python3 edit_audio_anki.py` abre el panel y pregunta `¿Qué quieres procesar?` con flechas.
- [ ] `Un solo archivo` sigue a `¿De dónde viene el audio?`.
- [ ] `Anki` pide perfil, si hay más de uno, y luego el nombre o una parte del nombre.
- [ ] `Ya está en data` pide el nombre y usa el MP3 suelto de `data/`.
- [ ] Si el nombre no existe, avisa y deja escribir otra vez.
- [ ] Si hay varias coincidencias, deja elegir el archivo con flechas.
- [ ] Ya no pregunta `¿Qué tipo de audio es?`.
- [ ] Ya no pregunta `¿Cómo genero el SRT?`.

### SRT de trabajo

- [ ] Siempre genera un SRT nuevo con Whisper, aunque el MP3 no tuviera `.srt`.
- [ ] Si `data/` no tenía `.srt`, deja `data/<nombre>.srt` y lo muestra.
- [ ] Si `data/` ya tenía `.srt`, muestra el SRT anterior y el SRT nuevo.
- [ ] Después de mostrar los dos, pregunta con flechas `¿Qué SRT uso para el corte?`.
- [ ] `Usar el SRT anterior` deja el `.srt` que ya estaba.
- [ ] `Usar el SRT nuevo` reemplaza `data/<nombre>.srt` con el SRT recién generado.
- [ ] Al terminar la comparación, no queda `data/<nombre>.generated.srt` ni `data/.<nombre>.generated.srt`.
- [ ] En la pausa se pueden abrir `data/<nombre>.mp3` y `data/<nombre>.srt`.
- [ ] `Volver a mostrar el SRT` vuelve a imprimir el SRT elegido.
- [ ] `Continuar` sigue al menú de archivos extra y al corte.

### Una línea o varias

- [ ] Un audio de una frase, sin pausa interna de 0,45 s, deja un SRT de una línea.
- [ ] Un audio con una pausa interna de 0,45 s o más deja un SRT de varias líneas.
- [ ] Una pausa interna más corta que 0,45 s no parte el audio en dos líneas.
- [ ] El inicio de la primera línea y el final de la última quedan alineados con el habla.
- [ ] El `.srt` de la pausa muestra los tiempos del habla, no el margen.

### Menú de archivos extra

Después de `Continuar` en la pausa:

- [ ] Aparece el menú `TSV: oración original y [sound:archivo.mp3]`, `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]`, `ZIP: todo en un comprimido` y `Nada: solo los MP3 cortados`.
- [ ] La primera opción dice `TSV: oración original y [sound:archivo.mp3]`.
- [ ] Ninguna opción viene preseleccionada. No hay casillas ni ayuda de Espacio.
- [ ] Te mueves con las flechas y confirmas con Enter.
- [ ] Si eliges `Nada` y pulsas Enter, quedan solo los MP3 cortados. No pregunta traducción y no hay TSV ni ZIP.
- [ ] Si eliges `TSV: oración original y [sound:archivo.mp3]`, hay TSV, la columna de traducción queda vacía y no hay ZIP.
- [ ] Si eliges `TSV + traducción`, pregunta Google o DeepL con flechas, crea el TSV y no crea ZIP.
- [ ] Si eliges `ZIP: todo en un comprimido`, pregunta Google o DeepL, crea el TSV traducido y el ZIP lleva los MP3 y el TSV.
- [ ] Si eliges DeepL y todavía no hay clave guardada, pide la clave oculta, salvo que ya exista `DEEPL_API_KEY`.
- [ ] Con una clave válida, DeepL traduce y no sale `module 'deepl' has no attribute 'Translator'`.
- [ ] Si vuelves a traducir con DeepL, no pide la clave otra vez.
- [ ] Si el corte quedó mal, `Repetir solo el corte` no vuelve a preguntar ese menú.

### Margen

- [ ] Sin flags, el corte usa 0,15 s antes y 0,20 s después.
- [ ] Con `python3 edit_audio_anki.py --start-padding 0.20 --end-padding 0.25`, el corte usa esos valores.
- [ ] Si el SRT dice `00:00:01,447 --> 00:00:03,868`, sin flags el corte va de 1,297 s a 4,068 s, salvo que el archivo empiece o acabe antes.

### Corte de una línea

- [ ] Si eliges `Nada`, deja un MP3 suelto en `data/output_files/<nombre>.mp3`.
- [ ] En ese caso no crea la carpeta `data/output_files/<nombre>/`.
- [ ] Si eliges TSV, TSV + traducción o ZIP, el MP3 de una línea queda en `data/output_files/<nombre>/`, junto con el TSV o el ZIP.
- [ ] El MP3 de una línea conserva el nombre original.
- [ ] No crea `nombre_Line_0001.mp3`.
- [ ] Pregunta `¿El corte quedó bien?`.
- [ ] Si el corte quedó mal, corriges el SRT, eliges `Repetir solo el corte` y el MP3 nuevo usa los tiempos corregidos.
- [ ] Si el corte quedó bien, pregunta `¿Copio el audio a Anki?`.
- [ ] Si el audio no vino de Anki y aceptas copiarlo, pide el perfil con flechas.
- [ ] Si aceptas copiarlo y Anki está abierto, pide `Ya cerré Anki` o `Salir`, y no copia hasta que Anki esté cerrado.
- [ ] Si el nombre no existe en `collection.media/`, lo copia como archivo nuevo. No crea `nombre_old.mp3`.
- [ ] Si el nombre ya existe, el actual pasa a `nombre_old.mp3` y el recorte queda con el nombre original.
- [ ] Si `nombre_old.mp3` ya existe, avisa y pregunta si se reemplaza o se deja para hacerlo a mano.
- [ ] Si eliges reemplazar, el `_old` anterior se sustituye y el recorte queda con el nombre original.
- [ ] Si eliges dejarlo, Anki no cambia y el recorte se queda en la carpeta de trabajo.
- [ ] Si no aceptas copiar, el recorte se queda en la carpeta de trabajo y Anki no cambia. Si no pediste TSV ni ZIP, ese recorte es el MP3 suelto.
- [ ] Después de copiar, el recorte de trabajo sigue en `data/output_files/`.

### Corte de varias líneas

- [ ] Deja `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3`, etc. dentro de `data/output_files/<nombre>/`.
- [ ] Si pediste TSV o ZIP, también quedan en esa carpeta.
- [ ] Si el corte quedó bien, pregunta si copiar los cortes a Anki.
- [ ] Si aceptas, cada `Line_0001`, `Line_0002`, etc. se copia a `collection.media/` con ese mismo nombre.
- [ ] Si el corte quedó mal, repite solo el corte.

## Flujo 2. Lote: `python3 edit_audio_anki.py` y `Varios archivos`

Este flujo lee `data/batches/`. No copia desde Anki al empezar. Al terminar, pregunta si copiar los cortes a Anki.

`data/batches/` es la entrada: ahí copias los MP3 originales y ahí queda el SRT de trabajo. `data/output_files/<lote>/` es la salida: cortes, TSV y ZIP. Si el lote eran MP3 sueltos, el nombre del lote es `batches` y la salida es `data/output_files/batches/`. Si el lote era una carpeta, por ejemplo `data/batches/lesson/`, la salida es `data/output_files/lesson/`.

### Arranque del lote

- [ ] `Varios archivos` mira `data/batches/`, no los MP3 sueltos de `data/`.
- [ ] Si hay una o más carpetas con MP3 y no hay MP3 sueltos, lista esas carpetas y deja elegir una con flechas.
- [ ] Si solo hay MP3 sueltos y no hay carpetas, avisa que no hay carpetas y trabaja con esos MP3.
- [ ] En ese modo, el nombre del lote es `batches` y el resultado queda en `data/output_files/batches/`.
- [ ] Esa carpeta tiene los MP3 cortados juntos y, si pediste TSV, solo `batches_anki.tsv`.
- [ ] Si hay carpetas y MP3 sueltos a la vez, pide ordenar `data/batches/` y espera Enter.
- [ ] Después de Enter, vuelve a revisar `data/batches/`.
- [ ] Si no hay ningún MP3, avisa y no corta.
- [ ] Una carpeta vacía, sin MP3, no aparece en la lista.

### SRT y corte del lote

- [ ] Siempre genera un SRT de trabajo con Whisper, aunque el MP3 ya tuviera `.srt`.
- [ ] Ese SRT queda al lado del MP3 original, en `data/batches/` o en la carpeta del lote.
- [ ] Los MP3 originales se quedan en `data/batches/`. El programa no los mueve.
- [ ] Si un MP3 ya tenía `.srt`, muestra el anterior y el nuevo, y deja elegir con flechas.
- [ ] Pausa una vez para revisar el lote.
- [ ] Después de `Continuar`, muestra el menú de archivos extra una sola vez para todo el lote.
- [ ] Cada archivo se corta según su propio SRT: una línea o varias.
- [ ] El resultado queda dentro de `data/output_files/<nombre del lote>/`.
- [ ] Si el lote eran MP3 sueltos de `data/batches/`, el nombre del lote es `batches` y la salida es `data/output_files/batches/`.
- [ ] Si el lote era una carpeta, por ejemplo `data/batches/lesson/`, la salida es `data/output_files/lesson/`.
- [ ] Todos los MP3 cortados quedan juntos en esa carpeta. No hay una subcarpeta por cada audio.
- [ ] Un audio de varias líneas deja `<nombre>_Line_0001.mp3`, `<nombre>_Line_0002.mp3`, etc. en esa misma carpeta.
- [ ] Si pediste TSV, hay un solo archivo `<nombre del lote>_anki.tsv` con los textos de todos los MP3.
- [ ] Si pediste ZIP, hay un solo `<nombre del lote>_package.zip` con todos los MP3 y el TSV.
- [ ] Los resultados no quedan dentro de `data/batches/`.
- [ ] Al terminar, pregunta `¿Copio los cortes a Anki?`.
- [ ] Si no aceptas, los recortes se quedan en `data/output_files/<lote>/` y Anki no cambia.
- [ ] Si aceptas, pide el perfil, espera a que Anki esté cerrado y copia cada MP3 cortado.
- [ ] Un archivo de una línea se copia con el nombre original. Un archivo de varias líneas copia `Line_0001`, `Line_0002`, etc.

## Flujo 3. MP3 ya listo: `python3 edit_audio_anki.py --cut`

Este flujo no copia desde Anki. Si falta el `.srt`, lo genera con Whisper.

### Preparar

- [ ] El `.mp3` está suelto en `data/`, no dentro de una subcarpeta.
- [ ] Si hay `.srt`, está en UTF-8.
- [ ] `python3 edit_audio_anki.py --cut` abre el panel de corte.
- [ ] Si falta el `.srt`, lo genera con Whisper y sigue el corte.
- [ ] `python3 edit_audio_anki.py --cut episode.mp3` también genera el SRT si ese MP3 no lo tiene.
- [ ] Un archivo `nombre.generated.srt` o `.nombre.generated.srt` en `data/` no se toma como subtítulo de `--cut`.

### Menú de archivos extra

Ejecuta `--cut` sin flags.

- [ ] Ya no pide escribir `none`, `google`, `deepl`, `y` o `n`.
- [ ] Aparece el menú `TSV: oración original y [sound:archivo.mp3]`, `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]`, `ZIP: todo en un comprimido` y `Nada: solo los MP3 cortados`.
- [ ] Ninguna opción viene preseleccionada. No hay casillas ni ayuda de Espacio.
- [ ] Te mueves con las flechas y confirmas con Enter.
- [ ] Si eliges `Nada` y el SRT tiene una sola línea, queda `data/output_files/<nombre>.mp3` suelto. No pregunta traducción y no hay TSV ni ZIP ni carpeta padre.
- [ ] Si eliges `Nada` y el SRT tiene varias líneas, los MP3 quedan en `data/output_files/<nombre>/`.
- [ ] Si eliges `TSV: oración original y [sound:archivo.mp3]`, hay TSV, la columna de traducción queda vacía y no hay ZIP. Todo queda en `data/output_files/<nombre>/`.
- [ ] Si eliges `TSV + traducción`, pregunta Google o DeepL, crea el TSV y no crea ZIP. Todo queda en `data/output_files/<nombre>/`.
- [ ] Si eliges `ZIP: todo en un comprimido`, pregunta Google o DeepL, crea el TSV traducido y el ZIP lleva los MP3 y el TSV. Todo queda en `data/output_files/<nombre>/`.
- [ ] Si eliges DeepL y todavía no hay clave guardada, pide la clave oculta, salvo que ya exista `DEEPL_API_KEY`.
- [ ] Con una clave válida, DeepL traduce y no sale `module 'deepl' has no attribute 'Translator'`.
- [ ] Si vuelves a traducir con DeepL, no pide la clave otra vez.

### Flags que saltan la pregunta

- [ ] `python3 edit_audio_anki.py --cut --translator none --no-zip` no muestra el menú de archivos extra, crea el TSV y no crea el ZIP.
- [ ] `python3 edit_audio_anki.py --cut --translator google --zip` no muestra el menú de archivos extra, traduce y crea el ZIP.
- [ ] `python3 edit_audio_anki.py --cut --translator none` no pregunta la traducción. Si falta una de las dos flags, todavía puede aparecer el menú de archivos extra.

### Corte y margen

- [ ] El panel muestra `margen 0.15 s antes y 0.20 s después` si no pasaste flags.
- [ ] Si el SRT tiene una sola línea, el corte se llama igual que el MP3 original.
- [ ] Si el SRT tiene varias líneas, salen `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3`, etc.
- [ ] Con `--translator none --no-zip`, `--cut` crea el TSV, así que el resultado queda en `data/output_files/<nombre>/`.
- [ ] Un corte de varias líneas queda en `data/output_files/<nombre>/`, aunque no pidas TSV ni ZIP.
- [ ] Con `--start-padding 0.20 --end-padding 0.25`, el panel muestra ese margen.
- [ ] Al terminar el corte, pregunta si copiar el resultado a Anki o dejarlo en la carpeta de trabajo.
- [ ] Si no aceptas, Anki no cambia.
- [ ] Si aceptas, pide el perfil, espera a que Anki esté cerrado y copia el MP3 o los `Line_0001`.
- [ ] Si el nombre no existe, lo copia como archivo nuevo. Si existe, el actual pasa a `nombre_old.mp3`.
- [ ] Si `nombre_old.mp3` ya existe, avisa y deja elegir entre reemplazar o hacerlo a mano.

### Varios archivos en `--cut`

- [ ] Con un solo `.mp3` y un solo `.srt`, los usa aunque los nombres no coincidan.
- [ ] Con varios, empareja por el mismo nombre y procesa todas las parejas.
- [ ] Si un MP3 no tiene SRT con el mismo nombre, genera ese SRT y sigue.

## Flujo 4. Lote desde scan-deck-silence: `python3 edit_audio_anki.py --from-scan`

Este flujo recorta los MP3 marcados de un deck. No modifica `scan-deck-silence`.

### Arranque

- [ ] El entorno activo es el de `edit-audio-anki`.
- [ ] `python3 edit_audio_anki.py --from-scan` lista las carpetas de scan y deja elegir una con flechas.
- [ ] Si pasas la ruta, va entre comillas cuando el nombre lleva `|`.
- [ ] La carpeta válida es la del deck, con `scan-report.json` y los MP3 copiados. `data/Ghost/` no sirve.

### Corte del lote

- [ ] Copia los MP3 a `data/scan-batches/<perfil>/<deck>/`.
- [ ] Genera el SRT de trabajo con Whisper. Una pausa interna de 0,45 s o más deja varias líneas.
- [ ] Si un MP3 ya tenía SRT, muestra el anterior y el nuevo, y deja elegir con flechas.
- [ ] Un clip de una frase no muestra el aviso de varias frases y conserva el nombre original.
- [ ] Si un clip parece tener varias frases, avisa, pide escuchar el audio original y pregunta con flechas.
- [ ] `Dejarlo con el nombre original` deja un solo MP3 con el nombre original.
- [ ] `Partirlo en Line_0001, Line_0002, etc.` deja los archivos numerados.
- [ ] Después de los SRT, muestra el menú `TSV: oración original y [sound:archivo.mp3]`, `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]`, `ZIP: todo en un comprimido` y `Nada: solo los MP3 cortados` una vez para la tanda. Se elige con flechas y Enter.
- [ ] Sin flags, el margen es 0,15 s antes y 0,20 s después.
- [ ] Con `--from-scan --start-padding 0.20 --end-padding 0.25`, usa ese margen.
- [ ] Todos los MP3 cortados quedan juntos en `output/`, sin una carpeta por audio.
- [ ] Si partes un clip, sus cortes quedan sueltos como `<nombre>_Line_0001.mp3`, `<nombre>_Line_0002.mp3`, etc.
- [ ] Si pediste TSV, hay un solo archivo `<nombre de la carpeta del deck>_anki.tsv` con los textos de todos los MP3.
- [ ] Si pediste ZIP, hay un solo `<nombre de la carpeta del deck>_package.zip`.
- [ ] Tras el corte, el menú ofrece `La tanda quedó bien`, `Corregir un archivo` y `Parar y guardar`.
- [ ] `Corregir un archivo` deja corregir el SRT y repetir solo ese corte.
- [ ] `Parar y guardar` no cambia Anki. Al volver a entrar, ofrece `Retomar donde se dejó`.

### Copiar la tanda

- [ ] Si la tanda quedó bien, pregunta si copiar los cortes a Anki o dejarlos en la carpeta de trabajo.
- [ ] Si aceptas y Anki está abierto, pide `Ya cerré Anki` o `Salir`, y no copia hasta que Anki esté cerrado.
- [ ] Si el nombre ya existe, el original pasa a `nombre_old.mp3` y el recorte queda con el nombre original.
- [ ] Si el nombre no existe, el recorte se copia como archivo nuevo.
- [ ] Si partiste un clip, se copian `Line_0001`, `Line_0002`, etc. con ese nombre.
- [ ] Si ya existe `nombre_old.mp3`, avisa y pregunta si se reemplaza o se deja para hacerlo a mano.
- [ ] Si eliges dejarlo, ese recorte se queda en la carpeta de trabajo.
- [ ] Si no aceptas, Anki no cambia.
- [ ] Después de copiar, los recortes de trabajo siguen en la carpeta del lote.

## Pruebas comunes

- [ ] `python3 edit_audio_anki.py --help` muestra `--start-padding` por defecto `0.15` y `--end-padding` por defecto `0.20`.
- [ ] Un margen negativo se rechaza al empezar, también en `python3 edit_audio_anki.py --start-padding -1`.
- [ ] Sin `.venv` activo, o con el entorno de `scan-deck-silence`, faltan paquetes.
- [ ] `deactivate` apaga el entorno de esta terminal.

## README

- [ ] `## 1. Instalar` dice que primero hay que clonar `git@github.com:aleroses/notes.git`.
- [ ] El flujo de un audio de Anki no incluye `Ya está en data` en sus pasos.
- [ ] El gráfico de ese flujo pregunta si copiar a `collection.media/`.
- [ ] El flujo de `data/` y `data/batches/` está separado del flujo de Anki.
- [ ] `--cut` dice que el SRT es opcional y que al final pregunta si copiar a Anki.
- [ ] El lote de scan documenta el aviso de varias frases y la copia a `collection.media/`.
- [ ] El margen por defecto del README es 0,15 s antes y 0,20 s después.
- [ ] Ya no aparecen los menús `Corto` / `Largo` ni `Silencio` / `Whisper` como uso actual.

## Después de cada etapa

Cuando se implemente una etapa nueva, añade aquí sus pruebas y marca las de la etapa anterior solo si siguen valiendo.

| Etapa | Qué hay que volver a probar |
| --- | --- |
| 1 | Margen 0,15 / 0,20 y menú de archivos extra de `--cut` |
| 2 | Whisper siempre, SRT de trabajo, una línea o varias |
| 3 | Un solo MP3 suelto, o carpeta si hay TSV, ZIP o varios archivos |
| 4 | Un archivo desde `data/`, lotes desde `data/batches/`, y `--cut` sin SRT obligatorio |
| 5 | Copiar a Anki, o no, en todos los cortes |
| 6 | Lote de scan: SRT de trabajo, menú de archivos extra, aviso de varias frases y copia a Anki |
| 7 | README: clonar, flujos separados y comportamiento nuevo |
