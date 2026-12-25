# Uso del flujo completo

`python3 edit_audio_anki.py` recorre todo el programa. Copias el audio si viene de Anki, creas el SRT, lo revisas, cortas y cierras esa misma ejecución.

Los detalles de cada parte siguen en [USAGE-stage-1.md](USAGE-stage-1.md), [USAGE-stage-2.md](USAGE-stage-2.md), [USAGE-stage-3.md](USAGE-stage-3.md) y [USAGE-stage-4.md](USAGE-stage-4.md). La guía general de la carpeta es `README.md`.

Si ya tienes un MP3 y un SRT hechos a mano, usa `python3 edit_audio_anki.py --cut`. Ese camino está en `README.md`.

## Qué hace

1. Pregunta si el audio viene de Anki o si ya está en `data/`.
2. Si viene de Anki, lista los perfiles, copia el MP3 a `data/` y no borra el de Anki.
3. Si ya está en `data/`, usa ese MP3.
4. Pregunta una sola vez si el audio es corto o largo.
5. Crea el SRT y se pausa para que revises el MP3 y el SRT.
6. Cuando continúas, recuerda si el audio era corto o largo.
7. Si es corto, recorta y deja un MP3 con el nombre original. Si vino de Anki, pregunta si lo devuelves.
8. Si es largo, pregunta la traducción y el ZIP, corta un MP3 por línea y deja el resultado en `data/output_files/`.
9. Si el corte no quedó bien, te deja corregir el SRT y repetir solo el corte. No hace falta ejecutar el comando otra vez.

En cada menú mueves las flechas y pulsas Enter. El nombre del MP3 se escribe.

## Qué tienes que tener listo

- El entorno de Python de esta carpeta.
- ffmpeg y ffprobe.
- Los paquetes de `requirements.txt`.
- Anki cerrado, si vas a devolver un audio corto.

Los perfiles de Anki están en `/home/ghost/.local/share/Anki2/`. Cada perfil usa su carpeta `collection.media`. Por ejemplo, el perfil `Ghost` usa:

`/home/ghost/.local/share/Anki2/Ghost/collection.media/`

Si todavía no instalaste los paquetes:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Cómo funciona el SRT

En un audio corto eliges el tipo de SRT:

| Opción | Texto | Tiempos |
| --- | --- | --- |
| `Silencio: solo marcar el habla` | El nombre del MP3, sin la extensión | ffmpeg marca dónde empieza y termina el habla |
| `Whisper: texto y tiempos` | La transcripción | ffmpeg marca el inicio y el final del habla |

En un audio largo el SRT sale siempre de Whisper, por líneas. El inicio de la primera línea y el final de la última se alinean con el habla detectada. Los tiempos entre líneas siguen saliendo de Whisper.

Whisper corre en tu máquina, con el modelo `small`. La primera vez descarga el modelo y hace falta internet. Si Whisper no saca texto, el SRT usa el nombre del MP3.

## Pasos

1. Abre una terminal.
2. Entra a la carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
```

3. Activa el entorno:

```bash
source .venv/bin/activate
```

4. Ejecuta:

```bash
python3 edit_audio_anki.py
```

5. Elige `Anki` o `Ya está en data`.
6. Si viene de Anki, elige el perfil. Hoy en esta máquina aparece `Ghost`.
7. Escribe el nombre completo o solo una parte, por ejemplo `No Big Deal`. No hace falta el apóstrofo exacto. Si hay varias coincidencias, elige el archivo con las flechas. Si no aparece, escribe otra vez.
8. Elige `Corto: limpiar el inicio` o `Largo: cortar por líneas`.
9. Si es corto, elige `Silencio: solo marcar el habla` o `Whisper: texto y tiempos`.
10. Espera el SRT. Ábrelo junto con el MP3 en `data/`.
11. Si el texto o los tiempos no están bien, corrige el SRT y guárdalo.
12. Vuelve a la terminal. Puedes elegir `Volver a mostrar el SRT` o `Continuar`.
13. Escucha el resultado en `data/output_files/`.
14. Si quedó bien, elige `Sí, el corte quedó bien`.
15. Si no quedó bien, elige `No, corregir el SRT y repetir el corte`, corrige el SRT, guárdalo y elige `Repetir solo el corte`.
16. Si el audio era corto y vino de Anki, cierra Anki y elige `Sí, devolver el audio a Anki` o `No, dejarlo en data/output_files`.
17. Si el audio era largo, después de continuar elige la traducción y el ZIP. El resultado se queda en `data/output_files/`. Anki no cambia.

En el audio largo, la traducción se elige así:

- `Ninguna`: la columna en español queda vacía.
- `Google: sin clave`: usa internet y no pide clave.
- `DeepL: con clave`: pide la clave y no la muestra mientras la escribes. La primera vez la guarda en `.deepl_key`, fuera de Git, y las siguientes traducciones la reutilizan. Si en esa terminal ya existe `DEEPL_API_KEY`, el programa usa esa clave.

El ZIP del audio largo se elige con `Sí, crear el ZIP` o `No, dejar solo los MP3 y el TSV`. Si el corte no quedó bien, al repetirlo no vuelve a preguntar traducción ni ZIP.

## Qué debes ver

En la terminal:

- El panel `edit-audio-anki` con el subtítulo `etapa 5`.
- Los menús con flechas.
- El indicador `Generando el SRT...`.
- El panel `Pausa para revisar`.
- Si el audio es corto: `Recortando el audio...` y el panel `Audio recortado`.
- Si el corto vino de Anki y el corte quedó bien: `¿Devuelvo el audio a Anki?`.
- Si el audio es largo: `¿Qué traducción quieres?`, `¿Crear el ZIP?` y el panel `Audio largo cortado`.
- Al terminar: un panel verde. En el corto puede ser `Audio devuelto a Anki` o `Listo`. En el largo es `Listo`.

En las carpetas, un audio corto llamado `episode.mp3`:

```text
data/
├── episode.mp3
└── output_files/
    └── episode/
        └── episode.mp3
```

Si lo devolviste a Anki:

```text
collection.media/
├── episode.mp3
└── episode_old.mp3
```

Un audio largo llamado `episode.mp3`:

```text
data/
├── episode.mp3
└── output_files/
    └── episode/
        ├── episode_Line_0001.mp3
        ├── episode_Line_0002.mp3
        ├── episode_anki.tsv
        └── episode_package.zip
```

`episode_package.zip` solo aparece si elegiste crearlo. Si el SRT largo tiene una sola línea, igual sale `episode_Line_0001.mp3` y el TSV.

El original de `data/` se queda. Cada corte usa 0,10 s de margen antes y 0,10 s después de los tiempos del SRT. Si repites el corte, se reemplaza solo `data/output_files/<nombre>/`.

El TSV del audio largo no lleva cabecera. Las columnas son el texto, la traducción y `[sound:episode_Line_0001.mp3]`.

Ejemplo de la prueba con `hope_sentence`:

```text
data/ES_EN1K_hope_sentence.mp3
data/output_files/ES_EN1K_hope_sentence/ES_EN1K_hope_sentence.mp3
```

El SRT de esa prueba iba de `00:00:00,364` a `00:00:02,173`. El original dura unos 2,87 s y el recorte unos 2,04 s. En Anki, el recorte quedó con el nombre original y el archivo anterior quedó como `ES_EN1K_hope_sentence_old.mp3`.

## Si algo sale mal

**El nombre no aparece.** Escribe otra parte del nombre. Si hay más de 30 coincidencias, escribe más letras.

**Quieres ver otra vez el SRT.** En la pausa, elige `Volver a mostrar el SRT`.

**El corte no quedó bien.** Corrige el SRT y elige repetir solo el corte. No ejecutes el comando otra vez.

**Ya existe `nombre_old.mp3` al devolver el audio corto.** El programa no lo pisa. El recorte se queda en `data/output_files/`. Si quieres devolverlo, mueve o renombra ese `_old` y vuelve a ejecutar.

**No encuentra el original en Anki al devolverlo.** El recorte se queda en `data/output_files/`.

**El audio largo salió en una sola línea o el corte partió una frase.** Corrige el SRT y elige repetir solo el corte.

**Una línea del audio largo quedó sin traducción.** El MP3 se corta igual y la celda en español queda vacía.

**Sale `metadata_errors` al generar el SRT.** Activa `.venv` y ejecuta `python3 -m pip install "av<19"`.

**Quieres cortar como antes, con un MP3 y un SRT ya listos.** Ese corte se conserva:

```bash
python3 edit_audio_anki.py --cut
```
