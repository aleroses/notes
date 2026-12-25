# Cómo usar edit-audio-anki

Esta guía es la referencia de uso e instalación de `edit-audio-anki`. Con ella puedes instalar lo necesario, arrancar el programa y seguir cada flujo sin abrir otro archivo.

Esta carpeta tiene estos flujos.

1. **Un audio de Anki.**  
	- `python3 edit_audio_anki.py`, luego `Un solo archivo` y `Anki`.
	- Copia el MP3 desde `collection.media/`, genera el SRT de trabajo y pausa para que revises.
	- Corta una línea o varias, y pregunta si copiar el resultado a Anki.
2. **Un audio que ya está en `data/`, o un lote de `data/batches/`.**  
	- El mismo comando `python3 edit_audio_anki.py`.
	- Un solo archivo se busca en `data/`. Varios archivos salen de `data/batches/`.
3. **Cortar un MP3 ya listo.**  
	- `python3 edit_audio_anki.py --cut`.
	- El `.mp3` va suelto en `data/`. El `.srt` es opcional: si falta, el programa lo genera.
4. **Lote desde scan-deck-silence.**  
	- `python3 edit_audio_anki.py --from-scan`.
	- Recorta los MP3 marcados de un deck. Si un clip parece tener varias frases, pregunta si deja el nombre original o lo parte.

Los resultados de un audio o de `--cut` aparecen en `data/output_files/`. El lote de `data/batches/` también deja el resultado ahí, dentro de la carpeta del lote: todos los MP3 cortados y un solo TSV. El lote de scan trabaja en `data/scan-batches/` y deja todos los MP3 juntos en `output/`, con un solo TSV.

Los planes y las notas de etapa siguen en `docs/`. El uso diario está en este README.

## Requisitos

Anki ya tiene que estar instalado y en uso, con un perfil y decks. Esta guía no instala Anki.

Hace falta:

- `python3`, `python3-venv` y `python3-pip`
- `ffmpeg` y `ffprobe`
- el códec `libmp3lame`, que viene con el ffmpeg de Ubuntu y Pop!_OS
- una terminal interactiva para el flujo guiado, para `--cut` y para el lote
- un perfil de Anki en `/home/ghost/.local/share/Anki2/`

Los comandos de instalación son para Pop!_OS, Ubuntu y otras derivadas de Debian.

En la terminal, las decisiones se eligen con las flechas y Enter. El nombre del MP3 se escribe para buscarlo. La clave de DeepL se escribe oculta y, después de la primera vez, el programa la reutiliza. `--translator`, `--zip` y `--no-zip` pueden saltarse parte de la pregunta de `--cut`.

## 1. Instalar

Abre una terminal. Primero clona el repositorio. Después instala lo necesario y comprueba que quedó listo.

### Clonar el repositorio

El remoto es `git@github.com:aleroses/notes.git`. La carpeta del programa queda en `anki/tools/edit-audio-anki`.

```bash
git clone git@github.com:aleroses/notes.git
cd notes/anki/tools/edit-audio-anki
```

Si el repositorio ya está en esta máquina, entra a esa carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
```

### Paquetes del sistema

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip ffmpeg
```

El paquete `ffmpeg` instala también `ffprobe`. El script usa ffmpeg para detectar el silencio y, en el corte, para partir el audio. Usa ffprobe para leer la duración. Hace falta el códec `libmp3lame`, que viene con el ffmpeg de Ubuntu y Pop!_OS.

### Entorno de esta carpeta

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
| `deepl` 2 o posterior | Traducir con DeepL, con clave de API |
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

### Pruebas unitarias

Con el entorno activado:

```bash
python3 -m unittest discover -s tests -v
```

Esas pruebas comprueban el margen, el TSV, el ZIP, la búsqueda del MP3, la copia a Anki, el menú de archivos extra y el comando. No abren los menús ni usan Whisper. La prueba manual de cada flujo está en `docs/TEST-flows.md`.

## 2. Flujos del uso de la herramienta

Para arrancar después de instalar y con el entorno activado, elige un flujo:

```bash
# Un audio, o un lote de data/batches
python3 edit_audio_anki.py
# Cortar un MP3 ya listo
python3 edit_audio_anki.py --cut
# Lote desde scan-deck-silence
python3 edit_audio_anki.py --from-scan
```

El comando actual es `python3 edit_audio_anki.py`. `translate_audios.py` y `translate_audios_compat.py` siguen arrancando el mismo programa.

Sin flags, los tres comandos cortan con **0,15 s antes** del inicio del SRT y **0,20 s después** del final. El `.srt` sigue con los tiempos del habla. El margen se aplica al cortar el MP3.

Para otro margen, pasa las flags al arrancar:

```bash
python3 edit_audio_anki.py --start-padding 0.20 --end-padding 0.25
python3 edit_audio_anki.py --cut --start-padding 0.20 --end-padding 0.25
python3 edit_audio_anki.py --from-scan --start-padding 0.20 --end-padding 0.25
```

Los menús no preguntan el margen.

### 1. Un audio de Anki

Este flujo copia un MP3 desde Anki. No usa `Ya está en data`.

Con el entorno activado:

```bash
python3 edit_audio_anki.py
```

#### Pasos

```mermaid
flowchart TD
    A[Ejecutas python3 edit_audio_anki.py] --> B[Un solo archivo]
    B --> C[Anki]
    C --> D[Eliges perfil y escribes parte del nombre]
    D --> E[Copia el MP3 a data]
    E --> F[Whisper genera el SRT de trabajo]
    F --> G[Pausa: abres el MP3 y el SRT]
    G --> H[Menú: TSV, TSV + traducción, ZIP o Nada]
    H --> I[Corta una línea o varias]
    I --> J{¿El corte quedó bien?}
    J -->|No| K[Corriges el SRT y repites solo el corte]
    K --> J
    J -->|Sí| L{¿Copio el audio a collection.media/?}
    L -->|No| M[El corte se queda en data/output_files]
    L -->|Sí| N[Copia a collection.media]
```

Elige `Un solo archivo` y después `Anki`. El programa lista los perfiles y eliges uno con las flechas. Para encontrar el MP3 basta una parte del nombre, por ejemplo `No Big Deal`. Si hay varias coincidencias, eliges el archivo con las flechas. Si hay más de 30, escribe más letras. Los perfiles salen de `/home/ghost/.local/share/Anki2/`. Hoy en esta máquina aparece `Ghost`. El archivo de Anki no se borra al copiarlo.

El programa siempre genera un SRT de trabajo con Whisper. Si `data/` ya tenía un `.srt`, muestra el anterior y el nuevo, y eliges cuál usar. En la pausa abres `data/<nombre>.mp3` y `data/<nombre>.srt`. Si el texto o los tiempos no están bien, corriges el SRT, lo guardas y eliges `Continuar`.

Después de la pausa aparece el menú `TSV: oración original y [sound:archivo.mp3]`, `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]`, `ZIP: todo en un comprimido` y `Nada: solo los MP3 cortados`. Eliges una opción con las flechas y Enter. Si eliges `TSV + traducción` o `ZIP`, la traducción va en la segunda columna.

Si el corte no quedó bien, corriges el SRT y eliges `Repetir solo el corte`. No hace falta ejecutar el comando otra vez. Esa repetición no vuelve a preguntar ese menú.

#### Cómo se arma el SRT

El SRT guarda el texto y los tiempos del habla. El margen del corte no entra en ese archivo.

1. Whisper transcribe el texto en inglés.
2. ffmpeg marca el inicio y el fin del habla, con ruido `-40dB` y un silencio mínimo de `0,30` s.
3. Si no hay una pausa interna de `0,45` s o más, el SRT queda en una línea.
4. Si hay una pausa interna de `0,45` s o más, cada tramo de habla es una línea.

`--source` y `--target` cambian la traducción. No cambian el idioma de Whisper.

Una pausa más corta que `0,45` s no parte el audio. El inicio de la primera línea y el final de la última se alinean con el habla. Si Whisper no saca texto, el SRT usa el nombre del MP3.

Ejemplo de un audio de una frase:

| | |
| --- | --- |
| Archivo | `data/ES_EN1K_sweat_sentence.srt` |
| Inicio del habla | `00:00:00,402` |
| Fin del habla | `00:00:01,486` |
| Texto | `You're not even sweating` |

Esos `0,402` s y `1,486` s son el habla. El corte del MP3 usa esos tiempos más el margen. El cálculo está en [[#Margen del corte]].

#### Margen del corte

El SRT marca el habla. El corte toma esos tiempos y añade margen al MP3. El `.srt` no cambia.

En el inicio, el extra va **antes** del habla, así que el corte empieza más temprano: se resta. En el final, el extra va **después** del habla, así que el corte termina más tarde: se suma.

```text
0 s -------- habla empieza -------- habla termina -------- fin del MP3
                 1,447 s                 3,868 s

Sin flags, margen 0,15 s antes y 0,20 s después:
            corte empieza          corte termina
               1,297 s                4,068 s
            (1,447 − 0,15)         (3,868 + 0,20)
```

| Flag | Por defecto | Ejemplo de esta sección | Qué añade al MP3 |
| --- | --- | --- | --- |
| `--start-padding` | `0.15` | `0.20` | Segundos antes del inicio del SRT |
| `--end-padding` | `0.20` | `0.25` | Segundos después del final del SRT |

Si el SRT dice `00:00:01,447 --> 00:00:03,868`:

| | Sin flags | Con `--start-padding 0.20 --end-padding 0.25` |
| --- | --- | --- |
| Inicio del SRT | 1,447 s | 1,447 s |
| Fin del SRT | 3,868 s | 3,868 s |
| Inicio del corte | **1,297 s** (`1,447 − 0,15`) | **1,247 s** (`1,447 − 0,20`) |
| Fin del corte | **4,068 s** (`3,868 + 0,20`) | **4,118 s** (`3,868 + 0,25`) |

Si el archivo empieza o acaba antes, el corte se queda en ese borde. Ese margen vale para una línea y para cada línea de un audio partido.

Si el corte ya se hizo, hay que cortar otra vez para que tome un margen nuevo. Abrir o revisar el SRT no alarga el MP3 ya recortado.

#### Menú de archivos extra, traducción y ZIP

El menú pide una sola opción. Te mueves con las flechas y confirmas con Enter.

El TSV no lleva id ni cabecera. Cada fila tiene la oración original, la traducción y `[sound:archivo.mp3]`. Si no pides traducción, la columna del medio queda vacía.

| Opción | Qué crea |
| --- | --- |
| `TSV: oración original y [sound:archivo.mp3]` | El TSV, sin traducir y sin ZIP |
| `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]` | El TSV, pregunta Google o DeepL, y no crea ZIP |
| `ZIP: todo en un comprimido` | El TSV traducido y un ZIP con los MP3 y el TSV. Pregunta Google o DeepL |
| `Nada: solo los MP3 cortados` | Ningún archivo extra. Solo quedan los MP3 cortados |

- `Google`: usa internet y no pide clave.
- `DeepL`: pide la clave y no la muestra mientras la escribes. La primera vez la guarda en `.deepl_key`, un archivo local que Git ignora. Las siguientes traducciones la reutilizan y no la vuelven a pedir. Si en esa terminal ya existe `DEEPL_API_KEY`, el programa usa esa clave. Para cambiarla, borra `.deepl_key` o define otra `DEEPL_API_KEY`.

#### Copiar el corte a Anki

Si el corte quedó bien, el programa pregunta si copiarlo a `collection.media/`. Cierra Anki antes. Si Anki sigue abierto, pide `Ya cerré Anki` o `Salir`, y no copia hasta que Anki esté cerrado.

La copia no mueve el corte de trabajo. Ese archivo se queda en la carpeta de trabajo.

Si el nombre no existe en `collection.media/`, lo copia como archivo nuevo. Si el nombre ya existe, el actual pasa a `nombre_old.mp3` y el corte queda con el nombre original:

```text
collection.media/
├── episode.mp3
└── episode_old.mp3
```

`episode.mp3` es el corte nuevo. `episode_old.mp3` es el archivo anterior. La tarjeta sigue usando el mismo nombre. `_old` conserva la fecha del archivo anterior, porque el programa lo renombra.

Si ya existe `nombre_old.mp3`, el programa avisa y pregunta si lo reemplaza o si lo dejas para hacerlo a mano. Si eliges dejarlo, Anki no cambia.

Los archivos `Line_0001`, `Line_0002`, etc. se copian con ese nombre. Crear las tarjetas queda fuera de este programa.

Si Anki sigue reproduciendo el audio viejo, ciérralo del todo, vuelve a abrirlo y reproduce otra vez.

#### Qué debes ver

Hoy el panel dice que copia el audio, genera el SRT con Whisper y corta una o varias líneas. Pregunta `¿Qué quieres procesar?` y después `¿De dónde viene el audio?`. Ya no pregunta si el audio es corto o largo, ni si el SRT sale del silencio o de Whisper.

Después de copiar, genera el SRT, pausa para revisar, muestra `¿Qué quieres crear?` y corta. En esa pregunta te mueves con las flechas y confirmas con Enter. Si el corte quedó bien, pregunta `¿Copio el audio a Anki?`.

Esta captura es de una corrida de un audio desde Anki. Se eligió `Nada: solo los MP3 cortados`. El SRT quedó en una línea y el MP3 cortado quedó suelto en `data/output_files/`.

![Terminal de un audio desde Anki](img/un-audio-anki.png)

#### Resultado

Una línea, sin TSV y sin ZIP, deja el MP3 suelto:

```text
data/
└── output_files/
    └── episode.mp3
```

Si hay TSV, ZIP o varias líneas, todo va dentro de una carpeta:

```text
data/
└── output_files/
    └── episode/
        ├── episode.mp3
        └── episode_anki.tsv
```

Varias líneas dejan `episode_Line_0001.mp3`, `episode_Line_0002.mp3`, etc. El original de `data/` se queda.

### 2. Un audio de data, o un lote de data/batches

Este flujo no copia desde Anki al empezar. Usa archivos que ya están en la carpeta del programa.

```bash
python3 edit_audio_anki.py
```

#### Un solo archivo de data

Elige `Un solo archivo` y después `Ya está en data`. El MP3 tiene que estar suelto en `data/`. El programa genera el SRT de trabajo, pausa, muestra el menú de archivos extra y corta. Al final pregunta si copiar el resultado a Anki. Como el audio no vino de Anki, pide el perfil.

```mermaid
flowchart TD
    A[Dejas el MP3 suelto en data] --> B[Un solo archivo y Ya está en data]
    B --> C[El SRT de trabajo queda en data]
    C --> D[Pausa, menú de extras y corte]
    D --> E[El resultado queda en data/output_files]
    E --> F{¿Copiar a collection.media/?}
    F -->|No| G[El corte se queda en data/output_files]
    F -->|Sí| H[Pide el perfil y copia a collection.media]
```

#### Varios archivos

Elige `Varios archivos`. El programa mira `data/batches/`, no los MP3 sueltos de `data/`.

| Qué hay en `data/batches/` | Qué hace |
| --- | --- |
| Carpetas con MP3, y ningún MP3 suelto | Lista las carpetas y eliges una con las flechas |
| Solo MP3 sueltos, sin carpetas | Avisa y trabaja con esos MP3. El nombre del lote es `batches` |
| Carpetas y MP3 sueltos a la vez | Pide ordenar la carpeta y espera Enter. Después vuelve a revisarla |
| Ningún MP3 | Avisa y no corta |

#### Dónde van los archivos del lote

`data/batches/` es la entrada. Ahí copias tú los MP3 originales. El programa no mueve esos MP3. El SRT de trabajo también queda ahí, al lado de cada MP3.

`data/output_files/` es la salida. Ahí el programa escribe los MP3 cortados, el TSV y, si lo pediste, el ZIP.

| Cómo dejas los MP3 | Nombre del lote | Dónde queda el resultado |
| --- | --- | --- |
| Sueltos en `data/batches/`, sin carpetas | `batches` | `data/output_files/batches/` |
| Dentro de una carpeta, por ejemplo `data/batches/lesson/` | `lesson` | `data/output_files/lesson/` |

`data/output_files/batches/` solo aparece cuando el lote eran MP3 sueltos. No copies ahí los MP3 que quieres procesar. Esos van en `data/batches/`.

```mermaid
flowchart TD
    A[Copias los MP3 a data/batches] --> B[Varios archivos]
    B --> C{¿Qué hay en data/batches?}
    C -->|Carpetas| D[Eliges data/batches/lesson]
    C -->|MP3 sueltos| E[El lote se llama batches]
    C -->|Las dos cosas| F[Ordenas y pulsas Enter]
    F --> C
    D --> G[El SRT queda junto al MP3 original]
    E --> G
    G --> H[Pausa, menú de extras y corte]
    H --> I{¿De dónde salió el lote?}
    I -->|Carpeta lesson| J[Resultado en data/output_files/lesson]
    I -->|MP3 sueltos| K[Resultado en data/output_files/batches]
    J --> L{¿Copiar a collection.media/?}
    K --> L
    L -->|No| M[Los cortes se quedan en la carpeta de salida]
    L -->|Sí| N[Pide el perfil y copia a collection.media]
```

Cada archivo genera su SRT de trabajo. Si ya tenía `.srt`, muestra el anterior y el nuevo. Después hay una pausa para revisar el lote. El menú de archivos extra se pregunta una vez para todo el lote. Cada archivo se corta según su propio SRT: una línea o varias.

El resultado queda en `data/output_files/<nombre del lote>/`. Todos los MP3 cortados van juntos en esa carpeta. No se crea una subcarpeta por cada audio. Si pediste TSV, hay un solo archivo, `<nombre del lote>_anki.tsv`, con los textos de todos los MP3 del lote. Si un audio tiene varias líneas, sus cortes se llaman `<nombre>_Line_0001.mp3`, `<nombre>_Line_0002.mp3`, etc. Si pediste ZIP, hay un solo comprimido, `<nombre del lote>_package.zip`, con todos los MP3 y el TSV.

Si el lote eran MP3 sueltos de `data/batches/`, el nombre del lote es `batches`:

```text
data/
└── output_files/
    └── batches/
        ├── 1 - You can get ahead in life by working hard.mp3
        ├── 1 - The spaceship will blast off in 30 minutes.mp3
        ├── 1-The-commercial-was-aimed-at-children-ages-4-8-years-old.mp3
        └── batches_anki.tsv
```

Los resultados no se escriben dentro de `data/batches/`. Esa carpeta es la entrada. Si los cortes quedaran ahí, la siguiente corrida podría tomarlos como audios nuevos. Por eso el lote usa `data/output_files/<nombre del lote>/`, no otra carpeta dentro de `batches`.

El lote no pregunta si cada corte quedó bien. Si uno quedó mal, corrige su SRT y vuelve a lanzar el lote, o corta ese MP3 con `--cut`.

Al terminar, pregunta si copiar los cortes a Anki. Si aceptas, pide el perfil.

`Varios archivos` lee siempre `data/batches/`. `--raw` no cambia esa carpeta.

#### Qué debes ver en un lote de MP3 sueltos

Esta corrida usó tres MP3 sueltos en `data/batches/`, sin subcarpetas. El programa avisó que no había carpetas y trabajó con esos MP3. Cada archivo generó su SRT de una línea. Después hubo una pausa para revisar el lote.

![Lote de MP3 sueltos en data/batches, con los SRT y la pausa de revisión](img/lote-batches-sueltos-srt.png)

Después de `Continuar` se eligió `TSV + traducción` y DeepL. En esa corrida la clave se pidió una sola vez para todo el lote. La captura todavía muestra un TSV por archivo y el aviso antiguo de que la clave solo vivía en esa ejecución. Ahora el lote deja un solo TSV, `batches_anki.tsv`, y la clave se guarda para las siguientes traducciones.

![Lote traducido con DeepL. La captura es anterior al TSV único](img/lote-batches-sueltos-deepl.png)

Al terminar, el lote quedó en `data/output_files/batches`. Se eligió copiar los cortes a Anki, con el perfil `Ghost`. Se copiaron 3 archivos y los recortes de trabajo se quedaron. La captura todavía muestra la salida anterior, con una carpeta por audio. Ahora todos los MP3 y el TSV único quedan juntos en `data/output_files/batches/`.

![Lote copiado a Anki después de traducir los tres archivos](img/lote-batches-sueltos-anki.png)

### 3. Cortar un MP3 ya listo

Este flujo no copia desde Anki al empezar. El `.srt` es opcional. Si `data/` tiene varios MP3 sueltos, `--cut` los procesa todos.

`--cut` no hace la pausa de revisión del flujo guiado y no pregunta si el corte quedó bien. Si el SRT está mal, corrígelo y vuelve a lanzar `--cut`.

Con el entorno activado:

```bash
python3 edit_audio_anki.py --cut
```

También puedes señalar el MP3, con o sin SRT:

```bash
python3 edit_audio_anki.py --cut episode.mp3
python3 edit_audio_anki.py /ruta/episode.mp3 /ruta/episode.srt
```

#### Poner los archivos en data

Copia el `.mp3` suelto en `/home/ghost/Documents/notes/anki/tools/edit-audio-anki/data/`, no dentro de una subcarpeta. Si ya tienes el `.srt`, ponlo al lado, en UTF-8.

```text
edit-audio-anki/
└── data/
    ├── episode.mp3
    ├── episode.srt
    └── output_files/
```

| Caso | Qué hace el programa |
| --- | --- |
| Un solo `.mp3` y un solo `.srt` | Usa los dos, aunque el nombre no coincida |
| Un `.mp3` sin `.srt` | Genera el SRT con Whisper, lo muestra y sigue |
| Varios audios | Empareja por el mismo nombre. Si falta el `.srt`, lo genera |
| Un archivo `nombre.generated.srt` o `.nombre.generated.srt` | No lo toma como subtítulo |
| Subcarpetas de `data/` | No las lee |
| `data/output_files/` | No lo usa como entrada |
| `data/batches/` | No lo usa `--cut`. Ese lote se abre con `python3 edit_audio_anki.py` |

#### Pasos

```mermaid
flowchart TD
    A[Dejas el MP3 en data] --> B[Ejecutas python3 edit_audio_anki.py --cut]
    B --> C{¿Hay SRT?}
    C -->|No| D[Whisper genera el SRT]
    C -->|Sí| E[Usa ese SRT]
    D --> F[Menú: TSV, TSV + traducción, ZIP o Nada]
    E --> F
    F --> G[Corta una línea o varias]
    G --> H{¿Copiar a collection.media/?}
    H -->|No| I[El corte se queda en data/output_files]
    H -->|Sí| J[Pide el perfil y copia a collection.media]
```

Sin flags, aparece el menú `TSV: oración original y [sound:archivo.mp3]`, `TSV + traducción: oración original, traducción al español y [sound:archivo.mp3]`, `ZIP: todo en un comprimido` y `Nada: solo los MP3 cortados`. Eliges una opción con las flechas y Enter. Si pasas a la vez `--translator` y `--zip` o `--no-zip`, no muestra ese menú y escribe el TSV.

```bash
python3 edit_audio_anki.py --cut --translator none --no-zip
python3 edit_audio_anki.py --cut --translator google --zip
python3 edit_audio_anki.py --cut --translator deepl
```

| Traducción | Qué hace |
| --- | --- |
| `none` | No traduce. La columna en español queda vacía |
| `google` | Google Translate, sin clave. Usa internet |
| `deepl` | DeepL. Pide la clave y no la muestra mientras la escribes |

La primera vez que eliges DeepL, el programa pide la clave y la guarda en `.deepl_key`. Ese archivo se queda en esta carpeta, Git lo ignora y no se sube. Las siguientes ejecuciones reutilizan esa clave y no la vuelven a pedir. Si en esa terminal ya existe `DEEPL_API_KEY`, el script usa esa clave. No pongas la clave en el comando, porque el historial de la terminal sí puede conservarla. Para dejar de usarla, borra `.deepl_key`.

`--zip` y `--no-zip` no se pueden usar juntos. Si falta `--translator` o la flag del ZIP, todavía puede aparecer el menú de archivos extra.

El margen de `--cut` es el mismo de [[#Margen del corte]].

#### Resultado

Si el SRT tiene una sola línea y no pediste TSV ni ZIP, queda `data/output_files/<nombre>.mp3` suelto. Si el SRT tiene varias líneas, o pediste TSV o ZIP, todo va en `data/output_files/<nombre>/`.

Con `--translator none --no-zip`, `--cut` crea el TSV, así que el resultado queda en carpeta.

El TSV no lleva cabecera. Las columnas son:

| Columna | Contenido |
| --- | --- |
| 1 | Texto del subtítulo |
| 2 | Traducción al español |
| 3 | Audio para Anki, con la forma `[sound:episode.mp3]` o `[sound:episode_Line_0001.mp3]` |

Si creaste el ZIP, dentro van los MP3 en una carpeta `output_files/` y el TSV en la raíz del paquete. Si el ZIP va sin TSV, lleva solo los MP3.

Si una línea no se puede traducir, el MP3 se corta igual y la celda en español queda vacía.

Al terminar, pregunta si copiar el resultado a `collection.media/`. Como `--cut` no copia desde Anki al empezar, pide el perfil. Las reglas de la copia son las de [[#Copiar el corte a Anki]].

### 4. Lote desde scan-deck-silence

Anki tiene que estar cerrado y sin cambios. `scan-deck-silence.py` abre la colección para leerla. Si abres Anki mientras ese programa sigue abierto o en ejecución, Anki muestra `Anki was unable to open your collection file` y `anki.errors.DBError: Anki already open, or media currently syncing`. Cierra `scan-deck-silence.py` y vuelve a abrir Anki. La colección no está dañada: no hace falta Open Backup.

Este flujo recorta los MP3 que `scan-deck-silence` marcó en un deck. Usa el SRT de trabajo, el menú de archivos extra y la copia a Anki. No modifica `scan-deck-silence` y no copia MP3 desde Anki al empezar. El lote solo arranca con `--from-scan`.

Con el entorno de `edit-audio-anki` activado, lo más simple es no escribir la ruta. El programa lista las carpetas de `../scan-deck-silence/data/` que tengan `scan-report.json` y MP3 copiados, y eliges una con las flechas:

```bash
python3 edit_audio_anki.py --from-scan
```

Si pasas la carpeta, ponla entre comillas. El nombre lleva `|`, y zsh lo toma como tubería si no hay comillas:

```bash
python3 edit_audio_anki.py --from-scan '../scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription'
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

El avance se guarda en `batch-progress.json`, archivo por archivo.

```mermaid
flowchart TD
    A[Ejecutas python3 edit_audio_anki.py --from-scan] --> B[Eliges la carpeta del deck]
    B --> C{¿La tanda ya tiene avance?}
    C -->|Sí| D{¿Retomar, empezar de nuevo o salir?}
    C -->|No| E[Copia los MP3 marcados a data/scan-batches]
    D -->|Retomar| E
    D -->|Empezar de nuevo| E
    D -->|Salir| F[No cambia nada]
    E --> G[Genera el SRT de trabajo]
    G --> H{¿Varias frases?}
    H -->|No| I[Deja el nombre original]
    H -->|Sí| J[Pausa y pregunta: nombre original o Line_0001]
    I --> K[Menú de archivos extra y corte]
    J --> K
    K --> L[Escuchas los recortes de data/scan-batches]
    L --> M{¿La tanda quedó bien?}
    M -->|Corregir un archivo| N[Corriges el SRT y repites solo ese corte]
    N --> L
    M -->|Parar y guardar| O[Anki no cambia]
    M -->|Sí| P{¿Copiar los cortes a collection.media/?}
    P -->|No| Q[Los recortes se quedan en data/scan-batches]
    P -->|Sí| R[Copia a collection.media]
```

Si esa tanda ya tenía avance, el menú ofrece:

| Opción | Qué hace |
| --- | --- |
| `Retomar donde se dejó` | Sigue sin repetir los SRT y recortes ya hechos |
| `Empezar de nuevo` | Borra solo la carpeta de trabajo de ese deck. Anki y `scan-deck-silence` se quedan igual |
| `Salir` | Aparece solo si cada archivo ya volvió a Anki o quedó con error. No cambia nada |

Whisper tarda. Un clip de una frase conserva el nombre original. Si un clip parece tener varias frases, el programa avisa, pide escuchar el audio original y pregunta con flechas:

| Opción | Qué hace |
| --- | --- |
| `Dejarlo con el nombre original` | Corta un solo MP3, desde el inicio de la primera línea hasta el final de la última |
| `Partirlo en Line_0001, Line_0002, etc.` | Deja un MP3 por línea, con esos nombres |

Después muestra el menú de archivos extra una vez para la tanda. Cuando termina el corte, abre `output/` y escucha. Todos los MP3 están juntos en esa carpeta. Si pediste TSV, hay un solo archivo con los textos de toda la tanda. Los originales de Anki siguen igual hasta que aceptes copiar.

Después de escuchar, el menú ofrece `La tanda quedó bien`, `Corregir un archivo` o `Parar y guardar`. Si uno quedó mal, elige `Corregir un archivo`, escribe el nombre o una parte, corrige el SRT y pide repetir solo ese corte. Si el SRT corregido tiene varias líneas, vuelve a preguntar si dejas el nombre original o partes el clip.

Si eliges `Parar y guardar`, el avance queda escrito y Anki no cambia. Más tarde ejecutas otra vez `--from-scan` y eliges `Retomar donde se dejó`.

#### Cómo se arma el SRT del lote

El lote genera el mismo SRT de trabajo que el flujo de un audio. Una pausa interna de `0,45` s o más deja varias líneas. Si un MP3 ya tenía SRT en la carpeta de trabajo, muestra el anterior y el nuevo, y eliges cuál usar.

El margen del corte no entra en el SRT. El cálculo está en [[#Margen del corte]].

#### Copiar la tanda a Anki

Cuando la tanda esté bien, elige `La tanda quedó bien`. El programa pregunta:

| Opción | Qué hace |
| --- | --- |
| `Sí, copiar los cortes a Anki` | Copia cada recorte a `collection.media/` |
| `No, dejarlos en la carpeta de trabajo` | Anki no cambia |

Si aceptas y Anki sigue abierto, pide `Ya cerré Anki` o `Salir`. El lote espera a que Anki esté cerrado.

Si el nombre ya existe, el original pasa a `nombre_old.mp3`. Si el nombre no existe, el recorte se copia como archivo nuevo. Si partiste un clip, se copian `Line_0001`, `Line_0002`, etc. con ese nombre. Si ya existe `nombre_old.mp3`, avisa y pregunta si se reemplaza o se deja para hacerlo a mano. La copia no mueve el recorte de trabajo.

#### Qué debes ver

Arriba ves el panel del lote. Si no pasaste la carpeta, eliges el deck con las flechas. Después vienen la copia, los SRT de trabajo, el aviso si hay varias frases, el menú de archivos extra, el corte y el panel `Tanda recortada`. Si copias la tanda, al final aparece el panel de la tanda copiada a Anki.

#### Resultado

El resultado queda en la carpeta de trabajo de ese deck. Todos los MP3 cortados van juntos en `output/`. No se crea una subcarpeta por cada audio. Si pediste TSV, hay un solo archivo, `<nombre de la carpeta del deck>_anki.tsv`, con los textos de todos los MP3. Si un audio tiene varias líneas y lo partes, sus cortes se llaman `<nombre>_Line_0001.mp3`, `<nombre>_Line_0002.mp3`, etc. Si pediste ZIP, hay un solo comprimido, `<nombre de la carpeta del deck>_package.zip`.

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

Los nombres de carpeta cambian espacios y `::` por `-`, igual que en `scan-deck-silence`. El perfil y el deck reales salen de `scan-report.json`.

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
- **Ya existe `nombre_old.mp3`:** el programa avisa y pregunta si lo reemplaza o lo dejas para hacerlo a mano.
- **Anki está abierto al copiar:** ciérralo y confirma.
- **Quieres repetir toda la tanda:** elige `Empezar de nuevo`. Eso no borra los audios de Anki.
- **Cambiaste el margen y los MP3 ya estaban recortados:** `Retomar donde se dejó` deja el corte anterior. Elige `Empezar de nuevo`, o recorta cada archivo con `Corregir un archivo`.

## 3. Salir del entorno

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

## 4. Opciones

```bash
python3 edit_audio_anki.py --help
```

| Opción | Por defecto | Qué cambia |
| --- | --- | --- |
| `--raw CARPETA` | `data/` | Carpeta de entrada. En un solo archivo, ahí copia el MP3 de Anki y busca el audio. En `--cut`, ahí busca el MP3 y el SRT. `Varios archivos` sigue leyendo `data/batches/` |
| `--output CARPETA` | `data/output_files/` | Dónde escribe el resultado del corte |
| `--translator` | pregunta | Solo en `--cut`: `none`, `google` o `deepl`. Si también pasas `--zip` o `--no-zip`, no muestra el menú de archivos extra |
| `--source` | `en` | Idioma del subtítulo |
| `--target` | `es` | Idioma de la traducción |
| `--start-padding` | `0.15` | Segundos extra antes de cada corte del MP3. El SRT no cambia. Vale en el flujo guiado, en `--cut` y en `--from-scan` |
| `--end-padding` | `0.20` | Segundos extra después de cada corte del MP3. El SRT no cambia. Vale en el flujo guiado, en `--cut` y en `--from-scan` |
| `--zip` | — | Solo en `--cut`: crea el ZIP y no pregunta esa parte |
| `--no-zip` | — | Solo en `--cut`: no crea el ZIP y no pregunta esa parte |
| `--cut` | — | Corta los MP3 de `data/`. El SRT es opcional |
| `--from-scan CARPETA` | — | Recorta la tanda de `scan-deck-silence`. Si omites la carpeta, eliges una con las flechas |

`--zip` y `--no-zip` no se pueden usar juntos. `--translator`, `--zip` y `--no-zip` se usan junto con `--cut`. El flujo guiado pregunta el menú de archivos extra y no lee esas flags.

`--from-scan` no usa `--raw` ni `--output`. El lote escribe en `data/scan-batches/`.

El corte toma los tiempos del SRT y añade margen al MP3. Sin flags, deja 0,15 s antes y 0,20 s después. El SRT sigue mostrando el habla. Los márgenes tienen que ser 0 o mayores. Con flags, pásalos al arrancar; el SRT de la revisión no muestra esos segundos extra.

Ejemplo con un segundo de margen al final:

```bash
python3 edit_audio_anki.py --cut --end-padding 1
```

## 5. Si algo falla

- **Faltan paquetes.** Activa `.venv` y ejecuta otra vez `python3 -m pip install -r requirements.txt`.
- **Falta ffmpeg o ffprobe.** Instálalos con `sudo apt install ffmpeg`.
- **Falta `python3`, `venv` o `pip`.** Instálalos con `sudo apt install python3 python3-venv python3-pip`.
- **El programa pide una terminal interactiva.** Ábrelo en una terminal normal, no desde un entorno sin teclado.
- **data vacío al cortar.** El script te lo dice. Copia el `.mp3` y vuelve a lanzarlo con `--cut`.
- **Varios archivos sin pareja.** Si falta el SRT, `--cut` lo genera. Un SRT con otro nombre no se empareja: el programa crea uno nuevo para ese MP3.
- **`--cut` procesó más de un audio.** Ese comando corta todos los MP3 sueltos de `data/`. Deja solo el que quieres cortar, o pasa el MP3 en el comando.
- **El SRT no se lee.** Guárdalo como UTF-8.
- **Líneas sin traducción.** Con Google, el servicio a veces rechaza la petición. Con DeepL, revisa la clave y la conexión. Puedes volver a ejecutar el mismo audio.
- **DeepL sigue usando una clave vieja.** Borra `.deepl_key` y vuelve a ejecutar. El programa pedirá la clave otra vez.
- **Falta `deepl`.** Activa `.venv` y ejecuta `python3 -m pip install -r requirements.txt`. Hace falta solo si eliges DeepL.
- **Sale `module 'deepl' has no attribute 'Translator'`.** DeepL 2 quitó `Translator` y usa `DeepLClient`. Este programa ya llama a `DeepLClient`. Si el error sigue, activa `.venv` y ejecuta `python3 -m pip install -r requirements.txt`.
- **Sale `metadata_errors` al generar el SRT con Whisper.** Activa `.venv` y ejecuta `python3 -m pip install "av<19"`.
- **La primera ejecución de Whisper tarda.** Está descargando el modelo `small`. Espera a que termine. Las siguientes veces usa la copia local.
- **El nombre del MP3 de Anki no aparece.** Escribe otra parte del nombre. Si hay más de 30 coincidencias, escribe más letras.
- **Quieres ver otra vez el SRT.** En la pausa, elige `Volver a mostrar el SRT`.
- **El corte deja silencio o corta el habla.** Corrige el SRT y elige repetir solo el corte. Si el silencio de inicio es menor de 0,30 s, el SRT puede empezar en 0 y el corte no lo quita. En ese caso corrige el tiempo de inicio del SRT y repite solo el corte.
- **Ya existe `nombre_old.mp3` al copiar.** El programa avisa y pregunta si lo reemplaza o lo dejas para hacerlo a mano.
- **Anki sigue reproduciendo el audio viejo.** Cierra Anki del todo, vuelve a abrirlo y reproduce otra vez.
- **Elegiste no copiar el corte.** Anki no cambia. El corte está en la carpeta de trabajo.
- **El audio salió en una sola línea o el corte partió una frase.** Corrige el SRT y elige repetir solo el corte. Una pausa interna de 0,45 s o más es la que parte el audio.
- **`data/batches/` tiene carpetas y MP3 sueltos a la vez.** Ordena la carpeta y pulsa Enter.
- **El lote no encuentra la carpeta del scan.** Tiene que existir `scan-report.json` y los MP3 copiados. Pasa la carpeta del deck, no la del perfil. El uso completo está en [[#4. Lote desde scan-deck-silence]].
- **Sale `command not found: -Transcription`.** Pon la ruta entre comillas, o ejecuta `--from-scan` sin ruta.
- **Faltan paquetes al arrancar el lote.** Activa `edit-audio-anki/.venv`, no el entorno de `scan-deck-silence`.
- **Un recorte del lote quedó mal.** Corrige su SRT en `data/scan-batches/` y pide recortar solo ese archivo.
- **Quieres retomar el lote.** Ejecuta otra vez `--from-scan` con la misma carpeta y elige `Retomar donde se dejó`.

## 6. Archivos del proyecto

| Archivo | Para qué |
| --- | --- |
| `edit_audio_anki.py` | Arranca los flujos |
| `translate_audios.py` | Código del programa. También arranca, por compatibilidad |
| `translate_audios_compat.py` | Llama al mismo programa |
| `scan_batch.py` | El lote desde `scan-deck-silence` |
| `anki_media.py` | Busca perfiles, copia el MP3 y copia el corte a Anki |
| `make_srt.py` | Crea el SRT de trabajo con Whisper |
| `cut_audio.py` | Recorta una línea o corta varias líneas |
| `translate_text.py` | Traduce con Google o DeepL |
| `anki_export.py` | Escribe el TSV y el ZIP |
| `terminal_ui.py` | Paneles y menús |
| `requirements.txt` | Paquetes de Python |
| `data/` | Entrada, resultados y lotes. No se sube a git, salvo los `.gitkeep` |
| `data/batches/` | Entrada de `Varios archivos`: MP3 originales y SRT de trabajo |
| `data/output_files/` | Resultados de un audio, de `--cut` y del lote de `data/batches/` |
| `data/scan-batches/` | Trabajo del lote de `scan-deck-silence` |
| `tests/` | Pruebas unitarias |
| `docs/` | Planes, notas de etapa y la guía de pruebas |

`.venv/` se crea al instalar y no se sube a git.
