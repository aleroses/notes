# Uso de la etapa 5

Esta etapa usa un solo comando para el flujo completo. Copias el audio si viene de Anki, creas el SRT, lo revisas, cortas y cierras esa misma ejecución.

Los pasos detallados de cada parte siguen en [USAGE-stage-1.md](USAGE-stage-1.md), [USAGE-stage-2.md](USAGE-stage-2.md), [USAGE-stage-3.md](USAGE-stage-3.md) y [USAGE-stage-4.md](USAGE-stage-4.md). La guía general de la carpeta es `README.md`.

## Qué hace

1. Arranca con `python3 translate_audios.py`.
2. Pregunta el origen, el perfil si viene de Anki, el nombre, y si el audio es corto o largo.
3. Crea el SRT y se pausa para que revises el MP3 y el SRT.
4. Cuando continúas, recuerda si el audio era corto o largo.
5. Si es corto, recorta y deja un MP3 con el nombre original. Si vino de Anki, pregunta si lo devuelves.
6. Si es largo, pregunta la traducción y el ZIP, corta un MP3 por línea y deja el resultado en `output_files/`.
7. Si el corte no quedó bien, te deja corregir el SRT y repetir solo el corte. No hace falta ejecutar el comando otra vez.

## Qué tienes que tener listo

- El entorno de Python de esta carpeta.
- ffmpeg.
- Los paquetes de `requirements.txt`. Esta etapa no pide paquetes nuevos.
- Anki cerrado, si vas a devolver un audio corto.

Si todavía no los instalaste:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Pasos

1. Abre una terminal.
2. Entra a la carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
```

3. Activa el entorno:

```bash
source .venv/bin/activate
```

4. Ejecuta:

```bash
python3 translate_audios.py
```

5. Elige el origen, el perfil si viene de Anki, y el nombre del MP3.
6. Elige `Corto: limpiar el inicio` o `Largo: cortar por líneas`.
7. Si es corto, elige Silencio o Whisper. Si es largo, el SRT sale de Whisper.
8. Revisa el MP3 y el SRT en `raw_data/`. Si hace falta, corrige el SRT y guárdalo.
9. Vuelve a la terminal y elige `Continuar`.
10. Escucha el resultado en `output_files/`.
11. Si quedó bien, elige `Sí, el corte quedó bien`.
12. Si no quedó bien, elige `No, corregir el SRT y repetir el corte`, corrige el SRT, guárdalo y elige `Repetir solo el corte`.
13. Si el audio era corto y vino de Anki, elige si lo devuelves. Cierra Anki antes.
14. Si el audio era largo, el resultado se queda en `output_files/`. Anki no cambia.

## Qué debes ver

En la terminal:

- El panel `traducir-audios` con el subtítulo `etapa 5`.
- Los menús con flechas.
- El panel `Pausa para revisar`.
- Si el audio es corto: el panel `Audio recortado` y, si vino de Anki, la pregunta para devolverlo.
- Si el audio es largo: `¿Qué traducción quieres?`, `¿Crear el ZIP?` y el panel `Audio largo cortado`.
- Al terminar: un panel verde. En el corto puede ser `Audio devuelto a Anki` o `Listo`. En el largo es `Listo`.

En las carpetas, un audio corto llamado `episode.mp3`:

```text
raw_data/
└── episode.mp3

output_files/
└── episode/
    └── episode.mp3
```

Un audio largo llamado `episode.mp3`:

```text
raw_data/
└── episode.mp3

output_files/
└── episode/
    ├── episode_Line_0001.mp3
    ├── episode_Line_0002.mp3
    ├── episode_anki.tsv
    └── episode_package.zip
```

`episode_package.zip` solo aparece si elegiste crearlo. Si el SRT largo tiene una sola línea, igual sale `episode_Line_0001.mp3` y el TSV.

Ejemplo de la prueba con `hope_sentence`:

```text
raw_data/ES_EN1K_hope_sentence.mp3
output_files/ES_EN1K_hope_sentence/ES_EN1K_hope_sentence.mp3
```

El SRT de esa prueba iba de `00:00:00,364` a `00:00:02,173`. El original dura unos 2,87 s y el recorte unos 2,04 s. En Anki, el recorte quedó con el nombre original y el archivo anterior quedó como `ES_EN1K_hope_sentence_old.mp3`.

## Si algo sale mal

**El nombre no aparece.** Escribe otra parte del nombre. La guía está en [USAGE-stage-1.md](USAGE-stage-1.md).

**El corte no quedó bien.** Corrige el SRT y elige repetir solo el corte. No ejecutes el comando otra vez.

**Ya existe `nombre_old.mp3` al devolver el audio corto.** El programa no lo pisa. El recorte se queda en `output_files/`. La guía está en [USAGE-stage-3.md](USAGE-stage-3.md).

**El audio largo salió en una sola línea o el corte partió una frase.** Corrige el SRT y elige repetir solo el corte. La guía está en [USAGE-stage-4.md](USAGE-stage-4.md).

**Quieres cortar como antes, con un MP3 y un SRT ya listos.** Ese corte se conserva:

```bash
python3 translate_audios.py --cut
```
