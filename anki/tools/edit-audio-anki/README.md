# Cómo usar edit-audio-anki

Esta guía es la referencia de uso e instalación de `edit-audio-anki`. Con ella puedes instalar lo necesario, arrancar el programa y seguir cada flujo sin abrir otro archivo.

Esta carpeta tiene tres flujos.

1. **Flujo guiado.** Un solo comando copia el MP3 desde Anki desde la ruta `/home/ghost/.local/share/Anki2/Ghost/collection.media/`, genera el SRT, se pausa para que revises, recorta el audio corto o corta el largo por líneas, y cierra esa ejecución. Si el corto vino de Anki, también puedes devolverlo a `/collection.media/`.
2. **Corte con un MP3 y un SRT ya listos.** Coloca el `.mp3` y el `.srt` sueltos en `/home/ghost/Documents/notes/anki/tools/edit-audio-anki/data/`, no dentro de una subcarpeta. Luego corta un archivo por cada subtítulo, traduce el texto de inglés a español y deja el TSV para Anki. El ZIP es opcional. El detalle está en las secciones 3, 4 y 5.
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

## Cómo arrancar después de instalar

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

## 2. Flujo guiado: un solo comando de punta a punta

Con el entorno activado:

```bash
python3 translate_audios.py
```

Ese comando recorre el flujo completo. En cada menú mueves las flechas y pulsas Enter. El nombre del MP3 se escribe.

Los menús no preguntan el margen. Si ejecutas solo ese comando, el corte usa 0,10 s antes y después. Para cambiarlo en un solo archivo, pásalo al arrancar:

```bash
python3 translate_audios.py --start-padding 0.15 --end-padding 0.20
```

### Pasos

1. Elige `Anki` o `Ya está en data`.
2. Si viene de Anki, elige el perfil. Los perfiles salen de `/home/ghost/.local/share/Anki2/`. Hoy en esta máquina aparece `Ghost`. Escribe el nombre o una parte, por ejemplo `No Big Deal`. El programa copia el MP3 a `data/`. El archivo de Anki no se borra. Los audios están en `/home/ghost/.local/share/Anki2/<perfil>/collection.media/`.
3. Si ya está en `data/`, el MP3 tiene que estar suelto en esa carpeta. Escribe el nombre o una parte.
4. Elige una sola vez `Corto: limpiar el inicio` o `Largo: cortar por líneas`.
5. Si es corto, elige `Silencio: solo marcar el habla` o `Whisper: texto y tiempos`. Si es largo, el SRT sale de Whisper, por líneas.
6. Espera el SRT. Ábrelo junto con el MP3 en `data/`. Si el texto o los tiempos no están bien, corrige el SRT y guárdalo.
7. En la pausa elige `Continuar` o `Volver a mostrar el SRT`.
8. Si el audio es corto, lo recorta y deja un MP3 con el nombre original en `data/output_files/<nombre>/`. No pregunta traducción ni ZIP. Escucha el recorte.
9. Elige `Sí, el corte quedó bien` o `No, corregir el SRT y repetir el corte`. Si no quedó bien, corrige el SRT, guárdalo y elige `Repetir solo el corte`. No hace falta ejecutar el comando otra vez.
10. Si el corte corto quedó bien y el audio vino de Anki, cierra Anki y elige `Sí, devolver el audio a Anki` o `No, dejarlo en data/output_files`. Si aceptas, renombra el original a `nombre_old.mp3` y copia el recorte con el nombre original. Este flujo no espera a que Anki se cierre: ciérralo tú antes de aceptar.
11. Si el audio es largo, elige la traducción y el ZIP con las flechas, corta un MP3 por línea y deja el resultado en `data/output_files/<nombre>/`. Los archivos se llaman `nombre_Line_0001.mp3`, `nombre_Line_0002.mp3`, y así. Ese corte largo no vuelve a Anki. Si el corte no quedó bien, al repetirlo no vuelve a preguntar traducción ni ZIP.

Si al inicio elegiste corto, el resultado sigue siendo un solo MP3 con el nombre original.

En el audio largo, la traducción se elige así:

- `Ninguna`: la columna en español queda vacía.
- `Google: sin clave`: usa internet y no pide clave.
- `DeepL: con clave`: pide la clave y no la muestra mientras la escribes. Esa clave no se guarda en un archivo. Si en esa terminal ya existe `DEEPL_API_KEY`, el programa la usa y no vuelve a pedirla.

El ZIP del audio largo se elige con `Sí, crear el ZIP` o `No, dejar solo los MP3 y el TSV`.

### Buscar el MP3

Basta una parte del nombre. No hace falta copiar espacios raros ni el apóstrofo exacto. Si hay varias coincidencias, eliges el archivo con las flechas. Si hay más de 30, escribe más letras.

### Cómo se arma el SRT

En un audio corto eliges el tipo de SRT:

| Opción | Qué pone en el SRT |
| --- | --- |
| Silencio | Los tiempos del habla. El texto es el nombre del MP3 |
| Whisper | El texto transcrito. Los tiempos de inicio y fin salen de la misma detección de silencio |

En un audio largo el SRT sale de Whisper, por líneas. El inicio de la primera línea y el final de la última se alinean con el habla detectada. Los tiempos entre líneas siguen saliendo de Whisper.

En un audio corto, Whisper junta el texto en una sola línea. Si Whisper no saca texto, el SRT usa el nombre del MP3.

Los tiempos del habla salen de ffmpeg con ruido `-40dB` y un silencio mínimo de `0,30` s. Un silencio de inicio o de fin más corto que eso puede no entrar en el SRT. El corte usa los tiempos del SRT, más el margen. No vuelve a medir ese silencio corto.

### Margen del corte

El corte no usa los tiempos del SRT tal cual. Añade **0,10 s antes** del inicio y **0,10 s después** del final. Si el SRT dice `00:00:01,447 --> 00:00:03,868`, el corte empieza en `1,347` s y termina en `3,968` s, salvo que el archivo empiece o acabe antes. Ese margen vale para el audio corto y para cada línea del audio largo. El flujo guiado no pregunta el margen. Para cambiarlo:

```bash
python3 translate_audios.py --start-padding 0.15 --end-padding 0.20
```

Si el corte ya se hizo con 0,10 s, hay que volver a cortar con esos flags para que tome el margen nuevo.

### Qué debes ver

En la terminal:

- El panel `edit-audio-anki` con el subtítulo `etapa 5`.
- Los menús con flechas.
- El indicador `Generando el SRT...`.
- El panel `Pausa para revisar`.
- Si el audio es corto: `Recortando el audio...` y el panel `Audio recortado`.
- Si el corto vino de Anki y el corte quedó bien: `¿Devuelvo el audio a Anki?`.
- Si el audio es largo: `¿Qué traducción quieres?`, `¿Crear el ZIP?` y el panel `Audio largo cortado`.
- Al terminar: un panel verde. En el corto puede ser `Audio devuelto a Anki` o `Listo`. En el largo es `Listo`.

### Devolver el audio corto a Anki

Cierra Anki antes. Si Anki sigue reproduciendo el audio viejo, ciérralo del todo, vuelve a abrirlo y reproduce otra vez.

Al devolverlo, en `collection.media` quedan:

```text
collection.media/
├── episode.mp3
└── episode_old.mp3
```

`episode.mp3` es el recorte. `episode_old.mp3` es el archivo anterior. La tarjeta sigue usando el mismo nombre. `_old` conserva la fecha del archivo anterior, porque el programa lo renombra. El audio editado queda con el nombre original.

Si ya existe `nombre_old.mp3`, el programa no lo pisa. El recorte se queda en `data/output_files/`. Para devolverlo después, mueve o renombra ese `_old` y vuelve a ejecutar.

Si el audio no vino de Anki, el programa no pregunta por la devolución. El recorte se queda en `data/output_files/`.

## 2b. Lote desde scan-deck-silence

Este flujo recorta el silencio de inicio y de fin de todos los MP3 que `scan-deck-silence` marcó en un deck. Usa Whisper para el SRT. Cada recorte conserva el nombre original, para que la tarjeta de Anki lo siga encontrando.

`python3 translate_audios.py` y `--cut` siguen igual. El lote solo arranca con `--from-scan`.

### Qué hace

1. Lee la carpeta de resultados de `scan-deck-silence`.
2. Copia los MP3 marcados a `data/scan-batches/<perfil>/<deck>/`. No escribe nada en `scan-deck-silence`.
3. Genera un SRT con Whisper para cada MP3. El texto sale de Whisper. El inicio y el final del habla salen de la detección de silencio.
4. Recorta cada archivo como audio corto. El corte no usa los tiempos del SRT tal cual: añade **0,10 s antes** del inicio y **0,10 s después** del final. Si el SRT dice `00:00:01,447 --> 00:00:03,868`, el corte empieza en `1,347` s y termina en `3,968` s, salvo que el archivo empiece o acabe antes. Puedes cambiarlo con `--start-padding` y `--end-padding`. Si la tanda ya estaba recortada, hay que volver a cortar para que tome el margen nuevo.
5. Te deja escuchar la tanda. Si uno quedó mal, corriges su SRT y recortas solo ese.
6. Cuando confirmas, devuelve cada recorte a Anki: el original pasa a `nombre_old.mp3` y el recorte queda con el nombre original.

Guarda el avance en `batch-progress.json`. Puedes parar y retomar otro día.

`--from-scan` usa siempre `data/scan-batches/`. `--raw` y `--output` no cambian esa carpeta.

### Qué no hace

- No modifica `scan-deck-silence`.
- No cambia el flujo de un solo audio ni `--cut`.
- No parte el audio por líneas.
- No copia MP3 desde Anki. Usa los que `scan-deck-silence` ya copió.
- No pisa un `nombre_old.mp3` que ya exista.

### Qué tienes que tener listo

- El entorno de Python de **esta** carpeta, `edit-audio-anki/.venv`. No uses el `.venv` de `scan-deck-silence`.
- ffmpeg y ffprobe.
- Los paquetes de `requirements.txt`.
- Anki cerrado, sobre todo antes de devolver los audios.
- La carpeta del **deck**, no la del perfil. Tiene que tener `scan-report.json` y los MP3 ya copiados.

Un ejemplo de esa carpeta es:

```text
/home/ghost/Documents/notes/anki/tools/scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription/
```

`data/Ghost/` no sirve: ahí solo están las carpetas de cada deck. `scan-report.json` está dentro de la carpeta del deck.

Ahí tienen que estar `scan-report.json`, `scan-report.md` y los MP3 marcados, con el mismo nombre que en Anki.

### Cómo arrancar

Cierra Anki. Entra a esta carpeta y activa el entorno:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

El prompt tiene que mostrar `edit-audio-anki`. Si muestra `scan-deck-silence`, estás en el otro entorno: `deactivate` y activa este.

La forma más simple es no escribir la ruta. El programa lista las carpetas de `../scan-deck-silence/data/` que tengan `scan-report.json` y MP3 copiados, y eliges una con las flechas:

```bash
python3 translate_audios.py --from-scan
```

Si pasas la carpeta, ponla entre comillas. El nombre lleva `|`, y zsh lo toma como tubería si no hay comillas:

```bash
python3 translate_audios.py --from-scan '../scan-deck-silence/data/Ghost/Refold-English-1k-English-|-Transcription'
```

El corte deja 0,10 s de margen antes y después de los tiempos del SRT. Si quieres más aire, pídelo al arrancar:

```bash
python3 translate_audios.py --from-scan --start-padding 0.20 --end-padding 0.20
```

`--from-scan` se usa solo. No lo combines con `--cut` ni con un MP3 y un SRT sueltos.

### Paso a paso

En cada menú mueves las flechas y pulsas Enter.

1. Si esa tanda ya tenía avance, elige:
   - `Retomar donde se dejó`: sigue sin repetir los SRT y recortes ya hechos.
   - `Empezar de nuevo`: borra solo la carpeta de trabajo de ese deck. No toca Anki ni `scan-deck-silence`.
   - `Salir`: aparece solo si cada archivo de la tanda ya volvió a Anki o quedó con error. No cambia nada.
2. El programa copia los MP3 que falten a la carpeta de trabajo.
3. Genera los SRT que falten. Whisper tarda. El avance se guarda archivo por archivo.
4. Recorta todos los MP3 que ya tengan SRT.
5. Abre la carpeta de trabajo y escucha los recortes de `output/`. Los originales de Anki siguen igual hasta que confirmes la devolución.
6. Cuando termines de escuchar, elige:
   - `La tanda quedó bien`
   - `Corregir un archivo`
   - `Parar y guardar`
7. Si uno quedó mal, elige `Corregir un archivo`, escribe el nombre o una parte, corrige el SRT, guarda y pide `Repetir solo el corte`. Después vuelves al menú de la tanda.
8. Si eliges `Parar y guardar`, el avance queda escrito y Anki no cambia. Más tarde ejecutas otra vez `--from-scan` con la misma carpeta y eliges `Retomar donde se dejó`.
9. Cuando la tanda esté bien, elige `La tanda quedó bien`.
10. El programa pregunta si devuelve la tanda a Anki:
    - `Sí, devolver la tanda a Anki`
    - `No, dejar los recortes en la carpeta de trabajo`
11. Si aceptas y Anki sigue abierto, pide `Ya cerré Anki` o `Salir`. El lote espera a que el proceso de Anki no esté en marcha.
12. Cada original de `collection.media` pasa a `nombre_old.mp3`. El recorte queda con el nombre original. `_old` conserva la fecha del archivo anterior.

Si cortaste la tanda y no la devolviste, al volver a entrar no sale `Salir`. Elige `Retomar donde se dejó` para seguir, o `Empezar de nuevo` para repetir solo la carpeta de trabajo.

### Dónde quedan los archivos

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

El MP3 y el SRT de trabajo sirven para revisar y corregir. El recorte que se escucha y se devuelve a Anki está en `output/<nombre>/<nombre>.mp3`.

### Cómo retomar

1. Cierra Anki.
2. Activa el entorno y ejecuta otra vez `--from-scan` con la misma carpeta.
3. Elige `Retomar donde se dejó`.
4. Los SRT y recortes ya hechos no se repiten.

### Si el lote falla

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

## 3. Poner los archivos en data para el corte

Si ya tienes el MP3 y el SRT, cópialos a `data/`. Tienen que estar sueltos en esa carpeta, no dentro de otra. La ruta es `/home/ghost/Documents/notes/anki/tools/edit-audio-anki/data/`.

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

Este corte tampoco usa los tiempos del SRT tal cual. Cada línea lleva **0,10 s extra antes** y **0,10 s extra después**. Para cambiarlo:

```bash
python3 translate_audios.py --cut --start-padding 0.20 --end-padding 0.20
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

El original de `data/` se queda. Ese recorte usa 0,10 s de margen antes y después de los tiempos del SRT, salvo que hayas arrancado con `--start-padding` y `--end-padding`. Si el audio vino de Anki y aceptas devolverlo, el recorte también queda en `collection.media` con el nombre original, y el archivo anterior queda como `nombre_old.mp3`.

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

Si ves `episode.mp3` con el nombre original, esa ejecución fue el audio corto. Para el corte por líneas hay que elegir `Largo: cortar por líneas`. Un clip de una frase también puede usarse así. En ese caso suele salir una sola línea, pero el archivo se llama `nombre_Line_0001.mp3` y aparece el TSV.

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
| `--start-padding` | `0.10` | Segundos extra antes de cada corte. Vale en el flujo guiado, en `--cut` y en `--from-scan` |
| `--end-padding` | `0.10` | Segundos extra después de cada corte. Vale en el flujo guiado, en `--cut` y en `--from-scan` |
| `--zip` | — | Solo en `--cut`: crea el ZIP y no pregunta |
| `--no-zip` | — | Solo en `--cut`: no crea el ZIP y no pregunta |
| `--cut` | — | Corta con el MP3 y el SRT de `data/` |
| `--from-scan CARPETA` | — | Recorta la tanda de `scan-deck-silence`. Si omites la carpeta, eliges una con las flechas |

`--zip` y `--no-zip` no se pueden usar juntos. En `--cut`, si no pasas ninguno, el script pregunta `y` o `n`. Enter equivale a `y`. `--translator`, `--zip` y `--no-zip` se usan junto con `--cut`. El flujo guiado no los lee: el audio largo pregunta esas dos cosas con las flechas.

`--from-scan` no usa `--raw` ni `--output`. El lote escribe en `data/scan-batches/`.

El corte no recorta exactamente en los tiempos del SRT. Por defecto deja 0,10 s de margen a cada lado. Los márgenes tienen que ser 0 o mayores.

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

## 8. Si algo falla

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
- **El lote no encuentra la carpeta del scan.** Tiene que existir `scan-report.json` y los MP3 copiados. Pasa la carpeta del deck, no la del perfil. El uso completo está en la sección 2b.
- **Sale `command not found: -Transcription`.** Pon la ruta entre comillas, o ejecuta `--from-scan` sin ruta.
- **Faltan paquetes al arrancar el lote.** Activa `edit-audio-anki/.venv`, no el entorno de `scan-deck-silence`.
- **Un recorte del lote quedó mal.** Corrige su SRT en `data/scan-batches/` y pide recortar solo ese archivo.
- **Ya existe `nombre_old.mp3` al devolver la tanda.** El programa no lo pisa. Ese recorte se queda en `data/scan-batches/`.
- **Quieres retomar el lote.** Ejecuta otra vez `--from-scan` con la misma carpeta y elige `Retomar donde se dejó`.

## 9. Archivos del proyecto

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
