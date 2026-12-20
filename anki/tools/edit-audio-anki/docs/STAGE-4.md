# Etapa 4: cortar el audio largo por líneas

Esta etapa sigue cuando al inicio elegiste audio largo. Después de la pausa, el programa lo recuerda, corta un MP3 por cada línea del SRT y escribe el TSV. El resultado se queda en `data/output_files/`. El flujo completo está en [STAGE-5.md](STAGE-5.md).

El audio corto y el audio largo no dejan el mismo resultado. Si al inicio elegiste corto, sale un solo MP3 con el nombre original y, si vino de Anki, puedes devolverlo. Si elegiste largo, salen `nombre_Line_0001.mp3`, el TSV y, si lo pediste, el ZIP. Ese corte largo no vuelve a Anki.

La guía de uso, con los pasos uno por uno, está en [USAGE-stage-4.md](USAGE-stage-4.md).

## Qué puedes hacer

1. Completar la etapa 1 con un audio largo: origen, copia, SRT de Whisper y pausa.
2. Al continuar, el programa recuerda que el audio es largo. No vuelve a preguntarlo.
3. Elegir la traducción con las flechas: ninguna, Google o DeepL.
4. Elegir con las flechas si crea el ZIP.
5. Cortar un MP3 por cada línea del SRT, con 0,10 s de margen antes y 0,10 s después.
6. Dejar en `data/output_files/<nombre>/` los MP3, el TSV y, si lo pediste, el ZIP.
7. Escuchar los cortes.
8. Si no quedaron bien, corregir el SRT y repetir solo el corte. No vuelve a preguntar traducción ni ZIP.
9. Si quedaron bien, los archivos se quedan en `data/output_files/`. Esta etapa no los copia de vuelta a Anki.

## Qué queda para las etapas siguientes

- El flujo completo, en un solo comando: [STAGE-5.md](STAGE-5.md).

El audio corto sigue igual: recorte de la etapa 2 y, si quieres, vuelta a Anki de la etapa 3.

Si ya tienes un MP3 y un SRT hechos a mano, el corte por líneas se conserva con `--cut`. Ese camino sigue preguntando la traducción y el ZIP por escrito.

## Archivos de código

| Archivo | Para qué |
| --- | --- |
| `cut_audio.py` | Un MP3 por línea del SRT |
| `translate_text.py` | Traducción ninguna, Google o DeepL |
| `anki_export.py` | TSV y ZIP |
| `terminal_ui.py` | Menús de traducción y ZIP, y la pregunta de si el corte quedó bien |
| `translate_audios.py` | Después de la pausa, cortar el audio largo |

## Cómo se corta

- Cada línea del SRT produce un MP3: `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3`, y así.
- Si el SRT tiene una sola línea, igual sale `nombre_Line_0001.mp3` y el TSV. No sale un MP3 con el nombre original.
- El margen es 0,10 s antes y 0,10 s después, sin salirse del audio.
- El TSV no lleva cabecera. Las columnas son el texto, la traducción y `[sound:archivo.mp3]`.
- El original de `data/` no se borra.
- Si repites el corte, se reemplaza solo `data/output_files/<nombre>/`.
- Anki no cambia. Esta etapa no pregunta si devuelves el audio.

## Instalación

Esta etapa no pide paquetes nuevos. Usa el mismo `.venv` de las etapas anteriores.

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

## Cómo probarla

1. Activa el entorno.
2. Ejecuta `python3 translate_audios.py`.
3. Elige un audio y márcalo como `Largo: cortar por líneas`. Un clip corto también sirve: lo que importa es esa elección, no la duración.
4. Revisa el SRT de Whisper y continúa.
5. Elige traducción y ZIP con las flechas.
6. Comprueba que hay un MP3 por línea, con nombre `nombre_Line_0001.mp3`, y un TSV con tres columnas.
7. Si el corte no quedó bien, corrige el SRT y repite solo el corte.
8. Comprueba que no vuelve a preguntar traducción ni ZIP.
9. Cuando quede bien, comprueba que los archivos siguen en `data/output_files/` y que Anki no cambia.

En la prueba del 2026-12-20, `so excited that it` copió `6 - I’m so excited that it’s hard to calm down and go to sleep.mp3` desde Anki y se marcó como `Largo: cortar por líneas`. Whisper escribió un SRT de una línea: `00:00:01,009 --> 00:00:04,119`, con el texto `I'm so excited that it's hard to calm down and go to sleep.` Después de continuar, el programa recordó que el audio era largo, preguntó la traducción y el ZIP con las flechas, dejó 1 MP3 y el TSV, y terminó en `Listo`. Esa ejecución no preguntó si devolvía el audio a Anki. Como el clip tiene una sola frase, el SRT salió en una línea. Esa prueba no repitió el corte ni usó un SRT de varias líneas.

## Criterio para darla por buena

- Al inicio puedo avisar que el audio es largo.
- Un audio con varias frases produce un MP3 por línea.
- El TSV conserva las tres columnas actuales.
- La traducción y el ZIP se eligen con las flechas y Enter.
- Después de la pausa no se vuelve a preguntar si el audio es corto o largo.
- Si el corte no queda bien, el programa sigue abierto: corrijo el SRT y repito solo el corte, sin ejecutar el comando otra vez.
- El corte largo reutiliza `cut_audio.py`.
- Queda `docs/USAGE-stage-4.md` con los pasos uno por uno.
