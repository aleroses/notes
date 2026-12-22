# Reglas para mejorar mis apuntes

## Contexto

Repositorio de apuntes en Markdown (carpetas `english/`, `anki/` y `software/`).
Los apuntes están en español y algunas pocas en inglés. Los mensajes de commit van en inglés.

## Planes y documentos de trabajo

- Cuando pida un plan, una propuesta, una guía o un documento de trabajo, escríbelo en un archivo `.md` del repositorio y dime la ruta.
- No dejes ese texto solo en la consola ni me pidas leerlo ahí.
- El chat puede resumir el estado. El texto que reviso está en el archivo.

## Regla principal: alcance mínimo

- Trabaja SOLO sobre el archivo y la sección que yo indique explícitamente.
- Nunca leas ni modifiques otros archivos para "aprovechar", salvo que te lo pida.
- Nunca renombres, muevas ni borres archivos sin que yo lo pida.
- Edita solo apuntes (`.md`, `.txt`). Nunca `.py`, `.html`, `.css`, `.js`, audio, hojas de cálculo ni `AGENTS.md` / `.cursor/`.
- Si ves mejoras en otras secciones u otros archivos, solo menciónalas al final en una lista. No las apliques.

## Preparación de sesión (antes de proponer nada)

1. Ejecuta solo lecturas: `git status` y `git branch --show-current`. Con eso avísame del estado actual antes de proponer cambios o de pedirme cualquier comando: rama, si hay cambios sin commitear, y si hace falta `git pull` u otra cosa.
2. No ejecutes `git pull`, `git fetch`, `git switch`, `git add`, `git commit` ni ningún comando que modifique el repositorio o lo sincronice con el remoto. Dime el comando y espera: lo ejecuto yo.
3. Si hay cambios sin commitear, detente y avísame. No pidas un `git pull` encima de cambios locales.
4. Si el árbol está limpio y, según el estado, la rama va detrás de su remoto o no consta que esté al día, avísame y espera a que yo haga `git pull`. Si te digo que falló, detente.
5. Si estoy en `master` o `main`, propón la rama (`git switch -c notes/<archivo>-review`) y espera. No la crees tú.
6. Confirma el archivo y la sección a revisar.

## Flujo por sección (obligatorio, en este orden)

1. **Analizar**: lee solo la sección pedida (ej. "todo el git.md, y luego punto 1 para dar propuestas de mejora").
2. **Proponer SIN escribir en disco**. Muéstrame en el chat:
   - El texto original de la sección.
   - El texto propuesto, en un bloque de código Markdown listo para copiar.
   - Una comparación antes/después (diff o tabla).
   - Un resumen de qué cambió y por qué.
   - Actualizaciones de contenido con su fuente (ver "Verificación de contenido desactualizado").
1. **Si no hay mejoras**: dilo explícitamente ("Sección sin cambios") y no modifiques nada.
2. **Esperar mi aprobación.** No continúes a la siguiente sección ni escribas nada hasta que yo diga "aplica".
3. **Aplicar** solo tras mi aprobación, editando únicamente esa sección.
4. **Mostrar** `git status` y `git diff`. Confirma que solo cambió esa sección.
5. **Pedirme confirmación para el commit.** No hagas commit hasta que yo diga "commitea".
6. Tras el commit, pregunta si paso a la siguiente sección.

## Verificación de contenido desactualizado

Mientras analizas la sección pedida, si algo parece desactualizado, incorrecto o dudoso (versiones, comandos, APIs, herramientas sin soporte, reglas gramaticales):

1. **Investiga** en fuentes oficiales: documentación del proyecto o herramienta, especificaciones (MDN, RFC, ECMAScript), sitios del fabricante. En inglés, diccionarios o gramáticas de referencia reconocidas. Evita blogs, foros y resúmenes de terceros salvo que no exista fuente oficial; si usas una, dilo.
2. **Cita la fuente** de cada afirmación nueva: título, URL y fecha de consulta.
3. **Propón, no apliques.** Presenta la actualización dentro de la propuesta normal de la sección, separada del resto de mejoras, así:
   - Qué dice mi apunte actual.
   - Qué dice la fuente.
   - Texto propuesto.
   - Fuente (título, URL, fecha de consulta).
4. **Si no puedes verificarlo**, no lo reescribas. Márcalo como pregunta: "Esto podría estar desactualizado, no encontré fuente oficial que lo confirme".
5. **Si las fuentes se contradicen**, muéstrame ambas y no elijas por mí.
6. **Dónde va la fuente en el apunte:** solo la añades si yo apruebo, como línea al final de la sección con el formato `Fuente: [título](url), consultado AAAA-MM-DD`.
7. Si la actualización afecta a otras secciones u otros archivos, anótalo en la lista final de observaciones. No lo toques.

## Criterios de mejora (en este orden de prioridad)

1. Corrección técnica: definiciones imprecisas o desactualizadas.
2. Claridad: explicaciones vagas o demasiado largas.
3. Estructura Markdown: jerarquía de encabezados, listas, bloques de código con lenguaje indicado, tablas.
4. Ortografía y redacción.
- Conserva mi voz y el idioma original.
- No agregues contenido nuevo que no pueda verificar.
- Si algo es cuestionable, márcalo como pregunta en lugar de reescribirlo.

## Ejemplos

Los identificadores de los ejemplos van en inglés. Las explicaciones se quedan en el idioma del apunte. Los diagramas se quedan en castellano.

- Tablas, columnas, bases de datos, claves y valores de JSON, y argumentos de comandos (`createdb`, `psql`, `\c`) van en inglés.
- Si pego un ejemplo con un identificador en castellano, cámbialo a inglés y dime qué token cambió. Una columna `nombre` pasa a `name`. Una base `tienda` pasa a `store`.
- No uses `clientes`, `pedidos`, `cliente_id`, `nombre` ni `tienda` como nombres de ejemplo.
- Una columna de importe de ejemplo se llama `amount`, no `total`.
- Los nombres de personas en los ejemplos van en inglés, como Ann y Luke.
- Si una explicación cita un ejemplo, cambia solo ese token para que coincida. No reescribas la explicación.
- Los diagramas (Mermaid y los cuadros) se quedan en castellano, incluidas sus etiquetas. El diagrama relacional de `software/BD/postgresql/postgreSQL.md` conserva `clientes`, `pedidos`, `nombre`, `cliente_id`, `total`, Ana y Luis.

## Git

- Antes de cualquier comando que no sea de lectura, avísame del estado actual y de si hace falta `git pull` u otro comando. Esos comandos los ejecuto yo. Tú solo corres lecturas: `git status`, `git branch --show-current`, `git diff` y `git log`.
- Nunca hagas `git add .` ni `git add -A`. Agrega solo el archivo editado.
- Un commit por sección aprobada. Estos commit prefiero hacer a mano, tú me los das y yo los copio manualmente en una terminal. Si el staging incluye algo más, aborta y avísame.
- Formato: Conventional Commits, en inglés, con el archivo o tema como scope.
  Ejemplos:
  - `docs(git): improve configuration section structure`
  - `docs(css-grid): clarify definition of grid-template-areas`
- Nunca hagas `git push`, `git reset`, `git rebase`, `git checkout .` ni `git stash`.
- Antes de commitear, muestra `git status` y `git diff --staged` para confirmar que solo cambió lo esperado.

## Renombrar archivos (tarea aparte)

- Solo si te lo pido explícitamente.
- Primero propón una tabla `nombre actual → nombre nuevo`, sin ejecutar nada.
- Usa `git mv` para conservar el historial.
- Indica qué enlaces internos quedarían rotos antes de aplicar.

## Cierre de archivo

Cuando terminemos todas las secciones de un archivo, entrega un resumen final con las secciones modificadas, las que quedaron igual y las observaciones pendientes.