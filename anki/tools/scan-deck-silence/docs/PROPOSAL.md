# Plan de ataque: scan-deck-silence

Herramienta de terminal para encontrar, en un deck concreto, los MP3 con silencios largos al inicio o al final. Esos silencios molestan al estudiar listening.

Este documento es el plan. El código llega después, una etapa por vez, y solo cuando esa etapa esté aprobada.

## Objetivo

Según el perfil y el deck que se pidan:

1. Localizar los MP3 de ese deck.
2. Revisarlos en la carpeta de medios del perfil.
3. Listar los que tengan silencio al inicio o al final. El mínimo por defecto es **0.3 segundos**, y se puede cambiar.
4. Guardar ese listado en JSON y en Markdown.
5. Copiar esos archivos a una carpeta de trabajo de este proyecto.

Los originales se quedan en Anki. El recorte del silencio se hará más adelante, con `edit-audio-anki`, en otro momento. Este proyecto no modifica esa herramienta.

## Decisiones ya tomadas

| Tema | Decisión |
| --- | --- |
| Alcance | Un perfil y un deck. No se revisa todo el perfil de una vez. |
| Perfil | Si hay varios perfiles, se muestran en un menú de flechas. Si hay uno solo, se usa ese y se indica cuál es. |
| Deck | Se escribe un fragmento del nombre. Si hay una coincidencia, se usa. Si hay varias, se listan y se elige con flechas. Si no hay ninguna, se pide otra vez. Si hay más de 30 coincidencias, se pide un fragmento más largo. |
| Subdecks | Al elegir un deck se incluyen sus subdecks. |
| MP3 repetido | Si el mismo archivo aparece en varias notas, se lista una sola vez. |
| Silencio | Solo al inicio o al final. El silencio en medio del audio no marca el archivo. |
| Umbral | Por defecto, 0.3 segundos o más. Se puede elegir otro tiempo, en segundos. |
| Tandas | La etapa 2 puede medir de 10 en 10, con otra cantidad o todo de una vez. Permite parar y retoma lo pendiente sin repetir lo ya revisado. |
| Listado | Cada corrida deja un JSON y un Markdown para revisión rápida. El avance de la etapa 2 queda en `scan-progress.json`. |
| Diseño | La terminal debe verse moderna: banner, paneles, menús de flechas y listados claros. |
| Archivos | Se copian. No se mueven ni se borran de `collection.media`. |
| Recorte | Fuera de este proyecto por ahora. |
| `edit-audio-anki` | No se toca. |
| Idioma | Carpetas, archivos, código y comentarios en inglés. Textos Markdown y mensajes de terminal en castellano. |
| Guía de uso | Cada etapa deja su guía. La etapa 4 reúne el flujo completo. |

## Rutas

- Perfiles de Anki: `/home/ghost/.local/share/Anki2/`
- Colección del perfil: `/home/ghost/.local/share/Anki2/<perfil>/collection.anki2`
- Medios del perfil: `/home/ghost/.local/share/Anki2/<perfil>/collection.media/`
- Este proyecto: `/home/ghost/Documents/notes/anki/tools/scan-deck-silence/`
- Informes de una corrida: `data/<perfil>/<deck>/scan-report.json` y `data/<perfil>/<deck>/scan-report.md`

`collection.media` guarda los audios de todos los decks del perfil. Por eso no basta con recorrer esa carpeta: hay que leer la colección y quedarse solo con los MP3 del deck pedido.

En las notas, Anki guarda el audio como `[sound:archivo.mp3]`. El nombre puede tener espacios y apóstrofos tipográficos.

Los nombres de carpeta `<perfil>` y `<deck>` se pasan a una forma segura para el disco: espacios y `::` se cambian por `-`. El nombre real del deck queda dentro del JSON y del Markdown.

## Flujo previsto

```mermaid
flowchart TD
    A[Listar perfiles] --> B{¿Hay varios?}
    B -->|Sí| C[Elegir perfil con flechas]
    B -->|No| D[Usar el único perfil]
    C --> E[Escribir fragmento del deck]
    D --> E
    E --> F{¿Cuántas coincidencias?}
    F -->|Ninguna| E
    F -->|Una| G[Usar ese deck]
    F -->|Varias| H[Elegir deck con flechas]
    F -->|Más de 30| E
    H --> G
    G --> I[Leer collection.anki2]
    I --> J[Sacar los MP3 de las notas de ese deck y sus subdecks]
    J --> K[Buscar cada MP3 en collection.media]
    K --> L[Medir silencio al inicio y al final]
    L --> M{¿Llega al tiempo mínimo?}
    M -->|Sí| N[Incluir en el listado]
    M -->|No| O[Descartar]
    N --> P[Mostrar listado en terminal]
    O --> P
    P --> Q[Escribir scan-report.json y scan-report.md]
    Q --> R[Copiar a la carpeta de trabajo]
    R --> S[Dejar el original en Anki]
```

## Cómo se elige el perfil

1. Buscar las carpetas de perfil en `/home/ghost/.local/share/Anki2/`.
2. Ignorar entradas que no son perfil, como `addons21`.
3. Si hay varios perfiles, mostrarlos en un menú de flechas y Enter.
4. Si hay un solo perfil, usarlo y decir cuál se está usando.
5. No fijar el perfil `Ghost` en el código.

## Cómo se elige el deck

1. Pedir que se escriba el nombre del deck o un fragmento.
2. Buscar coincidencias entre los decks del perfil elegido. La búsqueda no distingue mayúsculas.
3. Si hay una coincidencia, usarla y mostrar el nombre completo.
4. Si hay varias, listarlas y elegir con flechas y Enter. Los nombres anidados se muestran completos, por ejemplo `Padre::Hijo`.
5. Si no hay ninguna, decirlo y pedir el fragmento otra vez.
6. Si hay más de 30 coincidencias, pedir un fragmento más largo.

## Cómo se acota un deck

1. Cerrar Anki antes de leer `collection.anki2`, para no leer una colección bloqueada o a medias.
2. Abrir la colección en solo lectura.
3. Elegir el perfil y el deck como se describe arriba.
4. Tomar las notas de ese deck y de sus subdecks.
5. Extraer de los campos cada `[sound:….mp3]`. Un mismo archivo se lista una sola vez.
6. Ignorar otros medios, como imágenes o `.webm`, salvo que más adelante se pida incluirlos.
7. Si una nota apunta a un MP3 que no está en `collection.media`, anotarlo como faltante y seguir.

La herramienta no escribe en `collection.anki2` ni en `collection.media`.

## Diseño de la terminal

El diseño debe ser moderno en todas las etapas:

- Banner al abrir.
- Paneles para perfil, deck, resumen y avisos.
- Menús de flechas, no preguntas que obliguen a teclear `s`, `n` o un número.
- Listados claros de decks y de MP3.
- Colores para acierto, aviso y dato secundario.

## Cómo se detecta el silencio

Solo cuentan el silencio inicial y el silencio final.

- Silencio inicial: desde el segundo 0 hasta que empieza el habla.
- Silencio final: desde que termina el habla hasta el final del archivo.
- Un archivo entra en el listado si cualquiera de esos dos tramos dura el tiempo mínimo elegido o más. Por defecto, 0.3 segundos.

Parámetros que hay que fijar y probar en la etapa 2:

- Umbral de ruido para decidir qué es silencio: `-40dB`.
- Duración mínima del tramo: `0.3` segundos por defecto. Se puede elegir otro valor, en segundos.

La detección prevista usa `ffmpeg` / `ffprobe`, que ya están en esta máquina. Si hace falta un paquete de Python, se indica el comando y la instalación la haces tú.

## Qué muestra el listado

En la terminal, y también en los informes, para cada MP3 marcado:

- Nombre del archivo.
- Duración total.
- Silencio al inicio, en segundos.
- Silencio al final, en segundos.
- Si falta el archivo en `collection.media`.

También un resumen: perfil, deck, cuántos MP3 tenía el deck, cuántos se revisaron y cuántos quedaron marcados.

## Informes de la corrida

Cada revisión escribe siempre dos archivos, aunque no haya ningún MP3 marcado:

- `scan-report.json`: listado para que el programa lo reutilice en la copia.
- `scan-report.md`: resumen y solo los MP3 marcados, para abrirlo y revisarlo rápido.

Ruta prevista: `data/<perfil>/<deck>/`.

El JSON y el Markdown no se suben a Git. Una corrida nueva del mismo perfil y deck reemplaza los informes anteriores de esa carpeta.

En la etapa 1 esos informes pueden listar solo los MP3 del deck. Desde la etapa 2 incluyen el silencio medido y los archivos marcados. En la etapa 3 anotan también qué se copió.

## Copia de trabajo

Cuando el listado esté bien:

- Copiar cada MP3 marcado a la misma carpeta de trabajo, `data/<perfil>/<deck>/`.
- Conservar el nombre original, para poder trabajarlo después.
- No borrar ni renombrar nada en `collection.media`.
- Si el archivo ya existe en la carpeta de trabajo, no pisarlo sin avisar.

Los MP3 copiados no se suben a Git.

## Etapas

Cada etapa se propone, se aprueba, se prueba y se deja lista antes de pasar a la siguiente. El código de una etapa no se escribe hasta aprobar su plan. Cada etapa deja también su guía de uso.

### Etapa 0 — Plan

Este documento y el README. Sin código.

Criterio: el plan describe el objetivo, las decisiones, las etapas y lo que queda fuera.

### Etapa 1 — Perfil, deck y MP3 del deck

Plan: [STAGE-1.md](STAGE-1.md).  
Uso: [USAGE-stage-1.md](USAGE-stage-1.md).

- Listar los perfiles. Si hay varios, elegir con flechas.
- Pedir un fragmento del deck. Si hay varias coincidencias, listarlas y elegir con flechas.
- Si hay más de 30 coincidencias, pedir un fragmento más largo.
- Listar los MP3 que usan las notas de ese deck y de sus subdecks. Un MP3 repetido se lista una sola vez.
- Escribir `scan-report.json` y `scan-report.md` con ese listado.
- Mostrar la terminal con diseño moderno.
- Avisar si Anki parece estar abierto.
- No medir silencios todavía.
- No copiar archivos.

Criterio: con un deck real, la lista de MP3 coincide con los audios de esas notas, y los dos informes quedan escritos. Etapa revisada el 2026-12-20 con el perfil `Ghost`.

### Etapa 2 — Detectar silencio al inicio o al final

Plan: [STAGE-2.md](STAGE-2.md).  
Uso: [USAGE-stage-2.md](USAGE-stage-2.md).

- Sobre los MP3 de la etapa 1, medir silencio inicial y final.
- Preguntar el tiempo mínimo de silencio. Por defecto, 0.3 segundos. Se puede elegir otro valor, en segundos.
- Marcar los que tengan ese tiempo mínimo, o más, en cualquiera de esos dos extremos.
- Dejar revisar de 10 en 10, con otra cantidad o todo de una vez. Tras cada tanda, continuar o parar, salvo cuando se mide todo de una vez.
- Guardar el avance en `scan-progress.json` y retomar sin repetir lo ya revisado.
- Mostrar el listado y el resumen en la terminal.
- Actualizar `scan-report.json` y `scan-report.md` con el resultado.
- Dejar la guía de uso en `docs/USAGE-stage-2.md`.
- No copiar todavía.

Criterio: un MP3 con silencio al inicio o al final, igual o mayor que el tiempo elegido, aparece; uno sin esos silencios no aparece; un silencio solo en el medio no lo marca. Las tandas se pueden pausar y retomar. Los dos informes reflejan el mismo listado. Etapa revisada el 2026-12-20 con el perfil `Ghost`.

### Etapa 3 — Copiar los MP3 marcados

Plan: [STAGE-3.md](STAGE-3.md).  
Uso: [USAGE-stage-3.md](USAGE-stage-3.md).

- Copiar solo cuando la revisión del deck está completa.
- Copiar a `data/<perfil>/<deck>/` solo los archivos del listado, con el nombre original.
- Dejar los originales en Anki.
- Si un archivo ya existe en la carpeta de trabajo, no pisarlo sin avisar.
- Anotar en los informes qué se copió y dónde quedó.
- Mostrar cuántos se copiaron y dónde quedaron.
- Dejar la guía de uso en `docs/USAGE-stage-3.md`.

Criterio: los archivos copiados están en la carpeta de trabajo y siguen existiendo en `collection.media` con el mismo nombre. Etapa revisada el 2026-12-20 con el perfil `Ghost`.

### Etapa 4 — Guía completa

Uso: [USAGE.md](USAGE.md).

- README con los pasos para instalar y ejecutar el flujo ya disponible.
- Guía breve de la corrida completa: perfil, deck, listado, informes y copia.
- Las guías de cada etapa se mantienen.
- Sin cambiar el comportamiento de las etapas anteriores, salvo correcciones de uso.

Criterio: se puede repetir el flujo leyendo solo esa guía. Etapa revisada el 2026-12-20.

## Fuera de alcance por ahora

- Recortar el silencio.
- Devolver archivos recortados a Anki.
- Modificar `edit-audio-anki`.
- Revisar todos los decks del perfil en una sola corrida.
- Marcar silencios en medio del audio.
- Mover o borrar archivos de `collection.media`.
- Procesar `.webm` u otros formatos que no sean MP3.
- Usar Whisper para este escaneo.

## Orden de trabajo

1. Aprobar este plan.
2. Escribir el plan y la guía de uso de la etapa 1, y esperar aprobación.
3. Implementar y probar la etapa 1.
4. Seguir igual con las etapas 2, 3 y 4. Cada etapa deja su guía de uso.
