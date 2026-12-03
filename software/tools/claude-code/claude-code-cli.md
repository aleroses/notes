# Claude Code CLI

[Claude Code](https://claude.com/product/claude-code)

## 1. Introducción

### 1.1 ¿Qué es Claude Code?

Claude Code es una herramienta de desarrollo asistida por IA que puede  
analizar un proyecto, utilizar herramientas, ejecutar comandos y  
modificar archivos para completar tareas.

### 1.2 Agente de IA

Un agente de IA es un sistema que percibe su entorno, toma decisiones y  
ejecuta acciones para alcanzar un objetivo. A diferencia de un _chatbot_  
que se limita a responder, un agente puede planificar pasos, utilizar  
herramientas y adaptar su proceso según los resultados.

### 1.3 Bucle agéntico (_agentic loop_)

Es el ciclo repetitivo de razonamiento, acción y observación que permite a un agente de IA avanzar hacia un objetivo de forma autónoma. En lugar de dar una sola respuesta y detenerse, el agente evalúa los resultados de cada paso y decide si debe seguir ejecutando acciones o si ya terminó la tarea.

**Fases del bucle agéntico**

1. **Pensar (planificar):** el modelo analiza el objetivo, revisa su memoria y decide cuál es el siguiente paso lógico.
2. **Actuar (ejecutar):** el agente invoca una herramienta externa (como buscar en internet, consultar una base de datos o ejecutar código).
3. **Observar (evaluar):** el sistema lee el resultado de esa acción, detecta si hubo errores y verifica si la información es suficiente.
4. **Iterar o finalizar:** si el objetivo aún no se cumple, vuelve al paso 1 con la nueva información; si está listo, entrega la respuesta final.

Diagrama visual

```mermaid
flowchart TD
    A([Inicio: Objetivo del usuario]) --> B[Pensar: Analizar contexto y planificar]
    B --> C{¿Requiere usar una herramienta?}
    C -- Sí --> D[Actuar: Ejecutar herramienta / API]
    D --> E[Observar: Recibir y evaluar resultado]
    E --> B
    C -- No --> F([Fin: Entregar respuesta final])
```

## 2. Instalación y configuración inicial

### 2.1 Interfaces: Versiones de Claude Code

Claude Code puede utilizarse desde distintas interfaces. Estos apuntes  
se centran en la CLI.

- CLI
- Desktop
- Web
- Mobile

### 2.2 Instalación

```bash
# Linux | macOS | WSL
curl -fsSL https://claude.ai/install.sh | bash
```

Al terminar, abre una terminal nueva y comprueba la instalación:

```bash
# Muestra la versión instalada
claude --version

# Muestra la ayuda
claude --help
```

La instalación nativa se actualiza sola en segundo plano.

Fuente: [Quickstart](https://code.claude.com/docs/en/quickstart), consultado 2026-11-29

### 2.3 Primer uso y autenticación

Desde la carpeta de tu proyecto:

```bash
# Inicia el modo interactivo
claude
```

En el primer inicio se elige un estilo y se inicia sesión mediante el navegador. Las opciones de autenticación descritas en los apuntes originales son:

- Claude Pro, Max, Team o Enterprise (recomendado).
- Claude Console (API con créditos prepago).
- Un proveedor cloud compatible (Bedrock, Google Cloud o Foundry).

Las credenciales quedan guardadas. Para cambiar de cuenta, usa `/login` dentro de la sesión.

Fuente: [Quickstart](https://code.claude.com/docs/en/quickstart), consultado 2026-11-29

## 3. Interfaz y comandos de terminal

### 3.1 Comandos de terminal

Estos comandos se ejecutan en la terminal del sistema, fuera de una sesión interactiva:

```bash
# Inicia el modo interactivo
claude

# Inicia con un prompt inicial
claude "tarea"

# Ejecuta una consulta puntual y sale
claude -p "consulta"

# Continúa la conversación más reciente de la carpeta actual
claude -c

# Retoma una conversación anterior; muestra un selector
claude -r # Muestra la lista de conversaciones
```

Fuente: [Quickstart](https://code.claude.com/docs/en/quickstart), consultado 2026-11-29

### 3.2 Comandos dentro de Claude Code

Los siguientes comandos se escriben en el prompt de una sesión interactiva.

```bash
# Muestra ayuda rápida de comandos
?

# Sale de Claude Code (también /quit; también Ctrl+D dos veces)
/exit

# Muestra la ayuda y los comandos disponibles
/help

# Cambia el modelo y lo guarda como predeterminado
/model

# Ajusta el nivel de esfuerzo: low a xhigh, max o auto
/effort

# Muestra el nivel actual
/effort status

# Abre los ajustes (tema, modelo, estilo de salida)
/config

# Muestra un QR para descargar la app móvil de Claude
/mobile

# Reporta un error o comparte la conversación (pide confirmación antes de enviar)
/bug

# Lecciones interactivas con demos animadas
/powerup

# Abre Claude FM, una radio lo-fi, en el navegador
/radio
```

#### Comandos para gestionar la conversación

```bash
# Retoma una conversación anterior o abre el selector
/resume

# Inicia una conversación nueva con el contexto vacío
/clear

# Permite volver a un punto anterior de la conversación o del código
# También permite resumir la conversación desde un mensaje elegido
/rewind
# Con el prompt vacío, `Esc + Esc` abre el mismo menú
# Con texto escrito, `Esc + Esc` solo borra el borrador, así que ahí hay que usar `/rewind`.

# Muestra el uso del contexto como una cuadrícula de colores
/context
# Si el contexto está casi lleno puedes usar /clear
# Con las felchas arriba abajo tienes los mensajes anteriores
# Expande el desglose por elemento
/context all

# Resume la conversación para liberar espacio de contexto y sigue en la misma
/compact
# Con instrucciones sobre qué conservar en el resumen
/compact enfócate en los cambios de la base de datos
```

Puedes dar una indicación a `/compact` para orientar el resumen:

```bash
/compact enfócate en los cambios de la base de datos
```

Con `/rewind`, `Esc` dos veces abre el menú si el prompt está vacío. Si hay texto escrito, la combinación borra el borrador; en ese caso utiliza `/rewind`.

#### Comandos auxiliares

```bash
# Pregunta sobre lo que ya está en la sesión sin interrumpir la tarea
/btw
# Esc | Enter | Space cierran la respuesta y vuelves a lo que hacía Claude
# Ni la pregunta ni la respuesta entran al historial
# No tiene herramientas: no lee archivos, no ejecuta comandos ni busca en la web

# Separa la sesión de la terminal y la deja corriendo en segundo plano
# La terminal queda libre para otra cosa
/background
# Con una última instrucción antes de separar la sesión
/background termina los tests y avísame
# Alias: /bg 
```

Notas:

- En `/btw`, `Esc`, `Enter` o `Space` cierran la respuesta y permiten volver a la tarea.
- La pregunta y la respuesta de `/btw` no se incorporan al historial de la conversación.
- `/btw` no utiliza herramientas: no lee archivos, no ejecuta comandos ni busca en la web.
- `/background` puede recibir una instrucción final, por ejemplo: `/background termina los tests y avísame`.

#### Inicialización y memoria

```bash
# Genera un CLAUDE.md inicial (ver la sección Memoria)
# Analiza el proyecto y crea o propone mejoras para CLAUDE.md
# Si ya existe, propone mejoras en vez de sobrescribirlo
/init en ingles

# AGENTS.md

# Gestiona los archivos de memoria (ver la sección Memoria)
# Lista tus archivos de memoria: CLAUDE.md, CLAUDE.local.md y otros, de usuario y de proyecto
# Incluye archivos que aún no existen: al seleccionarlos se crean
# Seleccionar un archivo lo abre en tu editor
# Enter: Interruptor para activar o desactivar Auto-memory: on / off
# Tiene una opción para abrir la carpeta de auto memory
/memory
# Enter: Activar o desactivar
```

Consulta los detalles en los capítulos **5. Memoria** y **6. Reglas e instrucciones** para evitar duplicar explicaciones.

Escribe `/` para ver los comandos y Skills disponibles.

**Fuentes:** [Commands](https://code.claude.com/docs/en/commands.md), [Memory](https://code.claude.com/docs/en/memory).

### 3.3. Referenciar archivos con `@`
  
```bash
# Escribe @ para abrir el menú de rutas
# Enter o Tab aceptan la ruta; Enter otra vez envía el mensaje
@filename

# Referencia una carpeta
@folder/

# Incluye varios archivos en el mismo mensaje
@file1.js y @file2.js
```

Consideraciones recogidas en los apuntes:

- Un archivo referenciado se incluye en la conversación si cabe en el límite de la herramienta Read (25 000 tokens por defecto).
- Un archivo de texto de más de 256 KB no se incluye.
- Referenciar una carpeta muestra el listado de archivos, no el contenido completo de cada uno.
- También se agregan al contexto los `CLAUDE.md` de la carpeta del archivo y de sus carpetas superiores.

**Fuente:** [Common workflows](https://code.claude.com/docs/en/common-workflows).

### 3.4. Ejecutar comandos de shell con `!`

Dentro de la sesión interactiva, el prefijo `!` ejecuta un comando directamente, sin pasarlo a Claude. La salida se agrega a la conversación para que Claude pueda responder sobre ella. 

``` bash
! cursor .
! git status
```

Para salir del modo shell, utiliza `Esc`, `Backspace` o `Ctrl+U` con el prompt vacío.

**Fuente:** [Modo interactivo](https://code.claude.com/docs/es/interactive-mode.md).

### 3.5. Atajos de teclado

```bash
# Interrumpe a Claude a mitad de turno (conserva lo que ya hizo)
# También cierra un diálogo abierto
Esc

# Con el prompt vacío: abre el menú de rebobinado
# Con texto en el prompt: borra el borrador (Up lo recupera)
Esc + Esc

# Alterna el pensamiento extendido
# (no tiene efecto en Opus 5.5, Sonnet 5.5, Haiku 5.5 ni Fable)
Alt + T

# Cambia de modelo sin borrar lo que escribiste
Alt + P

# Recorre los prompts que escribiste antes
# Si el texto ocupa varias filas, primero mueve el cursor
Up / Down

# Busca en el historial escribiendo parte del prompt
Ctrl + R

# Muestra el panel de ayuda de atajos (con el prompt vacío)
?
```

Notas: 

- Si el texto ocupa varias filas, mueve primero el cursor para recorrer el historial.
- El historial se guarda por carpeta de trabajo y sobrevive a `/clear`.
- En macOS, `Alt` corresponde a `Option`.
- La disponibilidad de algunos atajos depende del modelo y de la versión.

**Fuente:** [Modo interactivo](https://code.claude.com/docs/es/interactive-mode.md).

## 4. Sesiones y contexto

### 4.1. Conceptos

-   **Sesión (*session*):** conversación de trabajo en Claude Code.
-   **Ventana de contexto (*context window*):** capacidad limitada de información que el modelo puede considerar en una interacción.
-   **Tokens:** unidades utilizadas para representar y medir el texto y otros contenidos procesados.
-   **Compactación (*compaction*):** resumen del contexto de conversación para liberar espacio.
-   **Checkpoint:** punto de recuperación al que se puede regresar mediante las funciones disponibles.

### 4.2. Comandos relacionados

| Comando     | Para qué sirve |
| ----------- | -------------- |
| `/context` | Inspecciona el uso del contexto. |
| `/compact` | Resume la conversación y continúa en la misma sesión. |
| `/clear`   | Inicia una conversación nueva. |
| `/resume`  | Recupera una conversación anterior. |
| `/rewind`  | Permite volver a un punto anterior. |

**Importante:** limpiar el contexto de una sesión no equivale a borrar los archivos de memoria persistente.

### 4.3. Modos de permisos

Durante la sesión, `Shift + Tab` cambia entre los modos disponibles. La barra de estado muestra el modo activo.

```bash
Shift + Tab

# Manual mode: solicita permiso antes de editar archivos o ejecutar comandos.
# Accept edits: permite editar archivos sin pedir confirmación para cada edición.
# Plan mode: explora y planifica, pero no realiza cambios.
# Auto mode: un modelo clasificador revisa las acciones en lugar del usuario.
````

`Auto` reduce los avisos, pero no garantiza seguridad. Revisa las acciones y evita utilizarlo sin precaución en operaciones sensibles.

**Fuente:** [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md). 

## 5. Memoria

### 5.1. Visión general

Cada sesión de Claude Code comienza con un contexto de conversación nuevo. Para conservar información entre sesiones existen mecanismos de instrucciones y memoria:  

- **`CLAUDE.md`:** instrucciones que escribe el usuario para orientar el trabajo.    
- **Auto memory:** notas que Claude puede guardar a partir de correcciones, preferencias y contexto útil.

Estos archivos se incorporan como contexto. No son, por sí solos, una garantía de que Claude cumplirá cada instrucción.

### 5.2. `CLAUDE.md`

Es un archivo Markdown con instrucciones persistentes. Puede vivir en varios sitios, del más amplio al más específico (así se cargan, de modo que lo último que lee es lo más cercano a ti):

```bash
Orden de carga: de lo más amplio a lo más específico

1. Política gestionada          # Toda la organización (IT/DevOps)
   └── CLAUDE.md                # Linux y WSL: /etc/claude-code/
                                # macOS: /Library/Application Support/ClaudeCode/

2. ~/.claude/                   # Tú, en todos los proyectos
   └── CLAUDE.md                # Tus preferencias personales

3. tu-proyecto/                 # Este proyecto
   ├── CLAUDE.md                # Instrucciones del proyecto, compartidas por git
   ├── .claude/
   │   └── CLAUDE.md            # Alternativa al CLAUDE.md de la raíz
   └── CLAUDE.local.md          # Solo tuyo; añádelo a .gitignore
```

Incluye información que de otro modo tendrías que repetir: comandos de compilación, pruebas, convenciones y estructura del proyecto.

Recomendaciones de los apuntes:

- Procura mantener cada archivo por debajo de 200 líneas.    
- Utiliza instrucciones concretas y verificables.
- Por ejemplo, «Usa indentación de 2 espacios» es más útil que «Formatea bien el código».

### 5.3. `/init`

```bash
# Analiza el proyecto y genera un CLAUDE.md inicial
# con los comandos de build, pruebas y convenciones que descubre en el código
# Si ya existe, propone mejoras en vez de sobrescribirlo
/init

# Flujo interactivo de varias fases: se activa con una variable de entorno
export CLAUDE_CODE_NEW_INIT=1
```

Con la variable activada, `/init` pregunta qué configurar (`CLAUDE.md`, skills y hooks), explora tu código con un subagente, te hace preguntas y presenta una propuesta revisable antes de escribir nada.

`/init` también incorpora instrucciones de otras herramientas: reglas de Cursor (`.cursor/rules/` o `.cursorrules`) y `.github/copilot-instructions.md`. Con la variable activada, además `AGENTS.md` y los archivos de Devin, Windsurf y Cline. Para traer la configuración completa de otro agente (instrucciones, servidores MCP, comandos, subagentes y skills), existe `/import`.

Después de `/init`, refina el resultado con lo que Claude no descubriría solo.

### 5.4. `/memory`

`/memory` te deja ver y editar los archivos de memoria de Claude. La documentación habla de **dos sistemas**, y `/memory` toca los dos:

- **CLAUDE.md:** instrucciones que tú escribes (y las reglas de `.claude/rules/`). Claude las lee al inicio de cada sesión.
- **Auto memory:** notas que **Claude se escribe a sí mismo** según tus correcciones y preferencias. No escribes nada tú.

Auto memory guarda cuatro tipos de nota:

- `user`: tu rol, experiencia y preferencias de trabajo.
- `feedback`: correcciones que le das y enfoques que confirmas.
- `project`: trabajo en curso, plazos y decisiones que no se pueden deducir del código.
- `reference`: dónde encontrar información fuera del proyecto, como un gestor de incidencias.

Claude no guarda algo en cada sesión, y omite lo que puede derivar del código o lo que tu `CLAUDE.md` ya dice.

```bash
# Lista tus archivos de memoria, de usuario y de proyecto:
# CLAUDE.md, CLAUDE.local.md y otros
# Incluye archivos que aún no existen: al seleccionarlos se crean
# Seleccionar un archivo lo abre en tu editor
/memory
# Tiene un interruptor para activar o desactivar auto memory
# Enter: lo activa o desactiva (observado en mi terminal)
# Tiene una opción para abrir la carpeta de auto memory
```

Un editor gráfico como VS Code se abre en otra ventana y puedes seguir con la sesión. Un editor de terminal como Vim toma la terminal hasta que sales.

Para guardar algo, pídeselo a Claude. Según lo que digas, va a un sitio u otro:

```bash
# Claude lo guarda en auto memory
recuerda que siempre uso pnpm, no npm

# Claude lo escribe en CLAUDE.md
añade esto a CLAUDE.md
```

### 5.5. Auto memory

Claude guarda cuatro tipos de nota, sin que escribas nada:

- `user`: tu rol, experiencia y preferencias de trabajo.
- `feedback`: correcciones que le das y enfoques que confirmas.
- `project`: trabajo en curso, plazos y decisiones que no se deducen del código.
- `reference`: dónde encontrar información fuera del proyecto, como un gestor de incidencias.

No guarda algo en cada sesión: decide qué vale la pena recordar, y omite lo que puede derivar del código o lo que tu `CLAUDE.md` ya dice. Cuando guarda o lee una memoria, aparece un aviso como "Saved 2 memories" o "Recalled 2 memories".

```text
~/.claude/
└── projects/
    └── <proyecto>/
        └── memory/
            ├── MEMORY.md             # Índice, una línea por memoria; se carga al iniciar
            ├── user_role.md          # Una memoria
            └── feedback_testing.md   # Otra memoria
```

- Al iniciar solo se cargan las primeras 200 líneas o 25 KB de `MEMORY.md`. Los demás archivos se leen cuando hacen falta.
- Son archivos Markdown normales que puedes editar o borrar.
- Está activada por defecto en sesiones locales.

```bash
# Desactivarla en un proyecto: en .claude/settings.json
"autoMemoryEnabled": false

# Desactivarla con una variable de entorno
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
```

### 5.6. Dónde se guardan las instrucciones y la memoria

Es importante no confundir la carpeta de configuración del usuario con la carpeta `.claude` del repositorio.

Hay **dos carpetas `.claude` distintas**, y auto memory no está en la del proyecto:

```bash
~/.claude/                              # TU MÁQUINA (todos los proyectos)
├── CLAUDE.md                           # Tus instrucciones personales
├── settings.json                       # Ajustes (aquí se guarda autoMemoryEnabled)
├── rules/                              # Tus reglas personales
└── projects/
    └── <proyecto>/
        └── memory/                     # Auto memory de este proyecto (solo local)
            ├── MEMORY.md
            └── ...

tu-proyecto/                            # EL REPOSITORIO (se comparte con git)
├── CLAUDE.md                           # Instrucciones del proyecto
├── CLAUDE.local.md                     # Solo tuyas; va en .gitignore, no se comparte
└── .claude/
    └── rules/                          # Reglas del proyecto
```

- Las instrucciones y reglas **del proyecto** viajan con el repositorio, así que las comparte tu equipo.
- Auto memory es **local a tu máquina**: no se comparte entre equipos ni en la nube. Todos los worktrees del mismo repo usan la misma carpeta.

El flujo completo: `/init` crea el `CLAUDE.md`, `/memory` te deja abrirlo y editarlo, y auto memory va completando lo que Claude aprende de tus correcciones.

### 5.7. Comprobar qué instrucciones se cargaron

```bash
# Lista los archivos cargados bajo "Memory files"
/context all
```

En el desglose se pueden consultar los archivos de memoria cargados. Un `CLAUDE.md` de una subcarpeta puede cargarse bajo demanda cuando Claude trabaja con archivos de esa ubicación, por lo que no necesariamente aparece en el listado inicial.

### 5.8. Memoria y `/compact`

El archivo `CLAUDE.md` del proyecto permanece en disco y puede volver a incorporarse al contexto. En cambio, una instrucción que solo se dio durante la conversación puede no conservarse en el resumen. Si una instrucción debe persistir, conviene escribirla en el archivo correspondiente. Si quieres que persista, añádela al `CLAUDE.md`.

### 5.9. `AGENTS.md`

Claude lee el `AGENTS.md` del repo solo si no hay ningún `CLAUDE.md` en la carpeta de trabajo ni encima. Si hay ambos, lee solo los `CLAUDE.md`. Esto exige Claude Code v2.1.277 o posterior.

Para usar los dos, cambia **Project instructions** en `/config`. Para compartir un único archivo con otras herramientas, crea un `CLAUDE.md` junto al `AGENTS.md` con una línea de importación:

```
@AGENTS.md

## Claude Code

Usa plan mode para los cambios en `src/billing/`.
```

Fuente: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md), consultado 2026-12-01

## 6. Reglas

Las reglas dividen las instrucciones del proyecto en varios archivos `.md`, uno por tema, dentro de `.claude/rules/`. Mantienen las instrucciones modulares y evitan un `CLAUDE.md` enorme.

```bash
project/
├── .claude/
│   ├── CLAUDE.md           # Instrucciones principales del proyecto
│   └── rules/
│       ├── code-style.md   # Estilo de código
│       ├── testing.md      # Convenciones de pruebas
│       └── security.md     # Requisitos de seguridad
```

- Cada archivo cubre un solo tema, con un nombre descriptivo como `testing.md` o `api-design.md`.
- Se descubren todos los `.md` de forma recursiva, así que puedes usar subcarpetas como `frontend/` o `backend/`.
- Una regla sin `paths` se carga al iniciar la sesión, con la misma prioridad que `.claude/CLAUDE.md`.

### 6.2 Reglas condicionadas por ruta

Un archivo de reglas por ruta es **un archivo `.md` normal dentro de `.claude/rules/`**, igual que `testing.md` o `code-style.md`. La diferencia es que arriba del todo lleva un bloque pequeño, entre dos líneas `---`, que se llama _frontmatter_. Ahí va `paths`.

Cada regla tiene dos partes:

```
---                              ┐
paths:                           │ Frontmatter: DÓNDE aplica la regla
  - "src/api/**/*.ts"            │
---                              ┘

# Reglas de la API               ┐
                                 │ Contenido: QUÉ debe hacer Claude
- Todos los endpoints deben      │ (texto normal, como en un CLAUDE.md)
  validar la entrada             ┘
```

- **Frontmatter:** dice a qué archivos de tu proyecto aplica la regla.
- **Contenido:** son las instrucciones en texto normal. Claude solo ve esta parte, porque el frontmatter se quita antes de cargar la regla.

Con `paths` en el frontmatter, la regla solo se carga cuando Claude trabaja con archivos que coinciden con los patrones.

```bash
project/
├── .claude/
│   ├── CLAUDE.md
│   └── rules/
│       ├── code-style.md    # Sin paths: se carga siempre
│       └── api-design.md    # Con paths: solo para src/api/
└── src/
    ├── api/
    │   └── users.ts         # Coincide con el patrón
    └── components/
        └── Button.tsx       # No coincide
```

Se carga cuando Claude usa Read, Write o Edit sobre un archivo que coincide, o lo ve con un comando de Bash como `cat` o `head` sobre un solo archivo.

Para eso sirve: tus reglas de API no gastan contexto mientras trabajas en el frontend.

#### Los patrones

Los patrones se llaman _glob_ y dicen qué archivos coinciden. Los dos comodines básicos son:

- `*`: cualquier nombre de archivo.
- `**`: cualquier cantidad de subcarpetas.

```bash
# Archivos .ts en cualquier parte
**/*.ts

# Todo dentro de src/
src/**/*

# Archivos .md solo en la raíz, sin subcarpetas
/*.md

# Varias extensiones en un patrón
src/**/*.{ts,tsx}
```

Los patrones son relativos a la carpeta que contiene `.claude`. Puedes poner varios patrones como lista YAML. `paths` es el único campo que Claude Code lee del frontmatter: cualquier otro se ignora, y el frontmatter se quita antes de cargar la regla.

### 6.3 Reglas de usuario

Las reglas personales van en `~/.claude/rules/` y aplican a todos tus proyectos:

```text
~/.claude/rules/
├── preferences.md    # Tus preferencias de código
└── workflows.md      # Tus flujos de trabajo
```

Se cargan antes que las del proyecto, pero ninguna anula a la otra: si se contradicen, Claude puede seguir cualquiera, así que mantenlas coherentes.

### 6.4 Cuando usar Reglas, CLAUDE.md o skills

|**Mecanismo**|**Qué es y cuándo aplica**|
|-------------|--------------------------|
|`CLAUDE.md` |Lo que Claude debe saber en cada sesión (comandos de build, convenciones, estructura). Apunta a menos de 200 líneas por archivo.|
|Rules        |Instrucciones que solo importan en una parte del código. Con paths no gastan contexto el resto del tiempo.|
|Skills       |Procedimientos de varios pasos que solo se cargan cuando se invocan o cuando Claude los considera relevantes.|
|Hooks        |Lo que debe cumplirse siempre. Las reglas son contexto, no configuración obligatoria.|

Si una regla por ruta pasa del límite por archivo (40 000 caracteres con ventana de 200K), Claude solo recibe el inicio. Para ver qué reglas se cargan y cuándo, existe el hook `InstructionsLoaded`.

Fuente: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md), consultado 2026-12-01

## 7. Permisos, seguridad y automatización

### 7.1. Contexto frente a controles obligatorios

Es importante distinguir entre una instrucción que el modelo intenta

seguir y un control aplicado por el propio cliente.

- **`CLAUDE.md` y reglas:** son contexto. Claude intenta seguirlos, pero no hay garantía de cumplimiento estricto.
- **Hooks:** son deterministas. Ejecutan comandos de shell en momentos fijos (por ejemplo, antes de cada commit) y se aplican decida lo que decida Claude.
- **Ajustes como `permissions.deny`:** son vinculantes. Los hace cumplir el cliente, no Claude.

Si una instrucción es crítica, no la dejes solo en `CLAUDE.md`.

Ejemplo conceptual: escribir «nunca hagas push directo a `main`» en `CLAUDE.md` expresa una instrucción. Si una operación debe bloquearse técnicamente, se necesita un control de permisos o una automatización apropiada.

## 8. Extensibilidad

Extender el funcionamiento de Claude

### 8.1 comandos personalizados 

### 8.2 Skills


### 8.3. Hooks


### 8.4. MCP (*Model Context Protocol*)


### 8.5. Subagents


## Vinculante y determinista

Son dos palabras para decir "esto se cumple sí o sí, no depende de que Claude lo decida":

- **Vinculante:** obligatorio, no una sugerencia. Algo vinculante no se puede ignorar.
- **Determinista:** ante la misma situación da siempre el mismo resultado. No depende de la interpretación del modelo.

Se usan aquí por una distinción que hace la documentación:

- **`CLAUDE.md` y las reglas son contexto, no configuración obligatoria.** Claude las lee e intenta seguirlas, pero no hay garantía de cumplimiento estricto, sobre todo si son vagas o se contradicen. Es como una nota pegada en el monitor: casi siempre se sigue, pero alguien puede olvidarla.
- **Los hooks son deterministas.** Son comandos de shell que se ejecutan en momentos fijos del ciclo de vida, por ejemplo antes de cada commit o después de cada edición de archivo. Se aplican decidiera lo que decidiera Claude.
- **Los ajustes como `permissions.deny` también son vinculantes.** Los hace cumplir el cliente, no Claude.

Un ejemplo: si escribes "nunca hagas push directo a `main`" en el `CLAUDE.md`, Claude probablemente lo respete, pero no está garantizado. Si lo bloqueas con un hook o con `permissions.deny`, no hay forma de que ocurra. Fuente: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md), consultado 2026-12-01.