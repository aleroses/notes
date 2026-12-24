# Pruebas de edit-audio-anki

Esta guía sirve para probar el programa sin olvidar ningún flujo. El uso diario sigue en `README.md`. El plan de cambios está en [PLAN-return-select-whisper.md](PLAN-return-select-whisper.md).

Marca cada prueba cuando la hagas. Si una falla, anota el flujo, el comando y lo que viste.

## Antes de probar

1. Cierra Anki si vas a copiar o devolver audio.
2. Entra a la carpeta del programa y activa el entorno:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

3. El prompt tiene que mostrar `edit-audio-anki`. Si muestra `scan-deck-silence`, ejecuta `deactivate` y activa este entorno.
4. Ten a mano:
   - un MP3 corto de Anki, de una frase
   - un MP3 más largo, con más de una frase, si vas a probar el corte por líneas
   - un `.mp3` y un `.srt` sueltos en `data/`, para `--cut`
   - una carpeta de `scan-deck-silence` con `scan-report.json` y MP3 copiados, para `--from-scan`

Los menús se usan con flechas y Enter. En las casillas de `--cut`, Espacio marca o desmarca y Enter confirma.

## Qué cambió en la etapa 1

Estas pruebas cubren solo lo que ya está hecho:

- Sin flags, el margen por defecto es 0,15 s al inicio y 0,20 s al final.
- `--cut` pregunta TSV, traducción y ZIP con casillas.
- Marcar `Traducción en TSV` también crea el TSV.
- Si marcas `ZIP` sin `TSV`, el ZIP lleva solo los MP3.
- `--translator`, `--zip` y `--no-zip` siguen saltándose esa pregunta.
- `--cut` sigue cortando por líneas: aunque el SRT tenga una sola línea, sale `nombre_Line_0001.mp3`.

Todavía no cambian, y no hay que exigirlos ahora:

- la pregunta de corto o largo
- la pregunta de silencio o Whisper
- el SRT obligatorio en `--cut`
- la salida sin carpeta padre
- `data/batches/`
- la copia a Anki en todos los flujos

## Flujo 1. Un audio: `python3 translate_audios.py`

Este flujo copia o lee un MP3, genera el SRT, pausa, recorta el corto o parte el largo, y solo pregunta si devolver a Anki cuando el corto vino de Anki.

### Arranque

- [ ] `python3 translate_audios.py` abre el panel y pregunta `¿De dónde viene el audio?` con flechas.
- [ ] `Anki` pide perfil, si hay más de uno, y luego el nombre o una parte del nombre.
- [ ] `Ya está en data` pide el nombre y usa el MP3 suelto de `data/`.
- [ ] Si el nombre no existe, avisa y deja escribir otra vez.
- [ ] Si hay varias coincidencias, deja elegir el archivo con flechas.

### Corto o largo, y el SRT

- [ ] Pregunta `¿Qué tipo de audio es?` con `Corto: limpiar el inicio` y `Largo: cortar por líneas`.
- [ ] En corto, pregunta `¿Cómo genero el SRT?` con `Silencio: solo marcar el habla` y `Whisper: texto y tiempos`.
- [ ] En largo, no pregunta silencio o Whisper. El SRT sale de Whisper.
- [ ] En la pausa se pueden abrir `data/<nombre>.mp3` y `data/<nombre>.srt`.
- [ ] `Volver a mostrar el SRT` vuelve a imprimir el SRT.
- [ ] `Continuar` sigue al corte.

### Margen de la etapa 1

- [ ] Sin flags, el panel o el resultado usan 0,15 s antes y 0,20 s después.
- [ ] El `.srt` de la pausa sigue mostrando los tiempos del habla, no el margen.
- [ ] Con `python3 translate_audios.py --start-padding 0.20 --end-padding 0.25`, el corte usa esos valores.
- [ ] Si el SRT dice `00:00:01,447 --> 00:00:03,868`, sin flags el corte va de 1,297 s a 4,068 s, salvo que el archivo empiece o acabe antes.

### Audio corto

- [ ] Tras `Continuar`, deja un MP3 con el nombre original en `data/output_files/<nombre>/`.
- [ ] Pregunta `¿El corte quedó bien?`.
- [ ] Si el corte quedó mal, corriges el SRT, eliges `Repetir solo el corte` y el MP3 nuevo usa los tiempos corregidos.
- [ ] Si el corto vino de Anki y el corte quedó bien, pregunta si devolverlo a Anki.
- [ ] Si aceptas devolverlo, cierra Anki antes. En `collection.media/` quedan `nombre.mp3` y `nombre_old.mp3`.
- [ ] Si no aceptas, el recorte se queda en `data/output_files/` y Anki no cambia.
- [ ] Si el corto ya estaba en `data/`, no pregunta si devolverlo a Anki. Eso todavía es el comportamiento actual.

### Audio largo

- [ ] Tras la pausa, pregunta traducción y ZIP con flechas.
- [ ] Deja `nombre_Line_0001.mp3`, el TSV y, si lo pediste, el ZIP, dentro de `data/output_files/<nombre>/`.
- [ ] No pregunta si devolverlo a Anki. Eso todavía es el comportamiento actual.
- [ ] Si el corte quedó mal, repite solo el corte y no vuelve a preguntar traducción ni ZIP.

## Flujo 2. MP3 y SRT ya listos: `python3 translate_audios.py --cut`

Este flujo no copia desde Anki y no genera el SRT. Hoy sigue exigiendo el `.srt`.

### Preparar

- [ ] El `.mp3` y el `.srt` están sueltos en `data/`, no dentro de una subcarpeta.
- [ ] El SRT está en UTF-8.
- [ ] `python3 translate_audios.py --cut` abre el panel de corte.

### Casillas de la etapa 1

Ejecuta `--cut` sin flags.

- [ ] Ya no pide escribir `none`, `google`, `deepl`, `y` o `n`.
- [ ] Aparece el menú de casillas `TSV`, `Traducción en TSV` y `ZIP`.
- [ ] Las tres casillas vienen marcadas.
- [ ] Espacio desmarca. Enter confirma.
- [ ] Si dejas `Traducción en TSV` marcada, pregunta Google o DeepL con flechas.
- [ ] Si marcas `Traducción en TSV` y desmarcas `TSV`, igual se crea el TSV.
- [ ] Si desmarcas las tres, quedan solo los MP3 cortados. No hay TSV ni ZIP.
- [ ] Si marcas solo `TSV`, hay TSV, la columna en español queda vacía y no hay ZIP.
- [ ] Si marcas solo `ZIP`, hay ZIP con los MP3 y no hay TSV.
- [ ] Si marcas `TSV` y `ZIP`, el ZIP lleva los MP3 y el TSV.
- [ ] Si eliges DeepL, pide la clave oculta, salvo que ya exista `DEEPL_API_KEY`.

### Flags que saltan la pregunta

- [ ] `python3 translate_audios.py --cut --translator none --no-zip` no muestra las casillas, crea el TSV y no crea el ZIP.
- [ ] `python3 translate_audios.py --cut --translator google --zip` no muestra las casillas, traduce y crea el ZIP.
- [ ] `python3 translate_audios.py --cut --translator none` no pregunta la traducción, pero sí deja elegir el ZIP. En esta etapa, si falta una de las dos flags, todavía puede aparecer el menú de casillas.

### Corte y margen

- [ ] El panel muestra `margen 0.15 s antes y 0.20 s después` si no pasaste flags.
- [ ] Cada línea del SRT deja un MP3 `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3`, etc.
- [ ] Aunque el SRT tenga una sola línea, el archivo se llama `nombre_Line_0001.mp3`. Eso todavía no cambia.
- [ ] El resultado sigue dentro de `data/output_files/<nombre>/`.
- [ ] Con `--start-padding 0.20 --end-padding 0.25`, el panel muestra ese margen.
- [ ] `--cut` todavía no pregunta si copiar el resultado a Anki.

### Varios archivos, como está hoy

- [ ] Con un solo `.mp3` y un solo `.srt`, los usa aunque los nombres no coincidan.
- [ ] Con varios, empareja por el mismo nombre y procesa todas las parejas.
- [ ] Si un MP3 no tiene SRT con el mismo nombre, avisa y no corta.

## Flujo 3. Lote desde scan-deck-silence: `python3 translate_audios.py --from-scan`

Este flujo recorta los MP3 marcados de un deck. No modifica `scan-deck-silence`.

### Arranque

- [ ] El entorno activo es el de `edit-audio-anki`.
- [ ] `python3 translate_audios.py --from-scan` lista las carpetas de scan y deja elegir una con flechas.
- [ ] Si pasas la ruta, va entre comillas cuando el nombre lleva `|`.
- [ ] La carpeta válida es la del deck, con `scan-report.json` y los MP3 copiados. `data/Ghost/` no sirve.

### Corte del lote

- [ ] Copia los MP3 a `data/scan-batches/<perfil>/<deck>/`.
- [ ] Genera los SRT que falten con Whisper.
- [ ] Recorta cada MP3 como un solo archivo con el nombre original.
- [ ] Sin flags, el margen es 0,15 s antes y 0,20 s después.
- [ ] Con `--from-scan --start-padding 0.20 --end-padding 0.25`, usa ese margen.
- [ ] El recorte queda en `output/<nombre>/<nombre>.mp3`.
- [ ] Tras el corte, el menú ofrece `La tanda quedó bien`, `Corregir un archivo` y `Parar y guardar`.
- [ ] `Corregir un archivo` deja corregir el SRT y repetir solo ese corte.
- [ ] `Parar y guardar` no cambia Anki. Al volver a entrar, ofrece `Retomar donde se dejó`.

### Devolver la tanda

- [ ] Si la tanda quedó bien, pregunta si devolverla a Anki o dejarla en la carpeta de trabajo.
- [ ] Si aceptas y Anki está abierto, pide `Ya cerré Anki` o `Salir`.
- [ ] Si aceptas, cada original pasa a `nombre_old.mp3` y el recorte queda con el nombre original.
- [ ] Si ya existe `nombre_old.mp3`, no lo pisa y ese recorte se queda en la carpeta de trabajo.
- [ ] Si no aceptas, Anki no cambia.

## Pruebas comunes

- [ ] `python3 translate_audios.py --help` muestra `--start-padding` por defecto `0.15` y `--end-padding` por defecto `0.20`.
- [ ] Un margen negativo se rechaza.
- [ ] Sin `.venv` activo, o con el entorno de `scan-deck-silence`, faltan paquetes.
- [ ] `deactivate` apaga el entorno de esta terminal.

## Después de cada etapa

Cuando se implemente una etapa nueva, añade aquí sus pruebas y marca las de la etapa anterior solo si siguen valiendo.

| Etapa | Qué hay que volver a probar |
| --- | --- |
| 1 | Margen 0,15 / 0,20 y casillas de `--cut` |
| 2 | Whisper siempre, SRT de trabajo, una línea o varias |
| 3 | Un solo MP3 suelto, o carpeta si hay TSV, ZIP o varios archivos |
| 4 | Un archivo desde `data/` y lotes desde `data/batches/` |
| 5 | Copiar a Anki, o no, en todos los cortes |
| 6 | Lote de scan con las reglas nuevas |
| 7 | README: clonar, flujos separados y comportamiento nuevo |
