# Cómo usar edit-audio-anki

Esta guía es la referencia de uso e instalación de `edit-audio-anki`. Con ella puedes instalar lo necesario, arrancar el programa y seguir cada flujo sin abrir otro archivo.

Esta carpeta tiene tres flujos.

1. **Cortar un audio extraido de Anki.** Un solo comando copia el MP3 desde Anki desde la ruta `/home/ghost/.local/share/Anki2/Ghost/collection.media/`, genera el SRT, se pausa para que revises, recorta el audio corto o corta el largo por líneas, y cierra esa ejecución. Si el corto vino de Anki, también puedes devolverlo a `/collection.media/`.
2. **Cortar un MP3 y un SRT ya listos.** Coloca el `.mp3` y el `.srt` sueltos en `/home/ghost/Documents/notes/anki/tools/edit-audio-anki/data/`, no dentro de una subcarpeta. Luego corta un archivo por cada subtítulo, traduce el texto de inglés a español y deja el TSV para Anki. El ZIP es opcional. El detalle está en [[#2. Cortar un MP3 y un SRT ya listos]].
3. **Lote desde scan-deck-silence.** Recorta el silencio de inicio y de fin de todos los MP3 marcados de un deck, con Whisper, y puede devolverlos a Anki.

Los archivos de entrada van en `data/`. Los resultados del corte aparecen en `data/output_files/`. El lote trabaja en `data/scan-batches/`.

Los planes y las notas de etapa siguen en `docs/`. El uso diario está en este README.

## Requisitos

Anki ya tiene que estar instalado y en uso, con un perfil y decks. Esta guía no instala Anki.

Hace falta:

- `python3`, `python3-venv` y `python3-pip`
- `ffmpeg` y `ffprobe`
- el códec `libmp3lame`, que viene con el ffmpeg de Ubuntu y Pop!_OS
- una terminal interactiva para el flujo guiado y para el lote
- un perfil de Anki en `/home/ghost/.local/share/Anki2/`

Los comandos de instalación son para Pop!_OS, Ubuntu y otras derivadas de Debian.

El flujo guiado y el lote usan menús con flechas. `--cut` también pregunta en la terminal, salvo que pases `--translator`, `--zip` o `--no-zip`.

## 1. Instalar

Abre una terminal. Primero instala todo lo necesario. Cuando termine, comprueba que quedó listo.

### Paquetes del sistema

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip ffmpeg
```

El paquete `ffmpeg` instala también `ffprobe`. El script usa ffmpeg para detectar el silencio y, en el corte, para partir el audio. Usa ffprobe para leer la duración. Hace falta el códec `libmp3lame`, que viene con el ffmpeg de Ubuntu y Pop!_OS.

### Entorno de esta carpeta

Entra a la carpeta del proyecto:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
```

Los paquetes de Python quedan dentro de `.venv`. No uses el `.venv` de `scan-deck-silence`.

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

Whisper corre en tu máquina. La primera vez descarga el modelo `small` y hace falta internet. Después reutiliza esa copia. Si ves un aviso de Hugging Face sobre peticiones sin autenticar, es un aviso de descarga. El audio se queda en tu máquina. `HF_TOKEN` es opcional y solo sube ese límite de descarga.

### Comprobar que todo está listo

Con el entorno activado:

```bash
python3 --version
python3 -m venv --help
python3 -m pip --version
ffmpeg -version
ffprobe -version
python3 -c "import pysrt, deep_translator, deepl, rich, questionary, faster_whisper, av; print('ok')"
```

Si esos comandos responden y el último imprime `ok`, la instalación quedó lista.

En cada terminal nueva, vuelve a activar el entorno antes de ejecutar el script:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

El prompt tiene que mostrar `edit-audio-anki`. Si muestra `scan-deck-silence`, estás en el otro entorno: `deactivate` y activa este.

## 2. Cómo arrancar después de instalar

Con el entorno activado, elige un flujo:

```bash
# Flujo guiado de un archivo
python3 translate_audios.py
# Corte con MP3 y SRT listos
python3 translate_audios.py --cut
# Lote desde scan-deck-silence
python3 translate_audios.py --from-scan
```

`translate_audios_compat.py` sigue funcionando: llama al mismo programa.

## 3. Flujos del uso de la herramienta

### 1. Un audio: copiar, revisar el SRT y recortar

Con el entorno activado:

```bash
python3 translate_audios.py
```

Ese comando recorre el flujo completo. En cada menú mueves las flechas y pulsas Enter. El nombre del MP3 se escribe.

Los menús no preguntan el margen. El SRT de la pausa muestra los tiempos del habla. El margen se aplica después, al cortar el MP3.

Sin flags, `python3 translate_audios.py` corta con **0,10 s antes** del inicio del SRT y **0,10 s después** del final. El `.srt` de `data/` sigue con los tiempos del habla.

Para otro margen en un solo archivo, pásale estas flags al arrancar:

```bash
# Los tiempos 0.20 y 0.25 se pueden cambiar
python3 translate_audios.py --start-padding 0.20 --end-padding 0.25
```

Nota: Esas flags cambian el MP3 recortado de `data/output_files/`. El `.srt` no cambia: en la pausa verás los mismos tiempos del habla, con flags o sin ellas. El cálculo está en [[#Margen del corte]].

#### Pasos

Este comando trabaja un MP3 cada vez. Los menús van con flechas y Enter. El nombre se escribe.

```mermaid
flowchart TD
    A[Ejecutas python3 translate_audios.py] --> B{¿De dónde viene el audio?}
    B -->|Anki| C[Eliges perfil y escribes parte del nombre]
    B -->|Ya está en data| D[Escribes parte del nombre]
    C --> E[Copia el MP3 a data]
    D --> F[Usa el MP3 suelto de data]
    E --> G{¿Corto o largo?}
    F --> G
    G -->|Corto| H{¿Silencio o Whisper?}
    G -->|Largo| I[Whisper arma el SRT por líneas]
    H --> J[Pausa: abres el MP3 y el SRT]
    I --> J
    J --> K[Continuar]
    K -->|Corto| L[Recorta un MP3 con el nombre original]
    K -->|Largo| M[Traducción, ZIP y un MP3 por línea]
    L --> N{¿El corte quedó bien?}
    M --> N
    N -->|No| O[Corriges el SRT y repites solo el corte]
    O --> N
    N -->|Sí, corto de Anki| P{¿Devolver a Anki?}
    N -->|Sí, largo o no vino de Anki| Q[Queda en data/output_files]
    P -->|Sí| R[El original pasa a nombre_old.mp3]
    P -->|No| Q
```

Para encontrar el MP3 basta una parte del nombre, por ejemplo `No Big Deal`. No hace falta copiar espacios raros ni el apóstrofo exacto. Si hay varias coincidencias, eliges el archivo con las flechas. Si hay más de 30, escribe más letras. Si viene de Anki, los perfiles salen de `/home/ghost/.local/share/Anki2/`. Hoy en esta máquina aparece `Ghost`. El archivo de Anki no se borra. Si ya está en `data/`, el MP3 tiene que estar suelto en esa carpeta.

Corto o largo se elige una sola vez. En corto, el SRT puede ser `Silencio: solo marcar el habla` o `Whisper: texto y tiempos`. En largo, el SRT sale de Whisper, por líneas. En la pausa abres `data/<nombre>.mp3` y `data/<nombre>.srt`. Si el texto o los tiempos no están bien, corriges el SRT, lo guardas y eliges `Continuar`.

Si el corte no quedó bien, corriges el SRT y eliges `Repetir solo el corte`. No hace falta ejecutar el comando otra vez. El corto deja un MP3 con el nombre original en `data/output_files/<nombre>/`. El largo deja `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3` y el TSV en esa misma carpeta, y no vuelve a Anki.

En el audio largo, la traducción se elige así:

- `Ninguna`: la columna en español queda vacía.
- `Google: sin clave`: usa internet y no pide clave.
- `DeepL: con clave`: pide la clave y no la muestra mientras la escribes. Esa clave no se guarda en un archivo. Si en esa terminal ya existe `DEEPL_API_KEY`, el programa la usa y no vuelve a pedirla.

El ZIP del audio largo se elige con `Sí, crear el ZIP` o `No, dejar solo los MP3 y el TSV`. Si repites el corte largo, no vuelve a preguntar traducción ni ZIP.

#### Devolver el audio corto a Anki

Esto solo ocurre si el corte corto quedó bien y el audio vino de Anki. Cierra Anki antes. Este flujo no espera a que Anki se cierre.

Al devolverlo, en `collection.media` quedan:

```text
collection.media/
├── episode.mp3
└── episode_old.mp3
```

`episode.mp3` es el recorte nuevo. `episode_old.mp3` es el archivo anterior. La tarjeta sigue usando el mismo nombre. `_old` conserva la fecha del archivo anterior, porque el programa lo renombra.

Si ya existe `nombre_old.mp3`, el programa no lo pisa. El recorte se queda en `data/output_files/`. Para devolverlo después, mueve o renombra ese `_old` y vuelve a ejecutar.

Si Anki sigue reproduciendo el audio viejo, ciérralo del todo, vuelve a abrirlo y reproduce otra vez. Si el audio no vino de Anki, o eliges no devolverlo, el recorte se queda en `data/output_files/`.

#### Cómo se arma el SRT

El SRT guarda el texto y los tiempos del habla. El margen del corte no entra en ese archivo.

| Audio | Cómo sale el SRT |
| --- | --- |
| Corto, `Silencio` | Una línea. Los tiempos son el inicio y el fin del habla. El texto es el nombre del MP3 |
| Corto, `Whisper` | Una línea. El texto sale de Whisper. Los tiempos salen de la misma detección de silencio |
| Largo | Whisper parte el texto por líneas. El inicio de la primera línea y el final de la última se alinean con el habla detectada. Los tiempos entre líneas siguen saliendo de Whisper |

Si Whisper no saca texto, el SRT usa el nombre del MP3.

Los tiempos del habla salen de ffmpeg con ruido `-40dB` y un silencio mínimo de `0,30` s. Un silencio de inicio o de fin más corto que eso puede no entrar en el SRT.

Ejemplo de un audio corto con Whisper:

| | |
| --- | --- |
| Archivo | `data/ES_EN1K_sweat_sentence.srt` |
| Inicio del habla | `00:00:00,402` |
| Fin del habla | `00:00:01,486` |
| Texto | `You're not even sweating` |

Esos `0,402` s y `1,486` s son el habla. El corte del MP3 usa esos tiempos más el margen. El cálculo está en [[#Margen del corte]].

#### Margen del corte

El SRT marca el habla. El corte toma esos tiempos y añade margen al MP3. El `.srt` no cambia.

El margen deja un poco de audio alrededor del habla. En el inicio, ese extra va **antes** del habla, así que el corte empieza más temprano: se resta. En el final, ese extra va **después** del habla, así que el corte termina más tarde: se suma.

```text
0 s -------- habla empieza -------- habla termina -------- fin del MP3
                 1,447 s                 3,868 s

Sin flags, margen 0,10 s:
            corte empieza          corte termina
               1,347 s                3,968 s
            (1,447 − 0,10)         (3,868 + 0,10)
```

| Flag | Por defecto | Ejemplo de esta sección | Qué añade al MP3 |
| --- | --- | --- | --- |
| `--start-padding` | `0.10` | `0.20` | Segundos antes del inicio del SRT |
| `--end-padding` | `0.10` | `0.25` | Segundos después del final del SRT |

Si el SRT dice `00:00:01,447 --> 00:00:03,868`:

| | Sin flags | Con `--start-padding 0.20 --end-padding 0.25` |
| --- | --- | --- |
| Inicio del SRT | 1,447 s | 1,447 s |
| Fin del SRT | 3,868 s | 3,868 s |
| Inicio del corte | **1,347 s** (`1,447 − 0,10`) | **1,247 s** (`1,447 − 0,20`) |
| Fin del corte | **3,968 s** (`3,868 + 0,10`) | **4,118 s** (`3,868 + 0,25`) |

Si el archivo empieza o acaba antes, el corte se queda en ese borde.

Ese margen vale para el audio corto y para cada línea del audio largo. Los menús no preguntan el margen. Para cambiarlo:

```bash
python3 translate_audios.py --start-padding 0.20 --end-padding 0.25
```

Si el corte ya se hizo con 0,10 s, hay que volver a ejecutar el comando con esos flags y cortar otra vez. Abrir o revisar el SRT no alarga el MP3 ya recortado.

#### Qué debes ver

Esta captura es una corrida de audio corto, desde Anki, con Whisper. El comando se lanzó con `--start-padding 0.20 --end-padding 0.25`. El SRT sigue en `00:00:00,402 --> 00:00:01,486`, porque esas flags cambian el MP3 recortado.

![Terminal de una corrida de un audio corto, desde la copia hasta la devolución a Anki](img/un-audio-sweat-sentence.png)

Arriba ves el panel `edit-audio-anki`. Después vienen los menús, el SRT, la pausa para revisar, el panel `Audio recortado` y, si aceptas devolverlo, `Audio devuelto a Anki`. En un audio largo, después de la pausa aparecen la traducción, el ZIP y `Audio largo cortado`.

#### Resultado

Un audio corto deja un solo MP3 con el nombre original:

```text
data/
└── output_files/
    └── episode/
        └── episode.mp3
```

El original de `data/` se queda. Ese recorte usa 0,10 s de margen antes y después de los tiempos del SRT, salvo que hayas arrancado con `--start-padding` y `--end-padding`. El `.srt` de `data/` sigue con los tiempos del habla. Si el audio vino de Anki y aceptas devolverlo, el recorte también queda en `collection.media` con el nombre original, y el archivo anterior queda como `nombre_old.mp3`.

Un audio largo deja un MP3 por línea:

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

Si ves `episode.mp3` con el nombre original, esa ejecución fue el audio corto. Para el corte por líneas hay que elegir `Largo: cortar por líneas`. Un clip de una frase también puede usarse así. En ese caso suele salir una sola línea, pero el archivo se llama `nombre_Line_0001.mp3` y aparece el TSV.

### 2. Cortar un MP3 y un SRT ya listos

Este flujo sirve cuando el `.mp3` y el `.srt` ya existen. No copia desde Anki, no genera el SRT y no devuelve nada a `collection.media`. Corta un MP3 por cada línea del SRT, traduce el texto y deja el TSV para Anki. El ZIP es opcional.

Con el entorno activado:

```bash
python3 translate_audios.py --cut
```

También puedes señalar dos archivos sin copiarlos a `data/`. El resultado sigue yendo a `data/output_files/`:

```bash
python3 translate_audios.py /ruta/episode.mp3 /ruta/episode.srt
```

#### Poner los archivos en data

Copia el `.mp3` y el `.srt` sueltos en `/home/ghost/Documents/notes/anki/tools/edit-audio-anki/data/`, no dentro de una subcarpeta.

```text
edit-audio-anki/
└── data/
    ├── episode.mp3
    ├── episode.srt
    └── output_files/
```

| Caso | Qué hace el programa |
| --- | --- |
| Un solo `.mp3` y un solo `.srt` | Usa los dos, aunque el nombre no coincida. La carpeta de salida toma el nombre del MP3 |
| Varios audios | Cada `.mp3` necesita un `.srt` con el mismo nombre. `episode.mp3` va con `episode.srt` |
| SRT | Tiene que estar en UTF-8 |
| Subcarpetas de `data/` | No las lee |
| `data/output_files/` | No lo usa como entrada |

#### Pasos

`--cut` pregunta la traducción y el ZIP escribiendo la opción. No usa menús con flechas.

```mermaid
flowchart TD
    A[Añades el MP3 y el SRT en data] --> B[Ejecutas python3 translate_audios.py --cut]
    B --> C{¿Qué traducción?}
    C -->|none| D[La columna en español queda vacía]
    C -->|google| E[Traduce con Google, sin clave]
    C -->|deepl| F[Pide la clave de DeepL]
    D --> G{¿Crear el ZIP?}
    E --> G
    F --> G
    G -->|y o Enter| H[Corta un MP3 por línea, escribe TSV y ZIP]
    G -->|n| I[Corta un MP3 por línea y escribe el TSV]
    H --> J[Deja el resultado en data/output_files]
    I --> J
```

Si ya sabes la traducción o el ZIP, pásalo en el comando y el script no pregunta:

```bash
python3 translate_audios.py --cut --translator none
python3 translate_audios.py --cut --translator google
python3 translate_audios.py --cut --translator deepl
python3 translate_audios.py --cut --zip
python3 translate_audios.py --cut --no-zip
```

| Traducción | Qué hace |
| --- | --- |
| `none` | No traduce. La columna en español queda vacía |
| `google` | Google Translate, sin clave. Usa internet |
| `deepl` | DeepL. Pide la clave y no la muestra mientras la escribes |

La clave de DeepL no se guarda en un archivo. Solo existe en la memoria mientras corre este comando. Si en esa terminal ya existe `DEEPL_API_KEY`, el script la usa y no vuelve a pedirla. Esa variable se pierde al cerrar la terminal. No pongas la clave en un archivo de esta carpeta ni en el comando, porque el historial de la terminal sí puede conservarla.

`¿Crear el ZIP? [y/n] (y):` crea un ZIP por cada audio si respondes `y` o pulsas Enter. `n` deja solo los MP3 y el TSV. `--zip` y `--no-zip` no se pueden usar juntos.

Google y DeepL usan internet. `none` no. Después de esas respuestas verás un panel con el audio, una barra por cada línea y, al final, un resumen con la carpeta, el TSV y el tipo de traducción.

#### Margen del corte en --cut

El SRT marca cada línea. El corte toma esos tiempos y añade margen al MP3. El `.srt` no cambia.

En el inicio se resta, porque el extra va antes del habla. En el final se suma, porque el extra va después.

| Flag | Por defecto | Ejemplo de esta sección | Qué añade al MP3 |
| --- | --- | --- | --- |
| `--start-padding` | `0.10` | `0.20` | Segundos antes del inicio de cada línea |
| `--end-padding` | `0.10` | `0.25` | Segundos después del final de cada línea |

Si una línea del SRT dice `00:00:01,447 --> 00:00:03,868`:

| | Sin flags | Con `--start-padding 0.20 --end-padding 0.25` |
| --- | --- | --- |
| Inicio del SRT | 1,447 s | 1,447 s |
| Fin del SRT | 3,868 s | 3,868 s |
| Inicio del corte | **1,347 s** (`1,447 − 0,10`) | **1,247 s** (`1,447 − 0,20`) |
| Fin del corte | **3,968 s** (`3,868 + 0,10`) | **4,118 s** (`3,868 + 0,25`) |

Si el archivo empieza o acaba antes, el corte se queda en ese borde. Para cambiar el margen:

```bash
python3 translate_audios.py --cut --start-padding 0.20 --end-padding 0.25
```

#### Resultado

Cada audio queda en su propia carpeta:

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

Cada MP3 es un subtítulo, con el margen de esa ejecución. El SRT sigue con los tiempos de cada línea.

El TSV no lleva cabecera. Las columnas son:

| Columna | Contenido |
| --- | --- |
| 1 | Texto del subtítulo |
| 2 | Traducción al español |
| 3 | Audio para Anki, con la forma `[sound:episode_Line_0001.mp3]` |

Si creaste el ZIP, dentro van los MP3 en una carpeta `output_files/` y el TSV en la raíz del paquete.

Si una línea no se puede traducir, el MP3 se corta igual y la celda en español queda vacía. El resumen la cuenta en «Sin traducción».

Al volver a ejecutar el mismo audio, el script reemplaza solo `data/output_files/<nombre-del-mp3>/`. El ZIP queda en esa carpeta solo si en esa ejecución elegiste crearlo. Los archivos de `data/` se quedan donde están. Este flujo no copia el resultado a Anki.

### 3. Lote desde scan-deck-silence

Este flujo recorta el silencio de inicio y de fin de todos los MP3 que `scan-deck-silence` marcó en un deck. Usa Whisper para el SRT. Cada recorte conserva el nombre original, para que la tarjeta de Anki lo siga encontrando.

No modifica `scan-deck-silence`, no copia MP3 desde Anki y no parte el audio por líneas. `python3 translate_audios.py` y `--cut` siguen igual. El lote solo arranca con `--from-scan`.

Con el entorno de `edit-audio-anki` activado, lo más simple es no escribir la ruta. El programa lista las carpetas de `../scan-deck-silence/data/` que tengan `scan-report.json` y MP3 copiados, y eliges una con las flechas:

```bash
python3 translate_audios.py --from-scan
```

Si pasas la carpeta, ponla entre comillas. El nombre lleva `|`, y zsh lo toma como tubería si no hay comillas:

```bash
python3 translate_audios.py --from-scan '../scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription'
```

`--from-scan` se usa solo. No lo combines con `--cut` ni con un MP3 y un SRT sueltos. `--raw` y `--output` no cambian la carpeta de trabajo: el lote escribe siempre en `data/scan-batches/`.

#### Qué tienes que tener listo

Cierra Anki. El prompt tiene que mostrar `edit-audio-anki`. Si muestra `scan-deck-silence`, estás en el otro entorno: `deactivate` y activa el de esta carpeta.

La carpeta de entrada es la del **deck**, no la del perfil. Tiene que tener `scan-report.json`, `scan-report.md` y los MP3 marcados, con el mismo nombre que en Anki.

Un ejemplo de esa carpeta es:

```text
/home/ghost/Documents/notes/anki/tools/scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription/
```

| Caso | Qué hace el programa |
| --- | --- |
| Carpeta del deck con `scan-report.json` y MP3 copiados | Lee el informe y usa esos MP3 |
| Carpeta del perfil, como `data/Ghost/` | No sirve. Ahí solo están las carpetas de cada deck |
| `--from-scan` sin ruta | Lista las carpetas que ya tienen informe y MP3 copiados |
| MP3 marcado que no está en esa carpeta | Lo anota y sigue con el resto |
| `scan-deck-silence` | No escribe nada ahí |

#### Pasos

En cada menú mueves las flechas y pulsas Enter. El avance se guarda en `batch-progress.json`, archivo por archivo.

```mermaid
flowchart TD
    A[Ejecutas python3 translate_audios.py --from-scan] --> B[Eliges la carpeta del deck]
    B --> C{¿La tanda ya tiene avance?}
    C -->|Sí| D{¿Retomar, empezar de nuevo o salir?}
    C -->|No| E[Copia los MP3 marcados a data/scan-batches]
    D -->|Retomar| E
    D -->|Empezar de nuevo| E
    D -->|Salir| F[No cambia nada]
    E --> G[Whisper genera los SRT que falten]
    G --> H[Recorta cada MP3 como audio corto]
    H --> I[Escuchas los recortes de output]
    I --> J{¿La tanda quedó bien?}
    J -->|Corregir un archivo| K[Corriges el SRT y repites solo ese corte]
    K --> I
    J -->|Parar y guardar| L[Anki no cambia]
    J -->|Sí| M{¿Devolver la tanda a Anki?}
    M -->|No| N[Los recortes se quedan en la carpeta de trabajo]
    M -->|Sí| O[El original pasa a nombre_old.mp3]
```

Si esa tanda ya tenía avance, el menú ofrece:

| Opción | Qué hace |
| --- | --- |
| `Retomar donde se dejó` | Sigue sin repetir los SRT y recortes ya hechos |
| `Empezar de nuevo` | Borra solo la carpeta de trabajo de ese deck. Anki y `scan-deck-silence` se quedan igual |
| `Salir` | Aparece solo si cada archivo ya volvió a Anki o quedó con error. No cambia nada |

Whisper tarda. Cuando termina el corte, abre `output/` y escucha. Los originales de Anki siguen igual hasta que confirmes la devolución.

Después de escuchar, el menú ofrece `La tanda quedó bien`, `Corregir un archivo` o `Parar y guardar`. Si uno quedó mal, elige `Corregir un archivo`, escribe el nombre o una parte, corrige el SRT, guarda y pide `Repetir solo el corte`. Luego vuelves al menú de la tanda.

Si eliges `Parar y guardar`, el avance queda escrito y Anki no cambia. Más tarde ejecutas otra vez `--from-scan` y eliges `Retomar donde se dejó`. Si cortaste la tanda y no la devolviste, al volver a entrar no sale `Salir`.

#### Cómo se arma el SRT

Cada MP3 del lote sale con un SRT de una sola línea, igual que el audio corto con Whisper. El texto sale de Whisper. El inicio y el final del habla salen de la detección de silencio. El margen del corte no entra en ese archivo.

| | Cómo sale el SRT del lote |
| --- | --- |
| Texto | Whisper. Si no saca texto, usa el nombre del MP3 |
| Tiempos | Inicio y fin del habla detectada |
| Líneas | Una sola. El lote no parte el audio |

Los tiempos del habla salen de ffmpeg con ruido `-40dB` y un silencio mínimo de `0,30` s. Un silencio de inicio o de fin más corto que eso puede no entrar en el SRT. El cálculo del corte está en [[#Margen del corte en --from-scan]].

#### Margen del corte en --from-scan

El SRT marca el habla. El corte toma esos tiempos y añade margen al MP3. El `.srt` no cambia.

En el inicio se resta, porque el extra va antes del habla. En el final se suma, porque el extra va después.

| Flag | Por defecto | Ejemplo de esta sección | Qué añade al MP3 |
| --- | --- | --- | --- |
| `--start-padding` | `0.10` | `0.20` | Segundos antes del inicio del SRT |
| `--end-padding` | `0.10` | `0.25` | Segundos después del final del SRT |

Si el SRT dice `00:00:01,447 --> 00:00:03,868`:

| | Sin flags | Con `--start-padding 0.20 --end-padding 0.25` |
| --- | --- | --- |
| Inicio del SRT | 1,447 s | 1,447 s |
| Fin del SRT | 3,868 s | 3,868 s |
| Inicio del corte | **1,347 s** (`1,447 − 0,10`) | **1,247 s** (`1,447 − 0,20`) |
| Fin del corte | **3,968 s** (`3,868 + 0,10`) | **4,118 s** (`3,868 + 0,25`) |

Si el archivo empieza o acaba antes, el corte se queda en ese borde. Los menús no preguntan el margen. Para cambiarlo:

```bash
python3 translate_audios.py --from-scan --start-padding 0.20 --end-padding 0.25
```

Si la tanda ya estaba recortada, `Retomar donde se dejó` no vuelve a cortar esos MP3. Para que tomen el margen nuevo, elige `Empezar de nuevo`, o corrige y recorta cada archivo con `Corregir un archivo`. Abrir o revisar el SRT no alarga el MP3 ya recortado.

#### Devolver la tanda a Anki

Cuando la tanda esté bien, elige `La tanda quedó bien`. El programa pregunta:

| Opción | Qué hace |
| --- | --- |
| `Sí, devolver la tanda a Anki` | Devuelve cada recorte con el nombre original |
| `No, dejar los recortes en la carpeta de trabajo` | Anki no cambia |

Si aceptas y Anki sigue abierto, pide `Ya cerré Anki` o `Salir`. El lote espera a que el proceso de Anki no esté en marcha.

Al devolverla, en `collection.media` quedan:

```text
collection.media/
├── episode.mp3
└── episode_old.mp3
```

`episode.mp3` es el recorte nuevo. `episode_old.mp3` es el archivo anterior. La tarjeta sigue usando el mismo nombre. `_old` conserva la fecha del archivo anterior, porque el programa lo renombra.

Si ya existe `nombre_old.mp3`, el programa no lo pisa. Ese recorte se queda en la carpeta de trabajo. Para devolverlo después, mueve o renombra ese `_old` y vuelve a ejecutar el lote.

#### Qué debes ver

Arriba ves el panel del lote. Si no pasaste la carpeta, eliges el deck con las flechas. Después vienen la copia, los SRT de Whisper, el corte y el panel `Tanda recortada`, con el perfil, el deck, los marcados, los recortados y los omitidos. Si devuelves la tanda, al final aparece `Tanda devuelta a Anki`.

#### Resultado

Cada archivo de la tanda queda en la carpeta de trabajo de ese deck:

```text
edit-audio-anki/data/scan-batches/Ghost/Refold-English-1k-English-|-Transcription/
├── batch-progress.json
├── nombre.mp3
├── nombre.srt
└── output/
    └── nombre/
        └── nombre.mp3
```

Los nombres de carpeta cambian espacios y `::` por `-`, igual que en `scan-deck-silence`. El perfil y el deck reales salen de `scan-report.json`.

El MP3 y el SRT de trabajo sirven para revisar y corregir. El recorte que se escucha y se devuelve a Anki está en `output/<nombre>/<nombre>.mp3`. Ese recorte usa 0,10 s de margen antes y después de los tiempos del SRT, salvo que hayas arrancado con `--start-padding` y `--end-padding`. El `.srt` de la carpeta de trabajo sigue con los tiempos del habla.

Si aceptas devolver la tanda, el recorte también queda en `collection.media` con el nombre original, y el archivo anterior queda como `nombre_old.mp3`. Si eliges no devolverla, Anki no cambia.

#### Cómo retomar

1. Cierra Anki.
2. Activa el entorno de `edit-audio-anki` y ejecuta otra vez `--from-scan`.
3. Elige `Retomar donde se dejó`.
4. Los SRT y recortes ya hechos no se repiten. Si corregiste un SRT, usa `Corregir un archivo` para recortar solo ese MP3.

#### Si el lote falla

- **Sale `zsh: command not found: -Transcription`:** la ruta no iba entre comillas. El `|` del nombre lo parte zsh. Usa `--from-scan` sin ruta, o pon la carpeta entre comillas.
- **Sale `Faltan paquetes de Python: pysrt`:** activaste el entorno de `scan-deck-silence`. Entra a `edit-audio-anki` y ejecuta `source .venv/bin/activate`.
- **La carpeta no tiene `scan-report.json`:** pasaste la carpeta del perfil, como `data/Ghost/`. Entra a la carpeta del deck, o usa `--from-scan` sin ruta y elige con las flechas.
- **No hay carpetas con MP3 copiados:** vuelve a `scan-deck-silence` y copia los marcados.
- **Faltan MP3 copiados:** este flujo no copia desde Anki.
- **Un marcado no está en la carpeta del scan:** queda anotado y el resto sigue.
- **El recorte deja silencio o corta el habla:** corrige el SRT y recorta solo ese archivo.
- **Ya existe `nombre_old.mp3`:** ese archivo no se pisa. El recorte se queda en la carpeta de trabajo. Para devolverlo después, mueve o renombra ese `_old` y vuelve a ejecutar el lote.
- **Anki está abierto al devolver:** ciérralo y confirma.
- **Quieres repetir toda la tanda:** elige `Empezar de nuevo`. Eso no borra los audios de Anki.
- **Cambiaste el margen y los MP3 ya estaban recortados:** `Retomar donde se dejó` deja el corte anterior. Elige `Empezar de nuevo`, o recorta cada archivo con `Corregir un archivo`.

## 4. Salir del entorno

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

## 5. Opciones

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
| `--start-padding` | `0.10` | Segundos extra antes de cada corte del MP3. El SRT no cambia. Vale en el flujo guiado, en `--cut` y en `--from-scan` |
| `--end-padding` | `0.10` | Segundos extra después de cada corte del MP3. El SRT no cambia. Vale en el flujo guiado, en `--cut` y en `--from-scan` |
| `--zip` | — | Solo en `--cut`: crea el ZIP y no pregunta |
| `--no-zip` | — | Solo en `--cut`: no crea el ZIP y no pregunta |
| `--cut` | — | Corta con el MP3 y el SRT de `data/` |
| `--from-scan CARPETA` | — | Recorta la tanda de `scan-deck-silence`. Si omites la carpeta, eliges una con las flechas |

`--zip` y `--no-zip` no se pueden usar juntos. En `--cut`, si no pasas ninguno, el script pregunta `y` o `n`. Enter equivale a `y`. `--translator`, `--zip` y `--no-zip` se usan junto con `--cut`. El flujo guiado no los lee: el audio largo pregunta esas dos cosas con las flechas.

`--from-scan` no usa `--raw` ni `--output`. El lote escribe en `data/scan-batches/`.

El corte toma los tiempos del SRT y añade margen al MP3. Sin flags, deja 0,10 s a cada lado. El SRT sigue mostrando el habla. Los márgenes tienen que ser 0 o mayores. Con flags, pásalos al arrancar; el SRT de la revisión no muestra esos segundos extra.

Ejemplo con un segundo de margen al final:

```bash
python3 translate_audios.py --cut --end-padding 1
```

El mismo margen se puede pedir en el flujo de un solo archivo:

```bash
python3 translate_audios.py --start-padding 0.20 --end-padding 0.20
```

Y en el lote:

```bash
python3 translate_audios.py --from-scan --start-padding 0.20 --end-padding 0.20
```

## 6. Si algo falla

- **Faltan paquetes.** Activa `.venv` y ejecuta otra vez `python3 -m pip install -r requirements.txt`.
- **Falta ffmpeg o ffprobe.** Instálalos con `sudo apt install ffmpeg`.
- **Falta `python3`, `venv` o `pip`.** Instálalos con `sudo apt install python3 python3-venv python3-pip`.
- **El programa pide una terminal interactiva.** Ábrelo en una terminal normal, no desde un entorno sin teclado.
- **data vacío al cortar.** El script te lo dice. Copia el `.mp3` y el `.srt` y vuelve a lanzarlo con `--cut`.
- **Varios archivos sin pareja.** Iguala los nombres, sin la extensión.
- **El SRT no se lee.** Guárdalo como UTF-8.
- **Líneas sin traducción.** Con Google, el servicio a veces rechaza la petición. Con DeepL, revisa la clave y la conexión. Puedes volver a ejecutar el mismo audio: esa carpeta de `data/output_files/` se crea de nuevo.
- **Falta `deepl`.** Activa `.venv` y ejecuta `python3 -m pip install deepl`. Hace falta solo si eliges DeepL.
- **Sale `metadata_errors` al generar el SRT con Whisper.** Activa `.venv` y ejecuta `python3 -m pip install "av<19"`.
- **La primera ejecución de Whisper tarda.** Está descargando el modelo `small`. Espera a que termine. Las siguientes veces usa la copia local.
- **El nombre del MP3 de Anki no aparece.** Escribe otra parte del nombre. Si hay más de 30 coincidencias, escribe más letras.
- **Quieres ver otra vez el SRT.** En la pausa, elige `Volver a mostrar el SRT`.
- **El recorte corto deja silencio o corta el habla.** Corrige el SRT y elige repetir solo el corte. Si el silencio de inicio es menor de 0,30 s, el SRT puede empezar en 0 y el corte no lo quita. En ese caso corrige el tiempo de inicio del SRT y repite solo el corte.
- **Ya existe `nombre_old.mp3` al devolver el audio.** El programa no lo pisa. El recorte se queda en `data/output_files/`. Si quieres devolverlo, mueve o renombra ese `_old` y vuelve a ejecutar.
- **No encuentra el original en Anki al devolverlo.** El recorte se queda en `data/output_files/`. Comprueba el perfil y el nombre del archivo.
- **Anki sigue reproduciendo el audio viejo.** Cierra Anki del todo, vuelve a abrirlo y reproduce otra vez.
- **Elegiste no devolver el audio.** Anki no cambia. El recorte está en `data/output_files/`.
- **El audio largo salió en una sola línea o el corte partió una frase.** Corrige el SRT y elige repetir solo el corte.
- **Salió un MP3 con el nombre original y el programa preguntó si lo devolvías a Anki.** Esa ejecución fue audio corto. Vuelve a ejecutar y elige `Largo: cortar por líneas`.
- **El lote no encuentra la carpeta del scan.** Tiene que existir `scan-report.json` y los MP3 copiados. Pasa la carpeta del deck, no la del perfil. El uso completo está en [[#3. Lote desde scan-deck-silence]].
- **Sale `command not found: -Transcription`.** Pon la ruta entre comillas, o ejecuta `--from-scan` sin ruta.
- **Faltan paquetes al arrancar el lote.** Activa `edit-audio-anki/.venv`, no el entorno de `scan-deck-silence`.
- **Un recorte del lote quedó mal.** Corrige su SRT en `data/scan-batches/` y pide recortar solo ese archivo.
- **Ya existe `nombre_old.mp3` al devolver la tanda.** El programa no lo pisa. Ese recorte se queda en `data/scan-batches/`.
- **Quieres retomar el lote.** Ejecuta otra vez `--from-scan` con la misma carpeta y elige `Retomar donde se dejó`.

## 7. Archivos del proyecto

| Archivo | Para qué |
| --- | --- |
| `translate_audios.py` | Arranca los tres flujos |
| `translate_audios_compat.py` | Llama al mismo programa |
| `scan_batch.py` | El lote desde `scan-deck-silence` |
| `anki_media.py` | Busca perfiles, copia el MP3 y lo devuelve a Anki |
| `make_srt.py` | Crea el SRT con silencio o con Whisper |
| `cut_audio.py` | Recorta el audio corto o corta el largo por líneas |
| `translate_text.py` | Traduce con Google o DeepL |
| `anki_export.py` | Escribe el TSV y el ZIP |
| `terminal_ui.py` | Paneles y menús |
| `requirements.txt` | Paquetes de Python |
| `data/` | Entrada, resultados y lotes. No se sube a git, salvo los `.gitkeep` |
| `docs/` | Planes y notas de etapa |

`.venv/` se crea al instalar y no se sube a git.
