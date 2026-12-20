# Etapa 2: recortar el audio corto y poder regenerarlo

Esta etapa sigue después de la pausa de la etapa 1. Si el audio es corto, lo recorta y deja un MP3 con el nombre original. La copia de vuelta a Anki está en [STAGE-3.md](STAGE-3.md). El corte del audio largo llega en la etapa 4.

La guía de uso, con los pasos uno por uno, está en [USAGE-stage-2.md](USAGE-stage-2.md).

## Qué puedes hacer

1. Completar la etapa 1: origen, copia, SRT y pausa.
2. Al continuar, el programa recuerda si el audio era corto o largo. No vuelve a preguntarlo.
3. Si es corto, recorta con los tiempos del SRT y un margen de 0,10 s antes y 0,10 s después.
4. Deja un solo MP3 con el nombre original, dentro de `output_files/<nombre>/`.
5. Escuchas el recorte.
6. Si quedó bien, el programa sigue abierto. Si el audio vino de Anki, la devolución está en la etapa 3.
7. Si no quedó bien, corriges el SRT y eliges repetir solo el corte. El programa no se cierra.
8. Si el audio es largo, avisa que ese corte llega en la etapa 4 y termina.

## Qué queda para las etapas siguientes

- Copiar el archivo de vuelta a `collection.media`: etapa 3.
- Cortar el audio largo por líneas: etapa 4.
- En audio corto no se pregunta traducción ni ZIP. Esta etapa solo deja el MP3.

Si ya tienes un MP3 y un SRT hechos a mano, el corte por líneas se conserva con `--cut`.

## Archivos de código

| Archivo | Para qué |
| --- | --- |
| `cut_audio.py` | Leer el SRT, aplicar el margen y recortar el audio corto |
| `translate_audios.py` | Después de la pausa, recortar o avisar si el audio es largo |
| `terminal_ui.py` | Mostrar el recorte, preguntar si quedó bien y repetir solo el corte |

`translate_text.py` y `anki_export.py` no entran en esta etapa, porque el audio corto no pide traducción ni ZIP.

## Cómo se recorta

- El inicio sale de la primera línea del SRT.
- El final sale de la última línea del SRT.
- El margen es 0,10 s antes y 0,10 s después, sin salirse del audio.
- El MP3 de salida se llama igual que el de `raw_data/`.
- El original de `raw_data/` no se borra.
- Si repites el corte, se reemplaza solo `output_files/<nombre>/`.

## Instalación

Esta etapa no pide paquetes nuevos. Usa ffmpeg y el mismo `.venv` de la etapa 1.

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
```

## Cómo probarla

1. Activa el entorno.
2. Ejecuta `python3 translate_audios.py`.
3. Elige un audio corto de Anki, genera el SRT y continúa después de la pausa.
4. Comprueba que aparece `output_files/<nombre>/<nombre original>.mp3`.
5. Escucha el recorte: el habla tiene que empezar enseguida.
6. Comprueba que el MP3 original sigue en `raw_data/`.
7. Elige que el corte no quedó bien, corrige el SRT y repite solo el corte.
8. Cuando quede bien, si el audio vino de Anki, comprueba que pregunta si lo devuelves.
9. Repite con un audio largo y comprueba que avisa que el corte llega en la etapa 4.

En la prueba del 2026-12-20, `No Big Deal` copió el MP3 de Anki, generó el SRT `00:00:00,630 --> 00:00:02,233` con Whisper, recortó el audio y terminó en `Listo para la etapa 3`. El original quedó en `raw_data/` y el recorte en `output_files/5 - It’s No Big Deal. No Sweat/`.

## Criterio para darla por buena

- El MP3 de salida se llama igual que el de Anki.
- Al reproducirlo, el habla empieza enseguida.
- El original de `raw_data/` no se borra.
- Después de la pausa no se vuelve a preguntar si el audio es corto o largo.
- Si el corte no queda bien, el programa sigue abierto: corrijo el SRT, repito solo el corte y vuelvo a escuchar.
- El corte queda en `cut_audio.py`.
- Queda `docs/USAGE-stage-2.md` con los pasos uno por uno.
