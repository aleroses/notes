# Propuesta: automatizar edit-audio-anki

Esta nota describe el plan original: el flujo de entonces, el flujo objetivo y las etapas. El funcionamiento actual y el uso paso a paso están en `README.md` y en [USAGE-stage-5.md](USAGE-stage-5.md).

La herramienta sigue en esta carpeta:

`/home/ghost/Documents/notes/anki/tools/edit-audio-anki`

Al terminar cada etapa se crea también una guía de uso, con los pasos uno por uno, para seguirla sin conocimientos técnicos.

El código no tiene que vivir todo en un solo archivo. Si una etapa añade una responsabilidad nueva, esa parte va en su propio archivo.

Los nombres de archivo van en inglés: código y documentación. El código también: funciones, variables, flags, comentarios y textos internos. El contenido de las guías, de esta propuesta y de los planes de etapa se queda en español. Los mensajes que ves en la terminal pueden seguir en español.

Si hace falta instalar algo, por ejemplo Whisper, yo no lo instalo. Te dejo el comando exacto y tú lo ejecutas.

## Objetivo

Al estudiar listening en Anki, algunos audios tienen varios segundos de silencio al inicio. El recorte tiene que dejar el habla al principio, con el mismo nombre de archivo que ya usa la tarjeta.

También hace falta:

- Elegir en la terminal si el audio viene de Anki o si ya está en `raw_data/`.
- Si viene de Anki, elegir el perfil y escribir el nombre del archivo. Si el nombre no aparece, poder escribirlo otra vez.
- Elegir si es un audio corto, para limpiar solo el inicio, o un audio largo, para cortarlo por líneas.
- Generar un SRT para revisar la transcripción y ajustar tiempos.
- Pausar después de copiar el MP3 y crear el SRT, para revisar el audio y los tiempos, y luego continuar en la misma terminal.
- Si el corte no queda bien, el programa sigue abierto: corrijo el SRT, pido solo el corte otra vez y vuelvo a escuchar, sin ejecutar el comando de nuevo.
- Si el corte queda bien y el audio viene de Anki, en esa misma ejecución se renombra el original a `_old` y se copia el nuevo.
- Traducir de forma opcional. En la terminal se elige con las flechas y Enter: ninguna, Google o DeepL.
- En cada pregunta de elección, usar las flechas y Enter: origen, perfil, audio corto o largo, traducción, ZIP, continuar o regenerar.
- Separar el código en varios archivos cuando haga falta, para que cada responsabilidad se pueda leer sola.
- Dejar los nombres de archivo en inglés y el código mismo en inglés.
- Si el audio viene de Anki, devolver el MP3 recortado con el nombre original. El archivo anterior queda con el sufijo `_old`.

## Flujo actual

```mermaid
flowchart TD
    A[En Anki Android detecto silencio al inicio] --> B[Captura del id y del nombre del audio]
    B --> C[Busco el MP3 en collection.media]
    C --> D[Copio el MP3 a raw_data]
    D --> E[Pego el audio en una IA y pido transcripcion, traduccion y SRT]
    E --> F[Creo audio.srt y corrijo los tiempos a mano]
    F --> G[Activo .venv y ejecuto translate_audios.py]
    G --> H[El script corta un MP3 por linea y escribe el TSV]
    H --> I[Renombro el original en Anki a nombre_old.mp3]
    I --> J[Copio el MP3 cortado a collection.media con el nombre original]
```

Tareas manuales que más se repiten:

1. Buscar y copiar el MP3 desde `collection.media`.
2. Pedir transcripción y SRT a una IA externa.
3. Crear `audio.srt` y corregir tiempos.
4. Renombrar el original y devolver el MP3 cortado a Anki.

Lo que ya hace bien el script:

- Lee un MP3 y un SRT.
- Corta con ffmpeg y un margen de 0,10 s.
- Traduce o deja la traducción vacía.
- Escribe el TSV para Anki.

## Flujo objetivo

El flujo se hace desde la terminal, con preguntas. En cada elección usas las flechas y pulsas Enter. Los flags quedan para cuando ya sepas las respuestas. La etapa 5 une el flujo en un solo comando. La pausa para revisar el MP3 y el SRT se mantiene.

Audio corto o largo se elige una sola vez, al inicio. Esa elección decide cómo se genera el SRT y, después de la pausa, cómo se corta. Al retomar, el script la recuerda y no la vuelve a preguntar.

El programa se ejecuta una sola vez. Si el corte no queda bien, no se vuelve a lanzar el comando. Corriges el SRT, el programa sigue abierto, repite solo el corte y pregunta otra vez si quedó bien. Cuando el corte corto queda bien y el audio viene de Anki, pregunta si lo devuelves: renombra el original y copia el nuevo en esa misma ejecución. El corte largo se queda en `output_files/` y no vuelve a Anki.

```mermaid
flowchart TD
    A[Abro la terminal y ejecuto el script] --> B[Elijo con las flechas si el audio viene de Anki]
    B -->|Si| C[Elijo el perfil de Anki con las flechas]
    C --> D[Escribo el nombre del MP3]
    D --> E{Existe en collection.media?}
    E -->|No| F[Aviso y pido el nombre otra vez]
    F --> D
    E -->|Si| G[Copio el MP3 a raw_data]
    B -->|No| H[Uso el MP3 que ya esta en raw_data]
    G --> I[Elijo con las flechas si el audio es corto o largo]
    H --> I
    I -->|Corto: limpiar el inicio| J[Genero el SRT para recortar el silencio]
    I -->|Largo: cortar por lineas| K[Whisper genera el SRT por lineas]
    J --> L[Pausa: reviso el MP3 en raw_data]
    K --> L
    L --> M[Reviso el SRT y ajusto texto o tiempos]
    M --> N[Vuelvo a la terminal y continuo]
    N --> O[Elijo con las flechas traduccion y ZIP si hacen falta]
    O --> P{El script recuerda si era corto o largo}
    P -->|Corto| Q[Recorto y dejo un solo MP3 con el nombre original]
    P -->|Largo| R[Corto un MP3 por linea y escribo el TSV]
    Q --> S[El programa sigue abierto y pregunta si el corte quedo bien]
    R --> S
    S -->|No| T[Corrijo el SRT sin cerrar el programa]
    T --> U[Elijo repetir solo el corte]
    U --> P
    S -->|Si y corto de Anki| V[Pregunto si lo devuelvo y, si acepto, dejo el original como _old]
    S -->|Si y largo, o no viene de Anki| W[El resultado queda en output_files]
```

## Preguntas de la terminal

Si ejecutas el script sin flags, pregunta en este orden. En cada elección mueves las flechas y pulsas Enter. No hace falta escribir `s`, `n`, `none`, `google` ni `deepl`.

1. ¿El audio viene de Anki?
2. Si viene de Anki, muestra los perfiles.
3. Escribe el nombre del archivo o una parte. Si hay varias coincidencias, eliges una con las flechas. Si no lo encuentra, vuelve a pedirlo. No se cierra por un nombre mal escrito.
4. ¿Audio corto o audio largo? Esta pregunta sale una sola vez.
   - Corto: solo hay que limpiar el silencio del inicio.
   - Largo: hay que cortarlo por líneas.
5. Si el audio es corto, ¿cómo generar el SRT? Silencio o Whisper. En Whisper, el texto sale de la transcripción y los tiempos de inicio y fin salen de la detección de silencio.
6. Después de copiar el MP3 y crear el SRT, se pausa. Revisas el audio y el SRT, vuelves a la terminal y eliges continuar.
7. Si hace falta traducción: ninguna, Google o DeepL.
8. Si hace falta ZIP: sí o no.
9. El programa pregunta si el corte quedó bien.
10. Si no quedó bien, corriges el SRT y eliges repetir solo el corte. El programa no se cierra y no hace falta ejecutarlo otra vez.
11. Esa pregunta se repite hasta que el corte quede bien.
12. Si el corte corto quedó bien y el audio viene de Anki, el programa pregunta si lo devuelves. Si aceptas, renombra el original a `_old` y copia el nuevo. El corte largo no vuelve a Anki.

Al continuar después de la pausa no se vuelve a preguntar si el audio es corto o largo. El script usa la elección del inicio. Tampoco se vuelve a pedir el perfil ni el nombre del archivo.

Hoy, en esta máquina, la carpeta de Anki tiene un solo perfil: `Ghost`. Aun así hay que listar los perfiles, por si más adelante usas otro.

Ruta base de los perfiles:

`/home/ghost/.local/share/Anki2/`

Cada perfil usa su propia carpeta `collection.media`. Por ejemplo, el perfil `Ghost` usa:

`/home/ghost/.local/share/Anki2/Ghost/collection.media/`

## Dos modos de trabajo

| Elección | Cuándo usarla | Qué genera | Traducción |
| --- | --- | --- | --- |
| Audio corto | Una frase de Anki con silencio al inicio | Un SRT de una línea y, después de la pausa, un solo MP3 con el nombre original | Casi nunca hace falta. Si la pides, se elige con las flechas |
| Audio largo | Varias frases que hay que separar | Un SRT por líneas y, después de la pausa, un MP3 por línea más el TSV | Opcional: se elige con las flechas |

Para el audio corto, el SRT puede salir de la detección de silencio o de Whisper, si también quieres revisar el texto. En los dos casos, el inicio y el final del habla los marca ffmpeg. Whisper aporta el texto. Para el audio largo, Whisper es el camino previsto, porque hace falta el texto de cada línea. El inicio de la primera línea y el final de la última también se alinean con esa detección de silencio.

El SRT sigue siendo el archivo de referencia. Puedes abrirlo, corregir texto o tiempos y pedir otro corte, con el programa todavía abierto.

## Modularizar el código

En la etapa 1 el punto de entrada pasa a llamarse `translate_audios.py`. `translate_audios_compat.py` se queda como atajo de compatibilidad y llama al mismo programa. A medida que el flujo crezca, cada responsabilidad va en su archivo, también con nombre en inglés. `translate_audios.py` queda como punto de entrada: lee las opciones y llama al resto.

Separación prevista:

| Archivo | Responsabilidad |
| --- | --- |
| `translate_audios.py` | Arrancar el programa y unir los pasos |
| `terminal_ui.py` | Preguntas, menús con flechas y Enter, pausas y mensajes |
| `anki_media.py` | Listar perfiles, buscar el MP3, copiarlo y, más adelante, devolverlo a Anki |
| `make_srt.py` | Crear el SRT por silencio o con Whisper |
| `cut_audio.py` | Cortar el audio corto o el audio largo |
| `translate_text.py` | Traducción ninguna, Google o DeepL |
| `anki_export.py` | TSV y ZIP |

Reglas de idioma:

- Nombres de archivos, en inglés: código y documentación.
- Funciones, variables, clases, flags y comentarios, en inglés.
- No crear archivos nuevos con nombres en español.
- El contenido de `README.md`, `docs/PROPOSAL.md`, `docs/STAGE-1.md` y las guías de uso sigue en español.

No hace falta crear todos los archivos en la etapa 1. Cada etapa saca a su propio archivo solo lo que añade o lo que ya no cabe con claridad en el archivo principal.

## Instalación

Si una etapa necesita un programa o un paquete nuevo, por ejemplo Whisper:

- Yo no instalo nada.
- Te dejo el comando exacto para que lo ejecutes tú.
- Espero a que confirmes que la instalación terminó antes de seguir.
- La guía de uso de esa etapa también incluye esos comandos, para que puedas repetirlos.

Esto vale para paquetes de Python, modelos de Whisper y cualquier otra herramienta que no esté ya en la máquina.

```mermaid
flowchart TD
    A[translate_audios.py] --> B[terminal_ui.py]
    A --> C[anki_media.py]
    A --> D[make_srt.py]
    A --> E[cut_audio.py]
    A --> F[translate_text.py]
    A --> G[anki_export.py]
```

## Etapas

Cada etapa es un cambio pequeño. No se empieza la siguiente hasta probar y aprobar la anterior. Al cerrar cada etapa se añade una guía de uso para esa etapa.

```mermaid
flowchart LR
    E0[Etapa 0: esta propuesta] --> E1[Etapa 1: elegir, copiar, SRT y pausa]
    E1 --> E2[Etapa 2: recortar o regenerar el audio corto]
    E2 --> E3[Etapa 3: devolver el audio a Anki]
    E3 --> E4[Etapa 4: audios largos por lineas]
    E4 --> E5[Etapa 5: un solo comando al final]
```

### Etapa 0. Documentar el plan

Estado: esta propuesta.

- Dejar por escrito el flujo actual, el objetivo y el orden de las etapas.
- No cambiar todavía el script.
- Dejar prevista la separación en archivos y los menús con flechas.
- Dejar prevista la regla de nombres de archivo y código en inglés.

### Etapa 1. Elegir el origen, copiar el MP3, generar el SRT y pausar

Primera automatización. Todavía no se recorta ni se devuelve nada a Anki.

Al ejecutar el script, la terminal pregunta con flechas y Enter si el audio viene de Anki. Si la respuesta es sí:

1. Lista los perfiles de `/home/ghost/.local/share/Anki2/`.
2. Eliges el perfil con las flechas y Enter.
3. Escribes el nombre del MP3 o una parte. Si hay varias coincidencias, eliges una con las flechas.
4. Si no lo encuentra, te deja escribirlo otra vez.
5. Copia el archivo a `raw_data/`.

Después eliges con las flechas si el audio es corto o largo. Si es corto, eliges también si el SRT sale del silencio o de Whisper. En modo Whisper, el texto sale de la transcripción y los tiempos de inicio y fin salen de la detección de silencio. Luego genera el SRT y se pausa. En la pausa eliges continuar con las flechas y Enter.

Archivos de esta etapa:

- `terminal_ui.py`: menús con flechas, nombre del archivo y pausa.
- `anki_media.py`: perfiles, búsqueda y copia a `raw_data/`.
- `make_srt.py`: SRT por silencio o por Whisper.
- `translate_audios.py`: arranque y orden de estos pasos. `translate_audios_compat.py` queda como atajo de compatibilidad.

En la pausa tú:

1. Abres el MP3 en `raw_data/` y compruebas que sí tiene silencio al inicio, o que es el audio largo correcto.
2. Abres el SRT y revisas el texto y los tiempos.
3. Corriges el SRT si hace falta.
4. Vuelves a la terminal y eliges continuar con las flechas y Enter.

En esta etapa, al continuar, el script solo confirma que el MP3 y el SRT siguen en `raw_data/`. Recuerda si el audio era corto o largo. El corte llega en la etapa 2.

```mermaid
flowchart TD
    A[Ejecuto el script] --> B[Elegir con flechas si viene de Anki]
    B -->|Si| C[Listar perfiles y elegir con las flechas]
    C --> D[Escribir el nombre del MP3]
    D --> E{Existe?}
    E -->|No| F[Pedir el nombre otra vez]
    F --> D
    E -->|Si| G[Copiar a raw_data]
    B -->|No| H[Usar el MP3 de raw_data]
    G --> I[Elegir con flechas si es corto o largo]
    H --> I
    I -->|Corto| J[Elegir SRT de silencio o de Whisper]
    I -->|Largo| K[Generar SRT con Whisper]
    J --> L[Pausa para revisar MP3 y SRT]
    K --> L
    L --> M[Elegir continuar con las flechas]
    M --> N[Confirmar que MP3 y SRT siguen listos]
```

Criterio para darla por buena:

- Puedo elegir con las flechas y Enter si el audio viene de Anki.
- Puedo elegir el perfil con las flechas y Enter.
- Puedo elegir con las flechas si el audio es corto o largo.
- Si escribo mal el nombre, el script me deja intentarlo otra vez.
- El MP3 aparece en `raw_data/` sin copiarlo a mano.
- El SRT se crea y se puede abrir y editar.
- El script se pausa y, al continuar, reconoce el MP3 y el SRT revisados.
- El código de menús, Anki y SRT no queda amontonado solo en un archivo.
- Los archivos nuevos y el código nuevo están en inglés.
- El punto de entrada se llama `translate_audios.py`.
- Queda una guía de uso de esta etapa, con los pasos uno por uno.

### Etapa 2. Recortar el audio corto y poder regenerarlo

Cuando continúas después de la pausa, el script recuerda que el audio es corto. Lo recorta y deja un solo MP3 con el nombre original, no `nombre_Line_0001.mp3`. No vuelve a preguntar si es corto o largo.

En audio corto no se pregunta traducción ni ZIP. Esta etapa solo deja el MP3. Si al inicio elegiste audio largo, avisa que ese corte llega en la etapa 4 y termina.

Si el resultado no queda bien, el programa no se cierra:

1. Eliges que el corte no quedó bien.
2. Corriges los tiempos del SRT.
3. Eliges repetir solo el corte.
4. Escuchas otra vez. El programa vuelve a preguntar si quedó bien.

No hace falta ejecutar el comando de nuevo. En esta etapa, si el corte queda bien, el MP3 se queda en `output_files/`. La copia a Anki llega en la etapa 3, también sin cerrar el programa.

Archivos de esta etapa:

- `cut_audio.py`: recorte del audio corto y nombre original.
- `terminal_ui.py`: menú para regenerar o terminar.
- `translate_audios.py`: después de la pausa, recorta el audio corto o avisa si es largo.

```mermaid
flowchart TD
    A[Continuo despues de revisar el SRT] --> B[Leer los tiempos del SRT]
    B --> C[Cortar con ffmpeg y 0,10 s de margen]
    C --> D[Guardar un solo MP3 con el nombre original]
    D --> E[Escucho el resultado]
    E --> F[El programa sigue abierto y pregunta si quedo bien]
    F -->|No| G[Corrijo el SRT]
    G --> H[Elijo repetir solo el corte]
    H --> C
    F -->|Si| I[El audio corto queda listo en output_files]
    A -->|Audio largo| J[Aviso: el corte largo llega en la etapa 4]
```

Criterio para darla por buena:

- El MP3 de salida se llama igual que el de Anki.
- Al reproducirlo, el habla empieza enseguida.
- El original de `raw_data/` no se borra.
- En audio corto no se pregunta traducción ni ZIP.
- Si el audio es largo, avisa que ese corte llega en la etapa 4.
- Después de la pausa no se vuelve a preguntar si el audio es corto o largo.
- Si el corte no queda bien, el programa sigue abierto: corrijo el SRT, repito solo el corte y vuelvo a escuchar, sin ejecutar el comando otra vez.
- El corte queda en `cut_audio.py`, no mezclado con los menús.
- Queda una guía de uso de esta etapa.

### Etapa 3. Devolver el audio a Anki

Cuando el corte ya quedó bien, el programa sigue abierto. Si el audio vino de Anki, pregunta si lo devuelves. Si aceptas, usa el mismo perfil que elegiste al copiar. No hace falta ejecutar el comando otra vez.

Archivos de esta etapa:

- `anki_media.py`: renombrar el original a `_old` y copiar el MP3 nuevo.
- `terminal_ui.py`: preguntar con flechas si se devuelve el audio a Anki.

```mermaid
flowchart TD
    A[El corte quedo bien y el programa sigue abierto] --> B[Elijo con las flechas si lo devuelvo a Anki]
    B -->|No| C[El resultado se queda en output_files]
    B -->|Si| D{Existe ya ese nombre en el collection.media del perfil?}
    D -->|No| E[Avisar y no copiar]
    D -->|Si| F[Renombrar el original a nombre_old.mp3]
    F --> G[Copiar el MP3 cortado con el nombre original]
    G --> H[Anki sigue encontrando el mismo archivo]
```

Reglas:

- Si ya existe `nombre_old.mp3`, no se pisa: se avisa y se para.
- El archivo `_old` se queda por si hay que volver atrás.
- Esta etapa escribe fuera del repositorio, en el `collection.media` del perfil elegido. Solo se implementa cuando la apruebes.

Criterio para darla por buena:

- Puedo elegir con las flechas y Enter si devuelvo el audio a Anki.
- Esa copia ocurre en la misma ejecución, después de aceptar que el corte quedó bien.
- En Anki, la misma tarjeta reproduce el audio sin el silencio largo.
- El original sigue disponible como `_old`.
- La copia de vuelta queda en `anki_media.py`.
- Queda una guía de uso de esta etapa.

### Etapa 4. Audios largos cortados por línea

Si al inicio elegiste audio largo, después de la pausa el script lo recuerda, corta un MP3 por cada línea del SRT y escribe el TSV. No vuelve a preguntar si el audio es corto o largo. La traducción y el ZIP se eligen con las flechas y Enter.

Archivos de esta etapa:

- `cut_audio.py`: un MP3 por línea.
- `translate_text.py`: ninguna, Google o DeepL.
- `anki_export.py`: TSV y ZIP.
- `make_srt.py`: el SRT de Whisper, si no quedó cerrado en la etapa 1.

```mermaid
flowchart TD
    A[Audio largo en raw_data] --> B[Whisper genera el SRT]
    B --> C[Pausa: reviso texto y tiempos]
    C --> D[Continuo en la terminal]
    D --> E[El script recuerda que el audio es largo]
    E --> F[Elijo traduccion y ZIP con las flechas]
    F --> G[Corto un MP3 por linea]
    G --> H[TSV con texto, traduccion y sound]
    H --> I[El programa sigue abierto y pregunta si quedo bien]
    I -->|No| J[Corrijo el SRT]
    J --> K[Elijo repetir solo el corte]
    K --> G
    I -->|Si| L[El resultado queda en output_files]
```

Criterio para darla por buena:

- Al inicio puedo avisar que el audio es largo.
- Un audio con varias frases produce un MP3 por línea.
- El TSV conserva las tres columnas actuales.
- La traducción y el ZIP se eligen con las flechas y Enter.
- Después de la pausa no se vuelve a preguntar si el audio es corto o largo.
- Si el corte no queda bien, el programa sigue abierto: corrijo el SRT y repito solo el corte, sin ejecutar el comando otra vez.
- El corte largo reutiliza `cut_audio.py`.
- Queda una guía de uso de esta etapa.

### Etapa 5. Unir el flujo

Esta etapa une el flujo. Un solo comando encadena copia, SRT, pausa, corte y, si el audio corto vino de Anki, la pregunta para devolverlo. La pausa para revisar el MP3 y el SRT se mantiene. Si el corte no queda bien, el mismo programa repite solo el corte. El corte largo se queda en `output_files/`.

Las elecciones siguen siendo con flechas y Enter. `translate_audios.py` solo une los módulos; no vuelve a juntar todo el código en un solo archivo.

## Qué no cambia en las primeras etapas

- El corte actual con un SRT hecho a mano, si lo sigues usando así.
- Los motores de traducción: ninguna, Google o DeepL.
- La clave de DeepL, que sigue solo en memoria.
- El ZIP opcional.
- Los archivos de `raw_data/` y `output_files/`, que git no rastrea.

Lo que sí cambia en la terminal: traducción, ZIP y el resto de elecciones se hacen con las flechas y Enter. Ya no hace falta escribir `none`, `google`, `deepl`, `y` o `n`.

## Decisiones para la etapa 1

1. No fijar el perfil `Ghost` como única ruta. El script lista los perfiles de `/home/ghost/.local/share/Anki2/` y se elige uno con las flechas y Enter.
2. Hoy en esta máquina solo existe el perfil `Ghost`. El listado tiene que funcionar igual si más adelante hay otros.
3. Si el nombre del archivo no aparece, se pide otra vez.
4. Las demás elecciones de esta etapa también usan flechas y Enter: origen Anki, audio corto o largo, tipo de SRT y continuar después de la pausa.
5. Motor de Whisper local, para no depender de pegar el audio en una web.
6. Modelo inicial pequeño, suficiente para frases cortas de listening. Si la transcripción falla, se sube el modelo.
7. El modo de silencio del audio corto usa ffmpeg, que ya es dependencia del corte.
8. Esta etapa crea `terminal_ui.py`, `anki_media.py` y `make_srt.py`. El arranque pasa a `translate_audios.py`. `translate_audios_compat.py` queda como atajo de compatibilidad.
9. Todo archivo nuevo y todo el código nuevo van en inglés.
10. Si hace falta instalar Whisper u otra dependencia, te dejo el comando y tú lo ejecutas. Yo no instalo nada.

## Guías de uso

Al terminar cada etapa se crea un Markdown en `docs/`, con el nombre en inglés y el contenido en español:

- Qué hace esa etapa.
- Qué tienes que preparar.
- Los pasos uno por uno.
- Qué debes ver en la terminal y en las carpetas.
- Si esa etapa necesita instalar algo, los comandos exactos para que los ejecutes tú.
- Qué hacer si el nombre no aparece, si el SRT hay que corregirlo o si el corte no quedó bien.
- Cómo repetir solo el corte con el programa todavía abierto, sin ejecutar el comando otra vez.

Nombres previstos:

- Etapa 1: `docs/USAGE-stage-1.md`
- Etapa 2: `docs/USAGE-stage-2.md`
- Etapa 3: `docs/USAGE-stage-3.md`
- Etapa 4: `docs/USAGE-stage-4.md`
- Etapa 5: `docs/USAGE-stage-5.md`

Los planes también viven en `docs/`:

- `docs/PROPOSAL.md`
- `docs/STAGE-1.md`
- `docs/STAGE-2.md`
- `docs/STAGE-3.md`
- `docs/STAGE-4.md`
- `docs/STAGE-5.md`

## Orden de commits previsto

Un commit por etapa aprobada, solo con los archivos de esta carpeta:

- Etapa 0: `docs(traducir-audios): add the automation proposal`
- Etapa 1: `feat(traducir-audios): copy Anki audio, generate the SRT, and pause for review`
- Etapa 2: `feat(traducir-audios): trim short audio and keep the original name`
- Etapa 3: `feat(traducir-audios): replace the Anki media file and keep the old copy`
- Etapa 4: `feat(traducir-audios): cut long audio from the Whisper SRT`
- Etapa 5: `feat(traducir-audios): chain the approved Anki audio steps`

El scope del commit puede seguir el nombre de la carpeta. Los archivos de código de esa etapa van en inglés.
