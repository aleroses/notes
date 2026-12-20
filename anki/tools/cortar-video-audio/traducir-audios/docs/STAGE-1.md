# Etapa 1: elegir, copiar, generar el SRT y pausar

Esta etapa todavía no corta el audio y no devuelve nada a Anki. Primero lee este plan. El código se escribe cuando lo apruebes.

## Qué vas a poder hacer

1. Ejecutar el programa.
2. Elegir con las flechas y Enter si el audio viene de Anki.
3. Si viene de Anki, elegir el perfil con las flechas.
4. Escribir el nombre del MP3. Si no aparece, escribirlo otra vez.
5. El programa copia el MP3 a `raw_data/`.
6. Elegir si el audio es corto o largo. Esa pregunta sale una sola vez.
7. Si es corto, elegir si el SRT sale del silencio o de Whisper.
8. Si es largo, el SRT sale de Whisper.
9. Revisar el MP3 y el SRT.
10. Volver a la terminal, elegir continuar y ver que el programa reconoce los archivos.

## Qué no hace todavía

- No recorta el silencio.
- No cambia el nombre del audio cortado.
- No copia nada de vuelta a `collection.media`.
- El corte de la etapa 2 llega después.

Si ya tienes un MP3 y un SRT hechos a mano, el corte actual se conserva hasta la etapa 2.

## Archivos de código

Todos con nombre en inglés:

| Archivo | Para qué |
| --- | --- |
| `translate_audios.py` | Arranque. Sustituye a `traducir_audios.py` |
| `terminal_ui.py` | Menús con flechas, nombre del archivo y pausa |
| `anki_media.py` | Perfiles, búsqueda y copia a `raw_data/` |
| `make_srt.py` | SRT por silencio o por Whisper |

`README.md` y este plan se quedan en español. Este plan está en `docs/STAGE-1.md`.

## Cómo se genera el SRT

- Audio corto y modo silencio: ffmpeg detecta el primer sonido útil y escribe un SRT de una línea. No hay transcripción.
- Audio corto y modo Whisper: Whisper saca el texto y los tiempos.
- Audio largo: Whisper saca el texto y los tiempos de cada línea.

Whisper local previsto: `faster-whisper`, modelo pequeño, en CPU. La primera vez descarga el modelo y hace falta internet.

## Qué tienes que instalar tú

Yo no instalo nada. En esta máquina ya está ffmpeg 6.1.1. En el `.venv` todavía no están `questionary` ni `faster-whisper`.

Cuando apruebes esta etapa, y antes de probar Whisper o los menús, ejecuta tú:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
python3 -m pip install questionary faster-whisper
```

`questionary` es para elegir con las flechas y Enter. `faster-whisper` es para transcribir.

Fuentes:

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper), consultado 2026-12-20. Instalación: `pip install faster-whisper`.
- [Questionary: select](https://questionary.readthedocs.io/en/stable/pages/types.html), consultado 2026-12-20. El menú usa flechas y Enter.
- [FFmpeg silencedetect](https://www.ffmpeg.org/ffmpeg-filters.html#silencedetect), consultado 2026-12-20.

## Cómo probarla

1. Activa el entorno.
2. Ejecuta `python3 translate_audios.py`.
3. Elige que el audio viene de Anki.
4. Elige el perfil `Ghost`.
5. Escribe un nombre que no exista y comprueba que te lo pide otra vez.
6. Escribe el nombre real del MP3.
7. Comprueba que el MP3 aparece en `raw_data/`.
8. Elige audio corto y SRT por silencio. Revisa el SRT.
9. Repite con Whisper si quieres ver el texto.
10. En la pausa, corrige el SRT si hace falta, continúa y comprueba que el programa sigue abierto y reconoce los archivos.

## Criterio para darla por buena

- Los menús se eligen con flechas y Enter.
- Si el nombre está mal, puedo escribirlo otra vez.
- El MP3 de Anki llega a `raw_data/` sin copiarlo a mano.
- El SRT se crea y se puede editar.
- El programa se pausa y, al continuar, reconoce el MP3 y el SRT.
- No se corta ni se copia nada de vuelta a Anki.
- Al terminar queda `docs/USAGE-stage-1.md` con los pasos uno por uno.
