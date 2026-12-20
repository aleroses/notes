# Cómo usar edit-audio-anki

Esta carpeta tiene dos flujos.

1. **Flujo guiado.** Un solo comando copia el MP3 desde Anki desde la ruta `/home/ghost/.local/share/Anki2/Ghost/collection.media/`, genera el SRT, se pausa para que revises, recorta el audio corto o corta el largo por líneas, y cierra esa ejecución. Si el corto vino de Anki, también puedes devolverlo a `/collection.media/`. El uso paso a paso está en [docs/USAGE-stage-5.md](docs/USAGE-stage-5.md). Los detalles de cada parte siguen en [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md), [docs/USAGE-stage-2.md](docs/USAGE-stage-2.md), [docs/USAGE-stage-3.md](docs/USAGE-stage-3.md) y [docs/USAGE-stage-4.md](docs/USAGE-stage-4.md).
2. **Corte con un MP3 y un SRT ya listos.** Corta un archivo por cada subtítulo, traduce el texto de inglés a español y deja el TSV para Anki. El ZIP es opcional.

El plan general está en [docs/PROPOSAL.md](docs/PROPOSAL.md). Esa propuesta es el plan original. El funcionamiento actual está en esta guía y en [docs/USAGE-stage-5.md](docs/USAGE-stage-5.md). Los planes de etapa están en [docs/STAGE-1.md](docs/STAGE-1.md), [docs/STAGE-2.md](docs/STAGE-2.md), [docs/STAGE-3.md](docs/STAGE-3.md), [docs/STAGE-4.md](docs/STAGE-4.md) y [docs/STAGE-5.md](docs/STAGE-5.md).

Los archivos de entrada van en `data/`. Los resultados del corte aparecen en `data/output_files/`.

## 1. Instalar

Abre una terminal en esta carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
```

### ffmpeg

El script usa ffmpeg para detectar el silencio y, en el corte, para partir el audio. También usa ffprobe para leer la duración. Comprueba si ya están:

```bash
ffmpeg -version
ffprobe -version
```

Si el comando no existe:

```bash
sudo apt install ffmpeg
```

Hace falta el códec `libmp3lame`, que viene con el ffmpeg de Ubuntu y Pop!_OS.

### Paquetes de Python

Instálalos en un entorno de esta carpeta. Quedan dentro de `.venv`.

Si todavía no existe `.venv`:

```bash
python3 -m venv .venv
```

Activa el entorno e instala lo que está en `requirements.txt`:

```bash
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Eso instala:

| Paquete | Para qué |
| --- | --- |
| `pysrt` | Leer el archivo `.srt` |
| `deep-translator` 1.11.4 | Traducir con Google Translate, sin clave |
| `deepl` | Traducir con DeepL, con clave de API |
| `rich` | La salida de la terminal |
| `questionary` | Los menús con flechas y Enter |
| `faster-whisper` | La transcripción local para el SRT |
| `av<19` | PyAV 18. `faster-whisper` 1.2.1 no abre el audio con PyAV 19 |

Whisper corre en tu máquina. La primera vez descarga el modelo `small` y hace falta internet. Después reutiliza esa copia. Si ves un aviso de Hugging Face sobre peticiones sin autenticar, es un aviso de descarga. El audio se queda en tu máquina.

En cada terminal nueva, vuelve a activar el entorno antes de ejecutar el script:

```bash
source .venv/bin/activate
```

## 2. Flujo guiado: un solo comando de punta a punta

Con el entorno activado:

```bash
python3 translate_audios.py
```

Ese comando recorre el flujo completo. El uso paso a paso está en [docs/USAGE-stage-5.md](docs/USAGE-stage-5.md).

1. Pregunta si el audio viene de Anki o si ya está en `data/`.
2. Si viene de Anki, lista los perfiles de `/home/ghost/.local/share/Anki2/`, pide el nombre o una parte, y copia el MP3 a `data/`. El archivo de Anki no se borra.
3. Si ya está en `data/`, pide el nombre y usa ese MP3.
4. Pregunta una sola vez si el audio es corto o largo.
5. Crea el SRT y se pausa. Revisas el MP3 y el SRT, y eliges `Continuar`.
6. Si el audio es corto, lo recorta y deja un MP3 con el nombre original en `data/output_files/<nombre>/`. No pregunta traducción ni ZIP.
7. Si el corte no queda bien, corriges el SRT y repites solo el corte, sin ejecutar el comando otra vez.
8. Si el corte corto quedó bien y el audio vino de Anki, pregunta si lo devuelves. Cierra Anki antes. Si aceptas, renombra el original a `nombre_old.mp3` y copia el recorte con el nombre original.
9. Si el audio es largo, pregunta la traducción y el ZIP con las flechas, corta un MP3 por línea y deja el resultado en `data/output_files/<nombre>/`. Los archivos se llaman `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3`, y así. Ese corte largo no vuelve a Anki.

Si al inicio elegiste corto, el resultado sigue siendo un solo MP3 con el nombre original.

En un audio corto eliges el tipo de SRT:

| Opción | Qué pone en el SRT |
| --- | --- |
| Silencio | Los tiempos del habla. El texto es el nombre del MP3 |
| Whisper | El texto transcrito. Los tiempos de inicio y fin salen de la misma detección de silencio |

En un audio largo el SRT sale de Whisper, por líneas. El inicio de la primera línea y el final de la última se alinean con el habla detectada.

La guía del flujo completo está en [docs/USAGE-stage-5.md](docs/USAGE-stage-5.md). La guía para copiar y crear el SRT está en [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md). La guía del recorte corto está en [docs/USAGE-stage-2.md](docs/USAGE-stage-2.md). La guía para devolver el audio a Anki está en [docs/USAGE-stage-3.md](docs/USAGE-stage-3.md). La guía del audio largo está en [docs/USAGE-stage-4.md](docs/USAGE-stage-4.md).

`translate_audios_compat.py` sigue funcionando: llama al mismo programa.

## 3. Poner los archivos en data para el corte

Si ya tienes el MP3 y el SRT, cópialos a `data/`. Tienen que estar sueltos en esa carpeta, no dentro de otra.

```text
edit-audio-anki/
└── data/
    ├── episode.mp3
    ├── episode.srt
    └── output_files/
```

Reglas:

- Un solo `.mp3` y un solo `.srt`: se usan los dos, aunque el nombre no coincida. La carpeta de salida toma el nombre del MP3.
- Varios audios: cada `.mp3` necesita un `.srt` con el mismo nombre. `episode.mp3` va con `episode.srt`. `talk.mp3` va con `talk.srt`.
- El SRT tiene que estar en UTF-8.
- El script no entra en subcarpetas de `data/`. Los resultados de `data/output_files/` no se leen como entrada.

## 4. Cortar

Para cortar con un MP3 y un SRT que ya están listos:

```bash
python3 translate_audios.py --cut
```

Antes de cortar, el script pregunta qué traducción quieres:

```text
¿Qué traducción quieres? [none/google/deepl] (google):
```

- `none`: no traduce. La columna en español queda vacía.
- `google`: Google Translate, sin clave de API.
- `deepl`: DeepL. Pide la clave y no la muestra mientras la escribes.

La clave de DeepL no se guarda en un archivo. Solo existe en la memoria mientras corre este comando y desaparece al terminar. Por eso git no puede subirla a GitHub. Si en esa terminal ya existe la variable `DEEPL_API_KEY`, el script la usa y no vuelve a pedirla. Esa variable se pierde al cerrar la terminal. No pongas la clave en un archivo de esta carpeta ni en el comando, porque el historial de la terminal sí puede conservarla.

Si ya lo sabes, puedes indicarlo sin la pregunta:

```bash
python3 translate_audios.py --cut --translator none
python3 translate_audios.py --cut --translator google
python3 translate_audios.py --cut --translator deepl
```

Después pregunta por el ZIP:

```text
¿Crear el ZIP? [y/n] (y):
```

`y` o Enter crea un ZIP por cada audio. `n` deja solo los MP3 y el TSV.

Si ya lo sabes, responde en el comando y el script no pregunta:

```bash
python3 translate_audios.py --cut --zip
python3 translate_audios.py --cut --no-zip
```

Google y DeepL usan internet. `none` no. Después de esas respuestas verás un panel con el audio, una barra por cada línea y, al final, un resumen con la carpeta, el TSV y el tipo de traducción. El ZIP sale en ese resumen solo si lo pediste.

También puedes señalar dos archivos sin copiarlos a `data/`. El resultado sigue yendo a `data/output_files/`:

```bash
python3 translate_audios.py /ruta/episode.mp3 /ruta/episode.srt
```

## 5. Recoger el resultado del corte

En el flujo guiado, un audio corto deja un solo MP3 con el nombre original:

```text
data/
└── output_files/
    └── episode/
        └── episode.mp3
```

El original de `data/` se queda. Ese recorte usa 0,10 s de margen antes y después de los tiempos del SRT. Si el audio vino de Anki y aceptas devolverlo, el recorte también queda en `collection.media` con el nombre original, y el archivo anterior queda como `nombre_old.mp3`.

En el flujo guiado, un audio largo deja un MP3 por línea:

```text
data/
└── output_files/
    └── episode/
        ├── episode_Line_0001.mp3
        ├── episode_Line_0002.mp3
        ├── episode_anki.tsv
        └── episode_package.zip
```

`episode_package.zip` solo aparece si elegiste crearlo. Ese resultado se queda en `data/output_files/`. Si el SRT tiene una sola línea, igual sale `episode_Line_0001.mp3` y el TSV, no `episode.mp3`.

En el corte con `--cut`, cada audio queda en su propia carpeta:

```text
data/
└── output_files/
    └── episode/
        ├── episode_Line_0001.mp3
        ├── episode_Line_0002.mp3
        ├── episode_anki.tsv
        └── episode_package.zip
```

`episode_package.zip` solo aparece si respondiste que sí, o si ejecutaste con `--zip`.

Cada MP3 es un subtítulo, con 0,10 segundos extra antes y después.

El TSV no lleva cabecera. Las columnas son:

1. Texto del subtítulo
2. Traducción al español
3. Audio para Anki, con la forma `[sound:episode_Line_0001.mp3]`

Si creaste el ZIP, dentro van los MP3 en una carpeta `output_files/` y el TSV en la raíz del paquete.

Si una línea no se puede traducir, el MP3 se corta igual y la celda en español queda vacía. El resumen la cuenta en «Sin traducción».

Al volver a ejecutar el mismo audio, el script reemplaza solo `data/output_files/<nombre-del-mp3>/`. El ZIP queda en esa carpeta solo si en esa ejecución elegiste crearlo. Los archivos de `data/` se quedan donde están.

## 6. Salir del entorno

`deactivate` apaga el entorno en la terminal donde ejecutaste `source .venv/bin/activate`. La carpeta `.venv` sigue en su sitio.

Con el entorno activo, `python3` y `pip` son los de esta carpeta en cualquier ruta. El prompt puede mostrar `edit-audio-anki` y la versión de ese Python. Eso es el entorno, y el `pwd` sigue siendo la carpeta en la que estás.

Ejecútalo en esa misma terminal, desde la ruta que sea:

```bash
deactivate
```

`python3` vuelve a ser el del sistema. Las otras terminales no cambian. Cerrar esta también apaga el entorno.

Para ejecutar el script otra vez, activa el entorno de nuevo:

```bash
source .venv/bin/activate
```

## 7. Opciones

```bash
python3 translate_audios.py --help
```

| Opción | Por defecto | Qué cambia |
| --- | --- | --- |
| `--raw CARPETA` | `data/` | Carpeta de entrada. En el flujo guiado, ahí copia el MP3 de Anki y busca el audio. En `--cut`, ahí busca el MP3 y el SRT |
| `--output CARPETA` | `data/output_files/` | Dónde escribe el resultado del corte |
| `--translator` | pregunta | Solo en `--cut`: `none`, `google` o `deepl`. En el flujo guiado el audio largo pregunta la traducción con las flechas |
| `--source` | `en` | Idioma del subtítulo |
| `--target` | `es` | Idioma de la traducción |
| `--start-padding` | `0.10` | Segundos extra antes de cada corte |
| `--end-padding` | `0.10` | Segundos extra después de cada corte |
| `--zip` | — | Solo en `--cut`: crea el ZIP y no pregunta |
| `--no-zip` | — | Solo en `--cut`: no crea el ZIP y no pregunta |
| `--cut` | — | Corta con el MP3 y el SRT de `data/` |

`--zip` y `--no-zip` no se pueden usar juntos. En `--cut`, si no pasas ninguno, el script pregunta `y` o `n`. Enter equivale a `y`. `--translator`, `--zip` y `--no-zip` se usan junto con `--cut`. El flujo guiado no los lee: el audio largo pregunta esas dos cosas con las flechas.

Ejemplo con un segundo de margen al final:

```bash
python3 translate_audios.py --cut --end-padding 1
```

## 8. Si algo falla

- **Faltan paquetes.** Activa `.venv` y ejecuta otra vez `python3 -m pip install -r requirements.txt`.
- **Falta ffmpeg o ffprobe.** Instálalos con `sudo apt install ffmpeg`.
- **data vacío al cortar.** El script te lo dice. Copia el `.mp3` y el `.srt` y vuelve a lanzarlo con `--cut`.
- **Varios archivos sin pareja.** Iguala los nombres, sin la extensión.
- **El SRT no se lee.** Guárdalo como UTF-8.
- **Líneas sin traducción.** Con Google, el servicio a veces rechaza la petición. Con DeepL, revisa la clave y la conexión. Puedes volver a ejecutar el mismo audio: esa carpeta de `data/output_files/` se crea de nuevo.
- **Falta `deepl`.** Activa `.venv` y ejecuta `python3 -m pip install deepl`. Hace falta solo si eliges DeepL.
- **Sale `metadata_errors` al generar el SRT con Whisper.** Activa `.venv` y ejecuta `python3 -m pip install "av<19"`.
- **El nombre del MP3 de Anki no aparece.** En la etapa 1 escribe otra parte del nombre. La guía está en [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md).
- **El recorte corto deja silencio o corta el habla.** Corrige el SRT y elige repetir solo el corte. La guía está en [docs/USAGE-stage-2.md](docs/USAGE-stage-2.md).
- **Ya existe `nombre_old.mp3` al devolver el audio.** El programa no lo pisa. El recorte se queda en `data/output_files/`. La guía está en [docs/USAGE-stage-3.md](docs/USAGE-stage-3.md).
- **El audio largo salió en una sola línea o el corte partió una frase.** Corrige el SRT y elige repetir solo el corte. La guía está en [docs/USAGE-stage-4.md](docs/USAGE-stage-4.md).
