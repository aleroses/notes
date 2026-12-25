# Uso del recorte por lotes

`python3 edit_audio_anki.py --from-scan` recorta el silencio de inicio y de fin de todos los MP3 que `scan-deck-silence` marcó en un deck. El flujo de un solo audio no cambia: sigue siendo `python3 edit_audio_anki.py`.

El plan de este flujo está en [SCAN-BATCH.md](SCAN-BATCH.md). La guía general de la carpeta es `README.md`.

## Qué hace

1. Lee la carpeta de resultados de `scan-deck-silence`.
2. Copia los MP3 marcados a `data/scan-batches/<perfil>/<deck>/`. No escribe nada en `scan-deck-silence`.
3. Genera un SRT con Whisper para cada MP3.
4. Recorta cada archivo como audio corto: un MP3 con el nombre original, sin el silencio de inicio y de fin.
5. Te deja escuchar la tanda. Si uno quedó mal, corriges su SRT y recortas solo ese.
6. Cuando confirmas, devuelve cada recorte a Anki: el original pasa a `nombre_old.mp3` y el recorte queda con el nombre original.

Guarda el avance. Puedes parar y retomar otro día.

## Qué no hace

- No modifica `scan-deck-silence`.
- No cambia `python3 edit_audio_anki.py` ni `--cut`.
- Si un clip parece tener varias frases, pregunta si deja el nombre original o lo parte en `Line_0001`.
- No pisa un `nombre_old.mp3` que ya exista.

## Qué tienes que tener listo

- El entorno de Python de **esta** carpeta, `edit-audio-anki/.venv`. No uses el `.venv` de `scan-deck-silence`.
- ffmpeg y ffprobe.
- Los paquetes de `requirements.txt`.
- Anki cerrado, sobre todo antes de devolver los audios.
- La carpeta del **deck**, no la del perfil. Tiene que tener `scan-report.json` y los MP3 ya copiados.

Si todavía no instalaste los paquetes:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Pasos

1. Cierra Anki.
2. Comprueba que `scan-deck-silence` ya copió los MP3 marcados. Un ejemplo es la carpeta del deck:

```text
/home/ghost/Documents/notes/anki/tools/scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription/
```

`data/Ghost/` no sirve: `scan-report.json` está dentro de la carpeta del deck.

3. Entra a `edit-audio-anki` y activa el entorno:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

El prompt tiene que mostrar `edit-audio-anki`. Si muestra `scan-deck-silence`, estás en el otro entorno.

4. Ejecuta el lote. Lo más simple es no escribir la ruta y elegir la carpeta con las flechas:

```bash
python3 edit_audio_anki.py --from-scan
```

Si pasas la carpeta, ponla entre comillas. El nombre lleva `|`, y zsh lo toma como tubería si no hay comillas:

```bash
python3 edit_audio_anki.py --from-scan '../scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription'
```

5. Si esa tanda ya tenía avance, elige `Retomar donde se dejó` o `Empezar de nuevo`. Empezar de nuevo borra solo la carpeta de trabajo de ese deck. No toca Anki ni `scan-deck-silence`.
6. Espera a que genere los SRT y recorte todos los MP3. Whisper tarda. El avance se guarda archivo por archivo.
7. Abre `output/` y escucha los recortes. Los MP3 están juntos y, si pediste TSV, hay un solo archivo para revisar la tanda. Los originales de Anki siguen igual hasta que confirmes la devolución.
8. Si uno quedó mal, elige `Corregir un archivo`, escribe el nombre o una parte, corrige el SRT, guarda y pide recortar solo ese.
9. Cuando la tanda esté bien, elige `La tanda quedó bien`.
10. Cierra Anki si sigue abierto. Confirma la devolución.
11. Cada original de `collection.media` pasa a `nombre_old.mp3`. El recorte queda con el nombre original.

## Dónde quedan los archivos

```text
edit-audio-anki/data/scan-batches/Ghost/Refold-English-1k-English-|-Transcription/
├── batch-progress.json
├── nombre.mp3
├── nombre.srt
└── output/
    ├── nombre.mp3
    ├── otro.mp3
    └── Refold-English-1k-English-|-Transcription_anki.tsv
```

Todos los MP3 cortados van juntos en `output/`. No hay una carpeta por audio. Si pediste TSV, ese único archivo tiene los textos de toda la tanda.

Los nombres de carpeta cambian espacios y `::` por `-`, igual que en `scan-deck-silence`. El perfil y el deck reales salen de `scan-report.json`.

## Cómo retomar

1. Cierra Anki.
2. Activa el entorno y ejecuta otra vez `--from-scan` con la misma carpeta.
3. Elige `Retomar donde se dejó`.
4. Los SRT y recortes ya hechos no se repiten.

## Si algo falla

- **Sale `zsh: command not found: -Transcription`:** la ruta no iba entre comillas. Usa `--from-scan` sin ruta, o pon la carpeta entre comillas.
- **Sale `Faltan paquetes de Python: pysrt`:** activaste el entorno de `scan-deck-silence`. Activa `edit-audio-anki/.venv`.
- **La carpeta no tiene `scan-report.json`:** pasaste la carpeta del perfil, como `data/Ghost/`. Entra a la carpeta del deck, o usa `--from-scan` sin ruta.
- **Faltan MP3 copiados:** vuelve a `scan-deck-silence` y copia los marcados. Este flujo no copia desde Anki.
- **Un marcado no está en la carpeta del scan:** queda anotado y el resto sigue.
- **El recorte deja silencio o corta el habla:** corrige el SRT y recorta solo ese archivo.
- **Ya existe `nombre_old.mp3`:** ese archivo no se pisa. El recorte se queda en la carpeta de trabajo.
- **Anki está abierto al devolver:** ciérralo y confirma.
- **Quieres repetir toda la tanda:** elige `Empezar de nuevo`. Eso no borra los audios de Anki.
