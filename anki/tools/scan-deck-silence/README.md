# scan-deck-silence

Herramienta de terminal para revisar los MP3 de **un perfil** y **un deck** de Anki, y encontrar los que tienen silencio al inicio o al final. El mínimo por defecto es **0.3 segundos**, y se puede cambiar.

Esos silencios molestan al estudiar listening. El programa mide, guarda informes y, si lo pides, copia los MP3 marcados a una carpeta de trabajo. Los originales se quedan en Anki. El recorte queda para `edit-audio-anki`, en otro momento.

Este README es la guía principal para usar el programa. Los documentos de `docs/` conservan el plan y las etapas.

## Qué hace

- Lee los perfiles de Anki en `~/.local/share/Anki2/`.
- Abre la colección en solo lectura. No escribe en `collection.anki2` ni en `collection.media`.
- Pide un deck y revisa los MP3 de ese deck y de sus subdecks.
- Busca el audio en las notas como `[sound:archivo.mp3]`. Si el mismo archivo aparece en varias notas, lo cuenta una sola vez.
- Ignora webm, imágenes y cualquier archivo que no sea MP3.
- Mide el silencio al inicio y al final con `ffmpeg` y `ffprobe`.
- Marca el MP3 si el silencio de cualquiera de esos extremos llega al mínimo elegido.
- Deja revisar de 10 en 10, con otra cantidad o todo de una vez.
- Guarda el avance para parar y retomar otro día.
- Cuando la revisión está completa, deja copiar los MP3 marcados a `data/<perfil>/<deck>/`.
- Escribe `scan-progress.json`, `scan-report.json` y `scan-report.md`.

## Qué no hace

- No recorta audio.
- No mueve, renombra ni borra los originales de `collection.media`.
- No modifica `edit-audio-anki`.
- No revisa todo el perfil de una vez: siempre es un deck.
- No marca el silencio que está solo en medio del audio.
- No usa Whisper.

## Requisitos

| Pieza | Para qué |
| --- | --- |
| Terminal interactiva | Los menús usan flechas. No funciona si la entrada o la salida no son una terminal. |
| `python3` | Ejecuta el programa. |
| `python3-venv` | Crea el entorno `.venv`. |
| `python3-pip` | Instala los paquetes de Python dentro de `.venv`. |
| `ffmpeg` y `ffprobe` | Miden la duración y el silencio. El paquete `ffmpeg` instala los dos. |
| Anki ya en uso | Tiene que haber un perfil con decks. El programa lee `~/.local/share/Anki2/`. |
| Anki cerrado y sin cambios | El programa abre la colección en solo lectura. Si abres Anki mientras `scan_deck_silence.py` sigue en ejecución, Anki no puede abrir la colección. |
| Paquetes de `requirements.txt` | `rich` y `questionary`, para paneles, tablas y menús. |

Estos comandos son para Pop!_OS, Ubuntu y otras derivadas de Debian.

### Si no tienes nada instalado

1. Actualiza la lista de paquetes e instala Python, el entorno virtual, `pip` y `ffmpeg`:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip ffmpeg
```

2. Comprueba que quedaron listos:

```bash
python3 --version
python3 -m venv --help
python3 -m pip --version
ffmpeg -version
ffprobe -version
```

3. Entra a la carpeta del proyecto, crea el entorno e instala `rich` y `questionary`:

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

4. Comprueba que los paquetes del proyecto quedaron instalados:

```bash
python3 -c "import rich, questionary; print('rich y questionary listos')"
```

Si ves `rich y questionary listos`, la instalación terminó.

## Cómo arrancar

Cierra Anki. En una terminal nueva, o si `.venv` no está activo, ejecuta:

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
source .venv/bin/activate
python3 scan_deck_silence.py
```

Esos tres comandos sirven la primera vez y cada vez que vuelvas. No hace falta crear otra vez `.venv` ni repetir `pip install`.

Para salir del entorno, cuando termines:

```bash
deactivate
```

`python3 scan_deck_silence.py` no recibe argumentos. Todo lo demás se elige en los menús.

## Flujo de una corrida

```mermaid
flowchart TD
    A[El programa arranca] --> B{¿Cuántos perfiles?}
    B -->|Uno| C[Usa ese perfil]
    B -->|Varios| D[Elegir perfil con flechas]
    C --> E{¿Anki sigue abierto?}
    D --> E
    E -->|Sí| F[Pide cerrarlo o salir]
    F --> E
    E -->|No| G[Escribir un fragmento del deck]
    G --> H{¿Cuántas coincidencias?}
    H -->|Ninguna o más de 30| G
    H -->|Una| I[Usa ese deck]
    H -->|Varias| J[Elegir deck con flechas]
    I --> K[Elegir el silencio mínimo]
    J --> K
    K --> L{¿Hay avance guardado con el mismo umbral?}
    L -->|No| M[Elegir cómo revisar]
    L -->|Sí, y quedan pendientes| N[Retomar o empezar de nuevo]
    L -->|Sí, y ya estaba completo| O[Retomar, empezar de nuevo o salir]
    N -->|Retomar| M
    N -->|Empezar de nuevo| M
    O -->|Retomar| P[Mostrar el informe anterior]
    O -->|Empezar de nuevo| M
    O -->|Salir| Q[No cambia nada]
    M --> R[Medir los MP3 pendientes]
    R --> S[Guardar informes y progreso]
    S --> T{¿Quedan pendientes?}
    T -->|Sí| U[Continuar o parar y guardar]
    U -->|Continuar| R
    U -->|Parar| V[La copia espera]
    T -->|No| P
    P --> W{¿Hay MP3 marcados?}
    W -->|No| X[No copia nada]
    W -->|Sí| Y[Copiar o no copiar ahora]
    Y --> Z[Informe final en data/perfil/deck]
```

## Paso a paso

### 1. Perfil

El programa busca carpetas con `collection.anki2` dentro de `~/.local/share/Anki2/`. Ignora entradas que no son perfiles, como `addons21` o `logs`.

- Si hay un solo perfil, lo usa y lo indica.
- Si hay varios, eliges uno con flechas.

### 2. Anki cerrado

Anki tiene que estar cerrado y sin cambios. El programa abre `collection.anki2` en solo lectura y la deja abierta mientras corre. Si Anki parece abierto, pide `Ya cerré Anki` o `Salir`. Si solo quedan archivos temporales de la colección (`collection.anki2-wal`, `collection.anki2-shm` o `.lock`) y Anki ya está cerrado, avisa e intenta leer igual.

Si abres Anki mientras `scan_deck_silence.py` sigue abierto o en ejecución, Anki muestra `Anki was unable to open your collection file` y `anki.errors.DBError: Anki already open, or media currently syncing`. Cierra este programa y vuelve a abrir Anki. La colección no está dañada: no hace falta Open Backup.

### 3. Deck

Escribe el nombre del deck o un fragmento. La búsqueda no distingue mayúsculas.

- Una coincidencia: usa ese deck.
- Varias: eliges con flechas.
- Ninguna: pide otro fragmento.
- Más de 30: pide un fragmento más largo.

Los nombres anidados se muestran completos, por ejemplo `Refold English::1k English | Transcription`. Al elegir un deck, entran también sus subdecks.

### 4. Silencio mínimo

El menú ofrece:

- `Usar 0.3 segundos (por defecto)`
- `Elegir otro tiempo`

Si eliges otro tiempo, escríbelo en **segundos**. `0.5` o `1` valen. La coma también vale: `0,5`. No uses milisegundos: 300 milisegundos se escriben `0.3`.

El valor tiene que ser mayor que 0 y como máximo 30. Se redondea a 3 decimales.

### 5. Cómo revisar

Si hay MP3 pendientes, el menú ofrece:

- `Revisar de 10 en 10`
- `Revisar todo de una vez`
- `Elegir otra cantidad`

Si eliges otra cantidad, escribe un entero mayor que 0, por ejemplo `50`. Entonces revisa de 50 en 50.

`Revisar todo de una vez` mide todos los pendientes sin preguntar entre tandas. Igual guarda el avance cada 10 archivos.

### 6. Medición

Por cada MP3 presente en `collection.media`:

1. `ffprobe` lee la duración.
2. `ffmpeg` busca silencios con `silencedetect`, ruido `-40dB` y duración mínima igual al tiempo elegido.
3. Un tramo que empieza a 0.15 segundos o menos del inicio cuenta como silencio inicial.
4. Un tramo que termina a 0.15 segundos o menos del final cuenta como silencio final.
5. El archivo se marca si el inicio o el final llega al mínimo elegido.

```mermaid
flowchart LR
    A[MP3 del deck] --> B[ffprobe: duración]
    B --> C["ffmpeg silencedetect<br/>-40dB"]
    C --> D{¿El tramo toca el inicio?}
    C --> E{¿El tramo toca el final?}
    C --> F[Silencio solo en el medio]
    D -->|Sí| G[Silencio inicial]
    E -->|Sí| H[Silencio final]
    F --> I[No marca por sí solo]
    G --> J{¿Inicio o final llega al mínimo?}
    H --> J
    J -->|Sí| K[MP3 marcado]
    J -->|No| L[MP3 revisado, sin marcar]
```

Un `0.000 s` en el informe significa que, en ese extremo, no se detectó un silencio igual o mayor que el mínimo. Puede haber un silencio más corto.

Los MP3 que la nota nombra pero no están en `collection.media` se listan como faltantes. No se miden y no entran en las tandas.

Si un archivo falla al medirse, queda en errores de medición y la revisión sigue.

En la terminal solo se muestran los marcados de la tanda o de la revisión, no la lista completa del deck.

Esta captura es de una corrida del deck `Refold English::2.English | Transcription`. Se eligió otro tiempo, `0.5` segundos, y `Revisar todo de una vez`. El aviso de archivos temporales de la colección puede salir aunque Anki ya esté cerrado. Al terminar la medición, la tabla muestra solo los marcados.

![Arranque, medición y primeros marcados del deck 2.English Transcription](img/corrida-2-english-medicion.png)

### 7. Tandas, pausa y guardado

Tras cada tanda, salvo en `Revisar todo de una vez`, pregunta:

- `Continuar con los siguientes N`
- `Parar y guardar`

La tanda terminada se guarda **antes** de esa pregunta. Si cortas el programa a mitad de una tanda, esa tanda incompleta se vuelve a medir. Las tandas ya terminadas se conservan.

Si paras, el avance queda en `scan-progress.json`. Puedes retomar otro día.

### 8. Copia

La copia solo se ofrece cuando no quedan MP3 pendientes.

- Si no hay marcados, lo dice y no copia nada.
- Si hay marcados, pregunta `Copiar los MP3 marcados` o `No copiar ahora`.
- Si algún marcado ya está en la carpeta de trabajo, pregunta:
  - `Omitir los que ya están`: deja esas copias y copia solo las que faltan. Omitir no es un error.
  - `Reemplazar los que ya están`: pisa solo la copia de trabajo. El original de Anki no cambia.
  - `Cancelar la copia`: no copia nada en esa corrida.

Los archivos se copian con el nombre original a `data/<perfil>/<deck>/`. Si un marcado ya no está en `collection.media`, queda como error de copia y el resto sigue.

```mermaid
flowchart TD
    A[Revisión completa] --> B{¿Hay marcados?}
    B -->|No| C[Nada que copiar]
    B -->|Sí| D{¿Copiar ahora?}
    D -->|No| E[Informe sin copia nueva]
    D -->|Sí| F{¿Alguno ya está en la carpeta?}
    F -->|No| G[Copiar todos los marcados]
    F -->|Sí| H{Omitir, reemplazar o cancelar}
    H -->|Omitir| I[Copiar solo los que faltan]
    H -->|Reemplazar| J[Pisar solo la copia de trabajo]
    H -->|Cancelar| E
    G --> K[Originales siguen en collection.media]
    I --> K
    J --> K
```

En la misma corrida, la tabla de marcados sigue hasta el archivo 58. El resumen indica 998 MP3, revisión completa y 58 marcados. Después se eligió `Copiar los MP3 marcados`. La copia dejó 58 archivos en `data/Ghost/Refold-English-2.English-|-Transcription/`. Los originales siguen en `collection.media`.

![Final de marcados, resumen y copia de los 58 MP3](img/corrida-2-english-resumen-copia.png)

## Cómo retomar

1. Cierra Anki.
2. Arranca el programa:

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
source .venv/bin/activate
python3 scan_deck_silence.py
```

3. Elige el mismo perfil y el mismo deck.
4. Elige otra vez el tiempo mínimo. El avance guardado solo se reutiliza si coinciden el mínimo y el ruido `-40dB`.
5. Elige `Retomar donde se dejó`.
6. Si aún quedan pendientes, elige otra vez cómo revisar. Los ya revisados se omiten.
7. Si la revisión ya estaba completa, muestra el informe anterior y ofrece copiar.

```mermaid
stateDiagram-v2
    [*] --> SinAvance: primera vez
    SinAvance --> Midiendo: elegir cómo revisar
    Midiendo --> Pausado: Parar y guardar
    Midiendo --> Completo: no quedan pendientes
    Pausado --> Midiendo: Retomar donde se dejó
    Pausado --> SinAvance: Empezar de nuevo
    Completo --> Completo: Retomar muestra el informe
    Completo --> SinAvance: Empezar de nuevo
    Completo --> [*]: Salir
    Midiendo --> SinAvance: cambió el tiempo mínimo
```

## Si el deck ya tiene avance

El tiempo mínimo se elige **antes** de ver el avance guardado.

Si el avance se midió con otro mínimo, el programa avisa, borra solo ese progreso y mide otra vez. Las copias anteriores no se borran.

Si el progreso no se puede leer, avisa y empieza de nuevo.

Si la revisión quedó a medias, ofrece:

- `Retomar donde se dejó`
- `Empezar de nuevo`

Si el deck ya estaba revisado por completo, ofrece también `Salir`.

- `Retomar donde se dejó`: si quedan pendientes, sigue sin repetir lo ya medido. Si ya estaba completo, muestra el informe anterior sin volver a medir y luego ofrece copiar.
- `Empezar de nuevo`: borra solo el progreso de ese deck. No borra los audios de Anki ni los MP3 ya copiados.
- `Salir`: no cambia nada.

## Informes y carpetas

Cada perfil y deck tiene su carpeta:

```text
data/<perfil>/<deck>/
```

Los nombres de carpeta cambian espacios y `::` por `-`. El nombre real del deck queda dentro de los informes.

Ejemplo, con el perfil `Ghost` y el deck `Refold English::1k English | Transcription`:

```text
data/Ghost/Refold-English-1k-English-|-Transcription/
```

Ahí quedan:

| Archivo | Contenido |
| --- | --- |
| `scan-progress.json` | Avance para retomar: revisados, pendientes, medidas y umbral. |
| `scan-report.json` | Detalle de cada MP3, faltantes, errores y resultado de la copia. |
| `scan-report.md` | Resumen y solo los MP3 marcados. |
| MP3 copiados | Los marcados, con el mismo nombre que en Anki, si pediste copiarlos. |

Una corrida nueva del mismo perfil y deck reemplaza los informes de esa carpeta. Esos archivos no se suben a Git.

En la tabla de marcados de `scan-report.md`:

- **Duración** es el largo total del MP3.
- **Inicio** es el silencio al comienzo, en segundos.
- **Final** es el silencio al final, en segundos.
- **Copia** aparece cuando ya hubo una decisión de copia: copiado, omitido, error, no copiado o cancelado.

`Faltantes` y `Errores de medición` solo aparecen si hay alguno. El detalle de todos los MP3, marcados o no, está en `scan-report.json`.

## Cómo revisar el resultado

Abre `data/<perfil>/<deck>/` y comprueba:

1. `scan-report.md` muestra el resumen, los marcados y, si hubo copia, qué se copió.
2. Los MP3 copiados están ahí, con el mismo nombre que en Anki.
3. Esos mismos archivos siguen en `~/.local/share/Anki2/<perfil>/collection.media/`.

Un deck útil para una prueba es `Refold English::1k English | Transcription`.

## Archivos del proyecto

```text
scan-deck-silence/
├── scan_deck_silence.py   flujo principal
├── anki_collection.py     perfiles, decks y MP3, en solo lectura
├── silence_detect.py      medición con ffmpeg y ffprobe
├── report_writer.py       informes y progreso
├── copy_flagged.py        copia a la carpeta de trabajo
├── terminal_ui.py         banner, menús y tablas
├── requirements.txt
├── README.md
├── img/                   capturas de la guía
├── docs/                  plan y guías de cada etapa
└── data/                  informes y copias; no van a Git
```

```mermaid
flowchart LR
    UI[terminal_ui.py] --> MAIN[scan_deck_silence.py]
    MAIN --> ANKI[anki_collection.py]
    MAIN --> SIL[silence_detect.py]
    MAIN --> REP[report_writer.py]
    MAIN --> COP[copy_flagged.py]
    ANKI --> COL[(collection.anki2)]
    ANKI --> MED[(collection.media)]
    SIL --> FF[ffmpeg y ffprobe]
    SIL --> MED
    COP --> MED
    COP --> DATA[data/perfil/deck]
    REP --> DATA
```

La colección y los medios se leen. Solo `data/` se escribe.

## Si algo falla

- **La herramienta pide una terminal interactiva:** ejecútala en una terminal de verdad, no redirigida.
- **Falta `ffmpeg` o `ffprobe`:** instala el paquete con `sudo apt install ffmpeg` y vuelve a ejecutar.
- **Falta `python3`, `venv` o `pip`:** instálalos con `sudo apt install python3 python3-venv python3-pip`.
- **Falta un paquete de Python:** activa `.venv` y repite `python3 -m pip install -r requirements.txt`.
- **No encontré perfiles:** el programa lee `~/.local/share/Anki2/`. Tiene que haber un perfil de Anki ya en uso, con decks.
- **Anki está abierto:** ciérralo y confirma en el menú.
- **Anki muestra `Anki already open, or media currently syncing`:** `scan_deck_silence.py` sigue abierto y tiene la colección. Cierra este programa y vuelve a abrir Anki. No uses Open Backup.
- **No pude leer la colección:** cierra Anki y vuelve a ejecutar.
- **No hay decks con ese fragmento:** escribe otra parte del nombre.
- **Hay demasiadas coincidencias:** escribe un fragmento más largo.
- **Este deck no tiene MP3 en sus notas:** el programa lo avisa. No hay nada que medir.
- **Una tanda no marca nada:** puede ser correcto. Puedes continuar.
- **La revisión quedó a medias:** retoma hasta que no queden pendientes. La copia espera a ese momento.
- **Cortaste a mitad de una tanda:** esa tanda incompleta se vuelve a medir. El avance anterior se conserva.
- **Cambiaste el tiempo mínimo:** el avance anterior no se reutiliza. Hay que medir otra vez.
- **Escribiste 300 pensando en milisegundos:** el programa pide segundos. 300 milisegundos se escriben `0.3`.
- **El archivo ya estaba en la carpeta de trabajo:** elige omitir, reemplazar la copia de trabajo o cancelar.
- **Un marcado ya no está en `collection.media`:** queda anotado como error de copia. El resto se copia igual.
- **Quieres repetir la medición:** elige `Empezar de nuevo`. Eso no borra los MP3 ya copiados.

## Qué no cambia

Anki no se modifica. Los MP3 originales siguen en `collection.media`. Este programa copia y no recorta audio.

## Más documentación

| Documento | Para qué |
| --- | --- |
| [docs/USAGE.md](docs/USAGE.md) | Guía corta del flujo completo. |
| [docs/PROPOSAL.md](docs/PROPOSAL.md) | Plan y decisiones del proyecto. |
| [docs/STAGE-1.md](docs/STAGE-1.md), [docs/STAGE-2.md](docs/STAGE-2.md), [docs/STAGE-3.md](docs/STAGE-3.md) | Plan y pruebas de cada etapa. |
| [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md), [docs/USAGE-stage-2.md](docs/USAGE-stage-2.md), [docs/USAGE-stage-3.md](docs/USAGE-stage-3.md) | Guías de cada etapa. El comando actual es el mismo. |
