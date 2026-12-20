# Etapa 1: elegir, copiar, generar el SRT y pausar

Esta etapa copia el audio, crea el SRT y se pausa para revisar. El recorte del audio corto está en [STAGE-2.md](STAGE-2.md). La copia de vuelta a Anki está en [STAGE-3.md](STAGE-3.md). El corte del audio largo está en [STAGE-4.md](STAGE-4.md).

La guía de uso, con los pasos uno por uno, está en [USAGE-stage-1.md](USAGE-stage-1.md).

## Qué puedes hacer

1. Ejecutar el programa.
2. Elegir con las flechas y Enter si el audio viene de Anki.
3. Si viene de Anki, elegir el perfil con las flechas.
4. Escribir el nombre del MP3 o una parte. Si hay varias coincidencias, elegir una con las flechas. Si no aparece, escribir otra vez.
5. El programa copia el MP3 a `raw_data/`.
6. Elegir si el audio es corto o largo. Esa pregunta sale una sola vez.
7. Si es corto, elegir si el SRT sale del silencio o de Whisper.
8. Si es largo, el SRT sale de Whisper.
9. Revisar el MP3 y el SRT.
10. Volver a la terminal, elegir continuar y ver que el programa reconoce los archivos.

## Qué queda para las etapas siguientes

- Recortar el audio corto: etapa 2.
- Copiar el archivo de vuelta a `collection.media`: etapa 3.
- Cortar el audio largo por líneas: etapa 4.

Si ya tienes un MP3 y un SRT hechos a mano, el corte actual se conserva con `--cut`.

## Archivos de código

Todos con nombre en inglés:

| Archivo | Para qué |
| --- | --- |
| `translate_audios.py` | Arranque. Sin flags recorre el flujo completo. Esta etapa describe la primera parte: elegir, copiar, crear el SRT y pausar |
| `terminal_ui.py` | Menús con flechas, nombre del archivo, paneles y pausa |
| `anki_media.py` | Perfiles, búsqueda y copia a `raw_data/` |
| `make_srt.py` | SRT por silencio o por Whisper |
| `traducir_audios.py` | Atajo de compatibilidad: llama a `translate_audios.py` |

`README.md` y este plan se quedan en español. Este plan está en `docs/STAGE-1.md`.

## Cómo se genera el SRT

- Audio corto y modo silencio: ffmpeg detecta el habla y escribe un SRT de una línea. El texto es el nombre del MP3.
- Audio corto y modo Whisper: Whisper saca el texto. ffmpeg marca el inicio y el final del habla. El SRT queda en una sola línea.
- Audio largo: Whisper saca el texto y separa las líneas. El inicio de la primera línea y el final de la última se alinean con el habla detectada. Los tiempos entre líneas siguen saliendo de Whisper.

La detección de silencio usa ffmpeg `silencedetect` con ruido `-40dB` y duración `0.30`.

Whisper local: `faster-whisper`, modelo `small`, en CPU. Corre en tu máquina. La primera vez descarga el modelo y hace falta internet. Un aviso de Hugging Face sobre peticiones sin autenticar se refiere a esa descarga. `HF_TOKEN` es opcional.

Si Whisper no saca texto, el SRT usa el nombre del MP3 entre los tiempos de habla.

## Instalación

ffmpeg 6.1.1 ya está en esta máquina. Los paquetes de la etapa 1 van en `requirements.txt`: `questionary`, `faster-whisper` y `av<19`.

Si todavía no están instalados:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

`questionary` es para elegir con las flechas y Enter. `faster-whisper` es para transcribir. `av<19` hace falta porque `faster-whisper` 1.2.1 no abre el audio con PyAV 19.

Fuentes:

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper), consultado 2026-12-20. Instalación: `pip install faster-whisper`.
- [Questionary: select](https://questionary.readthedocs.io/en/stable/pages/types.html), consultado 2026-12-20. El menú usa flechas y Enter.
- [FFmpeg silencedetect](https://www.ffmpeg.org/ffmpeg-filters.html#silencedetect), consultado 2026-12-20.
- [PyAV 19.0.0](https://github.com/PyAV-Org/PyAV/releases/tag/v19.0.0), consultado 2026-12-20. PyAV 19 quitó el argumento `metadata_errors` de `av.open`.
- [faster-whisper issue 1589](https://github.com/SYSTRAN/faster-whisper/issues/1589), consultado 2026-12-20. Con PyAV 19, `faster-whisper` 1.2.1 falla al abrir el audio. El arreglo temporal es `av<19`.
- [Hugging Face Hub rate limits](https://huggingface.co/docs/hub/rate-limits), consultado 2026-12-20. Las peticiones sin token tienen un límite más bajo. El token es opcional.
- [Hugging Face Hub quick start](https://huggingface.co/docs/huggingface_hub/quick-start), consultado 2026-12-20. Un modelo público se puede descargar sin token.

## Cómo probarla

1. Activa el entorno.
2. Ejecuta `python3 translate_audios.py`.
3. Elige que el audio viene de Anki.
4. Elige el perfil `Ghost`.
5. Escribe un nombre que no exista y comprueba que te lo pide otra vez.
6. Escribe una parte del nombre real del MP3, por ejemplo `No Big Deal`.
7. Comprueba que el MP3 aparece en `raw_data/`.
8. Elige audio corto y SRT por silencio. Revisa que el SRT marca el inicio y el final del habla, y que el texto es el nombre del archivo.
9. Repite con Whisper. Revisa que el texto es la transcripción y que los tiempos coinciden con el habla, no con `00:00:00,000` si el audio empieza en silencio.
10. En la pausa, corrige el SRT si hace falta y continúa. El programa sigue con el recorte corto o con el corte largo.

## Criterio para darla por buena

- Los menús se eligen con flechas y Enter.
- Si el nombre está mal, puedo escribirlo otra vez.
- El MP3 de Anki llega a `raw_data/` sin copiarlo a mano.
- El SRT se crea y se puede editar.
- En modo Whisper, el SRT trae el texto y los tiempos del habla.
- El programa se pausa y, al continuar, sigue con el recorte corto o con el corte largo.
- La copia de vuelta a Anki queda para la etapa 3.
- Queda `docs/USAGE-stage-1.md` con los pasos uno por uno.
