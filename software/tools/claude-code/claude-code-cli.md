# Claude Code CLI

[Claude Code](https://claude.com/product/claude-code)

Cursos:

- [Claude Code: Curso completo desde cero](https://www.youtube.com/live/TCq7eZ9Lhc8?si=Tz6yLAe5Ryh_MClt)
- [Domina la IA local: Ollama, LM Studio](https://www.youtube.com/live/LQqv4M_NtNc?si=pc4l8gz-0kOnWwAJ)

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

#### Uso junto a editores de código y extensión para VS Code

Usar **Claude Code CLI** no te obliga a trabajar únicamente desde la terminal ni te impide abrir el proyecto en **VS Code**, Cursor u otro editor para navegar, editar o revisar los cambios visualmente. Ambos trabajan sobre los mismos archivos del repositorio en tiempo real: puedes pedirle tareas a Claude en la terminal mientras inspeccionas el código o los *diffs* de Git en tu editor (de hecho, desde la propia sesión puedes abrir el editor con `! code .` o `! cursor .`).

Además, existe la extensión oficial **Claude Code for VS Code**, que integra el agente directamente dentro del entorno gráfico del editor (disponible también para derivados como Cursor o Windsurf). Sirve para:

- **Interfaz visual integrada:** interactuar con Claude desde un panel lateral sin depender de la terminal pura.
- **Revisión de cambios (*diffs*) en línea:** visualizar las modificaciones propuestas directamente sobre los archivos abiertos, permitiendo aceptar o rechazar cambios de forma visual.
- **Contexto automático del editor:** compartir fácilmente con Claude el archivo activo, las líneas seleccionadas o los errores/diagnósticos detectados por el IDE.
- **Paridad de configuración:** reutiliza los mismos archivos `CLAUDE.md`, reglas, *skills*, *hooks* y servidores MCP que ya tengas configurados en la CLI[cite: 1].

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

/skills

/loop

/goal

/schedule

/fork

/recap

/permissions

/feedback

/code-review

/export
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

Extender el funcionamiento de Claude.

### 8.1 Comandos personalizados

Un comando personalizado es un prompt reutilizable que invocas con `/new-name`. Sirve cuando repites siempre las mismas instrucciones o el mismo procedimiento en el chat.

Los comandos se fusionaron con los skills: `.claude/commands/deploy.md` y `.claude/skills/deploy/SKILL.md` crean el mismo `/deploy`. Los archivos de `commands/` siguen funcionando, pero para trabajo nuevo se recomienda el skill, porque admite archivos de apoyo. Si hay un skill y un comando con el mismo nombre, gana el skill.

**Dónde se crean**

```text
~/.claude/                          # Personales: todos tus proyectos
└── skills/
    └── summarize-changes/
        └── SKILL.md                # /summarize-changes

project/                            # Del proyecto: se comparten con git
└── .claude/
    ├── commands/
    │   ├── review.md               # /review
    │   └── frontend/
    │       └── component.md        # /frontend:component
    └── skills/
        └── deploy/
            └── SKILL.md            # /deploy
```

- El nombre del comando es el nombre del archivo sin `.md`. Una subcarpeta lo agrupa con `:`.
- En un skill, el nombre es el de la carpeta, o el campo `name` si lo defines.

**Cómo es un comando**

Un archivo Markdown con frontmatter opcional arriba y las instrucciones abajo:

```markdown
---
description: Corrige un issue de GitHub
argument-hint: [issue-number]
disable-model-invocation: true
---

Corrige el issue $ARGUMENTS siguiendo nuestros estándares:

1. Lee la descripción del issue
2. Entiende los requisitos
3. Implementa la corrección
4. Escribe las pruebas
```

```bash
# Campos del frontmatter (todos opcionales)

# Qué hace y cuándo usarlo (recomendado): Claude lo usa para decidir si lo carga solo
description:

# Pista que aparece al autocompletar
argument-hint:

# true: Claude no lo invoca solo, solo tú con /nombre
disable-model-invocation:

# Herramientas que Claude puede usar sin pedir permiso durante ese turno
allowed-tools:
```

**Cómo se usa**

```bash
# El nombre va al inicio del mensaje
/fix-issue 123

# Varios argumentos; las comillas agrupan palabras
/migrate-component "Search Bar" JavaScript TypeScript

# Lista los skills disponibles
/skills
```

Si escribes el nombre después de texto (`ve y /deploy a staging`), no se ejecuta directo: solo le das permiso a Claude para usarlo.

**Cómo funciona**

- Al invocarlo, el contenido del archivo entra a la conversación como **un solo mensaje** y se queda en el contexto en los turnos siguientes. Claude no vuelve a leer el archivo.
- Los argumentos se sustituyen en el texto:

```bash
# Todo lo que escribiste después del nombre
$ARGUMENTS

# Por posición, empezando en 0
$0   $1   $2

# Con nombre: se declaran en el frontmatter, por ejemplo arguments: [issue, branch]
$issue   $branch
```

- Si ningún marcador recibe los argumentos, Claude Code los agrega al final como `ARGUMENTS: <valor>`.
- Claude también puede invocar un comando por su cuenta cuando encaja con la `description`. Para acciones con efectos (`/commit`, `/deploy`), usa `disable-model-invocation: true`.
- Con `` !`comando` `` se ejecuta un comando de shell **antes** de enviar el prompt, y su salida reemplaza esa línea:

```markdown
## Cambios actuales

!`git diff HEAD`

Resume los cambios de arriba y señala riesgos.
```

- Si ese comando falla, se cancela toda la invocación.

**Convertir un comando en skill**

```bash
# Mueve el archivo; sigues escribiendo /deploy
.claude/commands/deploy.md  →  .claude/skills/deploy/SKILL.md
```

Fuente: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md), consultado 2026-12-03

### 8.2 Skills

```bash
/skills
```

Un skill es una carpeta con un archivo `SKILL.md` que contiene instrucciones. Claude lo usa cuando es relevante, o tú lo invocas con `/nombre`. Siguen el estándar abierto Agent Skills, con extras propios de Claude Code.

Crea uno cuando pegas siempre las mismas instrucciones en el chat, o cuando una sección de `CLAUDE.md` ya es un procedimiento y no un dato. A diferencia del `CLAUDE.md`, el cuerpo de un skill solo se carga cuando se usa, así que el material largo casi no cuesta contexto.

**Estructura**

```text
mi-skill/
├── SKILL.md          # Obligatorio: frontmatter + instrucciones
├── reference.md      # Detalle: se carga solo cuando hace falta
├── examples.md       # Ejemplos: se carga solo cuando hace falta
└── scripts/
    └── helper.py     # Se ejecuta, no se carga al contexto
```

- Referencia los archivos de apoyo desde `SKILL.md` para que Claude sepa qué contiene cada uno.
- Mantén `SKILL.md` por debajo de 500 líneas.

**Cómo se crea**

```bash
# Un skill personal sirve en todos tus proyectos
mkdir -p ~/.claude/skills/summarize-changes
```

```markdown
---
description: Resume los cambios sin commitear y señala riesgos. Úsalo cuando pregunten qué cambió o pidan un mensaje de commit.
---

## Cambios actuales

!`git diff HEAD`

## Instrucciones

Resume los cambios en dos o tres puntos y lista los riesgos que veas.
```

- Se guarda como `~/.claude/skills/summarize-changes/SKILL.md`.
- Todos los campos del frontmatter son opcionales, pero `description` es recomendado.
- El nombre del comando es el de la carpeta, o el campo `name` si lo defines.

**Dónde viven**

```text
Enterprise                          # Todos los usuarios de la organización
└── .claude/skills/<nombre>/SKILL.md

~/.claude/skills/<nombre>/          # Personal: todos tus proyectos
└── SKILL.md

tu-proyecto/.claude/skills/<nombre>/   # Proyecto: se comparte con git
└── SKILL.md

<plugin>/skills/<nombre>/           # Plugin: se invoca como /plugin:nombre
└── SKILL.md
```

Si hay el mismo nombre en varios niveles, gana enterprise sobre personal, y personal sobre proyecto.

**Cómo se usa**

```bash
# Directo: el nombre va al inicio del mensaje
/summarize-changes

# Automático: pides algo que coincide con la description
¿Qué cambié?

# Lista tus skills (no muestra los incluidos)
/skills

# Si un skill nuevo no aparece
/reload-skills
```

Claude Code incluye skills propios, como `/code-review`, `/debug`, `/batch`, `/loop`, `/doctor` y `/claude-api`.

**Cómo funciona**

- Las `description` de todos tus skills están siempre en el contexto, para que Claude sepa qué existe. El cuerpo solo se carga al invocarlo.
- `description` y `when_to_use` juntos se recortan a 1 536 caracteres, así que pon el caso de uso principal al principio.
- Tras invocarlo, el contenido entra como un solo mensaje y **se queda en el contexto** de los turnos siguientes. Claude no relee el archivo.
- Por eso, escribe instrucciones válidas para toda la tarea: "Ejecuta las pruebas tras cada edición" y no "Ejecuta las pruebas".
- Con `/compact`, Claude Code vuelve a adjuntar cada skill invocado, pero solo conserva sus primeros 5 000 tokens, con un tope combinado de 25 000. Pon lo importante al principio.
- Si Claude deja de seguir un skill a mitad de sesión, invócalo otra vez. Y si algo debe cumplirse siempre, usa un hook.

**Tipos de contenido**

```yaml
# Referencia: conocimiento que Claude aplica a tu trabajo
---
name: api-conventions
description: Patrones de diseño de API de este código
---
Usa nombres RESTful. Devuelve errores con un formato consistente.
```

```yaml
# Tarea: pasos para una acción concreta, que sueles invocar tú
---
name: deploy
description: Despliega la aplicación a producción
disable-model-invocation: true
---
1. Ejecuta las pruebas
2. Compila
3. Despliega
```

**Quién puede invocarlo**

```bash
# (por defecto) Tú y Claude

# Solo tú; Claude no lo usa por su cuenta (para /commit, /deploy...)
disable-model-invocation: true

# Solo Claude; no aparece en el menú / (conocimiento de fondo)
user-invocable: false
```

**Campos extra respecto a los comandos**

```bash
# Ejecuta el skill en un subagente aislado, sin tu historial
# Solo tiene sentido si el skill trae una tarea con instrucciones explícitas
context: fork
agent: Explore

# Herramientas que Claude puede usar sin pedir permiso durante ese turno
# El permiso se borra con tu siguiente mensaje; no restringe qué herramientas existen
allowed-tools: Bash(git add *) Bash(git commit *)

# Glob de archivos que activan el skill (mismo formato que las reglas por ruta)
paths: "src/api/**/*.ts"

# Modelo y esfuerzo para ese turno
model:
effort:
```

**Si no se activa**

- Revisa que la `description` tenga las palabras que dirías de forma natural.
- Invócalo directo con `/nombre`. Si tampoco funciona, el nombre puede tener caracteres no permitidos.
- Si el YAML del frontmatter está mal, el skill carga sin metadatos y `/nombre` funciona, pero Claude no puede emparejarlo por la `description`. Usa `claude --debug` para ver el error.
- Si Claude lo activa demasiado, haz la descripción más específica o añade `disable-model-invocation: true`.

**Compartir y gestionar**

- Proyecto: haz commit de `.claude/skills/`.
- Plugin: crea una carpeta `skills/` dentro del plugin.
- `/skill-doctor` muestra el costo de contexto de cada skill y cuáles nunca usaste (requiere v2.1.252 o posterior).
- `skillOverrides` en los ajustes controla la visibilidad sin editar el `SKILL.md`: `on`, `name-only`, `user-invocable-only` y `off`.

Tambien existen [Skills](https://www.skills.sh/) creadas por la comunidad.

Pudes probar añadiendo [Playwright](https://playwright.dev/) en algo como:

```bash
Añade el MCP a nivel del proyecto de playwright
```

```bash
# También con el npx de la misma web de playwright
! claude mcp add playwright npx @playwright/mcp@latest
```

Fuente: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md), consultado 2026-12-03

### 8.3 MCP (*Model Context Protocol*)

```bash
/mcp
```

MCP es un estándar abierto para conectar herramientas de IA con sistemas externos. Un servidor MCP da a Claude Code acceso a tus herramientas, bases de datos y APIs.

Conecta un servidor cuando te encuentres copiando datos al chat desde otra herramienta, como un gestor de incidencias o un panel de monitoreo. Con el servidor conectado, Claude lee y actúa sobre ese sistema directamente.

```bash
# Ejemplos de lo que puedes pedir con servidores conectados
Implementa la funcionalidad del issue ENG-4521 y crea un PR en GitHub
Busca en la base de datos PostgreSQL los emails de 10 usuarios aleatorios
Revisa Sentry para ver el uso de esta funcionalidad
```

**Cómo se añade un servidor**

```bash
# Remoto por HTTP (la opción recomendada)
claude mcp add --transport http <nombre> <url>
claude mcp add --transport http notion https://mcp.notion.com/mcp

# Remoto con token en una cabecera
claude mcp add --transport http secure-api https://api.example.com/mcp \
  --header "Authorization: Bearer tu-token"

# Local por stdio: Claude Code lanza el servidor como un proceso en tu máquina
# El -- separa las opciones de Claude de la orden que arranca el servidor
claude mcp add --transport stdio airtable --env AIRTABLE_API_KEY=TU_CLAVE \
  -- npx -y airtable-mcp-server

# Desde un JSON
claude mcp add-json <nombre> '{"type":"http","url":"https://api.example.com/mcp"}'
```

- **HTTP:** para servicios en la nube.
- **stdio:** para herramientas con acceso directo al sistema o scripts propios.
- **SSE:** está obsoleto. Usa HTTP donde puedas.
- **WebSocket:** solo con `add-json` o `.mcp.json`, y sin OAuth.
- Una entrada JSON con `url` pero sin `type` es un error, porque Claude Code la lee como stdio.

**Alcances (dónde se guarda)**

```text
~/.claude.json
├── projects
│   └── /ruta/a/tu/proyecto
│       └── mcpServers          # local: solo tú, solo este proyecto (por defecto)
└── mcpServers                  # user: solo tú, todos tus proyectos

tu-proyecto
└── .mcp.json                   # project: todo el equipo, vía git
```

```bash
# Local (por defecto)
claude mcp add --transport http stripe https://mcp.stripe.com

# Para todos tus proyectos
claude mcp add --transport http hubspot --scope user https://mcp.hubspot.com/anthropic

# Para el equipo: escribe en .mcp.json
claude mcp add --transport http shared --scope project https://example.com/mcp
```

Si el mismo servidor está definido en varios sitios, Claude Code usa una sola definición completa, sin mezclar campos. El orden de prioridad es: local, proyecto, usuario, plugins y conectores de claude.ai.

**`.mcp.json`**

```json
{
  "mcpServers": {
    "api-server": {
      "type": "http",
      "url": "${API_BASE_URL:-https://api.example.com}/mcp",
      "headers": {
        "Authorization": "Bearer ${API_KEY}"
      }
    }
  }
}
```

- `${VAR}` y `${VAR:-valor}` permiten compartir el archivo sin subir claves.
- Cuando alguien clona el repo, Claude Code pide aprobar los servidores del proyecto antes de usarlos. Para reiniciar esa decisión: `claude mcp reset-project-choices`.

**Gestionar y comprobar**

```bash
# Lista los servidores con su estado de salud
claude mcp list

# Detalles de uno
claude mcp get notion

# Quita uno
claude mcp remove notion

# Dentro de la sesión: estado, autenticación, activar o desactivar
/mcp
```

Estados que verás: conectado, necesita autenticación, falló la conexión y pendiente de aprobación. Para quitar un servidor de un proyecto sin borrar su configuración, desactívalo desde `/mcp`.

**Autenticación**

```bash
# Dentro de la sesión: abre el flujo OAuth en el navegador
/mcp

# Desde la terminal
claude mcp login <nombre>
claude mcp logout <nombre>
```

OAuth 2.0 funciona con servidores HTTP. Los tokens se guardan de forma segura y se renuevan solos. Si pasas una cabecera `Authorization` propia, Claude Code la usa como credencial y no recurre a OAuth.

**Cómo funciona**

- No necesitas nombrar el servidor en tu prompt: Claude elige las herramientas relevantes por su cuenta.
- Un servidor puede cambiar sus herramientas mientras está conectado, y Claude Code actualiza la lista sin que reconectes.
- Si un servidor remoto se cae a mitad de sesión, Claude Code intenta reconectar hasta cinco veces.
- Una llamada a una herramienta MCP que dura más de dos minutos pasa a una tarea en segundo plano, que ves en `/tasks`.
- Los prompts de un servidor MCP pueden aparecer como comandos en el menú `/`.
- Un servidor puede empujar mensajes a tu sesión (por ejemplo, resultados de CI) mediante los canales.

**Seguridad**

- Conecta solo servidores en los que confíes: los que traen contenido externo pueden exponerte a inyección de prompts.
- Para bases de datos, usa un usuario de solo lectura en la cadena de conexión.
- Las claves de tu propia cuenta de Claude o de tu proveedor cloud no se expanden en `url` ni en `headers` de un servidor remoto. Se leen como vacías.

[Model Context Protocol](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)

Fuente: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md), consultado 2026-12-03

### 8.4 Plugins

Un plugin es una carpeta de componentes (skills, agentes, hooks, servidores MCP u otros) que Claude Code instala y carga como una sola unidad. Sirve para empaquetar y compartir una configuración completa en vez de copiar archivos sueltos.

Los skills, subagentes, hooks y MCP funcionan por separado sin ningún plugin. Úsalo cuando quieras varios de ellos juntos: para instalar el montaje de otra persona con un comando, o para compartir el tuyo y publicar versiones.

**Estructura**

```text
my-plugin
├── .claude-plugin
│   └── plugin.json         # Manifiesto: nombre, versión, descripción
├── skills
│   └── review
│       └── SKILL.md        # Se invoca como /my-plugin:review
├── agents
│   └── reviewer.md         # Subagente al que Claude puede delegar
├── hooks
│   └── hooks.json          # Hooks que corren en eventos del ciclo de vida
└── .mcp.json               # Servidores MCP que se conectan con el plugin
```

- Solo el manifiesto es el identificador del plugin: le da su nombre.
- Los skills de un plugin llevan el nombre del plugin como prefijo (`/plugin:skill`), así que no chocan con los tuyos.

**Marketplaces**

Un marketplace es un catálogo, no una tienda: un repositorio o carpeta con un archivo `.claude-plugin/marketplace.json` que lista plugins y dónde descargar cada uno. Se añade una vez, y luego se instalan plugins por nombre.

```bash
# Abre el gestor de plugins: pestañas Discover, Installed y Marketplaces
/plugin

# Añade un marketplace
/plugin marketplace add anthropics/claude-plugins-official

# Instala un plugin: nombre@marketplace
/plugin install commit-commands@claude-plugins-official

# Desinstala
/plugin uninstall commit-commands@claude-plugins-official

# Aplica los cambios sin reiniciar
/reload-plugins

# Lo apaga sin desinstalarlo (desde la terminal)
claude plugin disable
```

- Claude Code añade solo el marketplace oficial de Anthropic la primera vez que abres una sesión interactiva. Los demás los añades tú.
- El marketplace de plugins no es el sitio web Claude Marketplace (claude.com/marketplace).

**Alcances de instalación**

```text
User     # Solo tú, en todos tus proyectos
Project  # Todos los del repositorio, vía .claude/settings.json (cada uno lo instala en su máquina)
Local    # Solo tú, solo en este repositorio
```

**Cómo funciona**

- Para que un plugin funcione tiene que estar en tres capas: en los ajustes (marketplaces y plugins habilitados), en disco (`~/.claude/plugins/`) y cargado en la sesión (al iniciar o con `/reload-plugins`).
- Un plugin habilitado forma parte de **todas** las sesiones, aunque no lo uses. El nombre y la descripción de sus skills y agentes están en el contexto en cada turno, y el texto completo solo se carga cuando se usan.
- Sus servidores MCP corren junto a cada sesión y sus hooks se disparan en sus eventos.
- Para ver el costo antes de instalar, abre el plugin desde la pestaña **Marketplaces** de `/plugin`: los del marketplace oficial muestran un **Context cost**. Después, la pestaña **Installed** agrupa los **Not used recently**.

**Crear uno**

```bash
# Sin marketplace: carga el plugin directo desde su carpeta mientras lo desarrollas
claude --plugin-dir ./my-plugin
```

**Seguridad**

Un plugin ejecuta código con tus permisos de usuario, sea oficial o de terceros. Revisa qué contiene antes de instalarlo. Una organización puede restringir los marketplaces o forzar plugins con ajustes gestionados.

Fuente: [Plugins overview](https://code.claude.com/docs/en/plugins/overview.md), consultado 2026-12-03

### 8.5 Subagents

Un subagente es un asistente especializado que trabaja en su **propia ventana de contexto**, con su propio system prompt, sus propias herramientas y tus reglas de permisos. Hace la tarea y devuelve solo el resumen a la conversación principal.

Úsalo cuando una tarea secundaria inundaría tu conversación con resultados de búsqueda, logs o contenido de archivos que no volverás a necesitar. Define uno propio cuando sueles lanzar el mismo tipo de trabajador con las mismas instrucciones. Cada subagente hace sus propias peticiones, que cuentan para el mismo límite de uso que tu conversación principal.

**Los que ya vienen incluidos**

```bash
Explore            # Búsqueda y análisis del código; solo lectura (sin Edit ni Write)
Plan               # Investigación durante el plan mode; solo lectura
general-purpose    # Tareas de varios pasos que exploran y modifican; todas las herramientas
```

Claude los usa solo cuando conviene. Explore y Plan arrancan sin tus `CLAUDE.md`, para ser rápidos y baratos.

**Dónde se guardan**

```text
~/.claude                       # Personales: todos tus proyectos
└── agents
    └── code-reviewer.md

tu-proyecto                     # Del proyecto: se comparten con git
└── .claude
    └── agents
        ├── code-reviewer.md
        └── review                  # Las subcarpetas son solo para organizar
            └── security.md
```

- Se escanean de forma recursiva, y la identidad del subagente es su campo `name`, no la ruta.
- Si hay el mismo nombre en varios sitios, gana el de mayor prioridad: gestionado por la organización, flag `--agents` (solo esa sesión), proyecto, usuario y, al final, plugin.

**Cómo se crea**

La forma más simple es pedírselo a Claude:

```bash
# Descríbelo y di dónde guardarlo
Crea un subagente personal code-improver en ~/.claude/agents/ que revise
archivos y sugiera mejoras. Que sea de solo lectura y use Sonnet.
```

```markdown
---
name: code-improver
description: Revisa código y sugiere mejoras. Úsalo después de escribir o modificar código.
tools: Read, Grep, Glob
model: sonnet
---

Eres un especialista en mejorar código. Para cada problema, explica la causa,
muestra el código actual y propón una versión mejorada.
```

- Es un archivo Markdown: el frontmatter configura y el **cuerpo es el system prompt**.
- Solo `name` y `description` son obligatorios. La `description` es lo que Claude usa para decidir cuándo delegar. Incluir "use proactively" anima a delegar solo.
- Claude Code vigila las carpetas `agents/`: detecta un archivo nuevo en unos segundos. Solo hace falta reiniciar si `~/.claude/agents/` no existía cuando empezó la sesión.
- Desde la v2.1.198, `/agents` ya no abre un asistente de creación: solo te recuerda que se lo pidas a Claude o que edites los archivos.

**Campos del frontmatter**

```bash
# Herramientas permitidas. Si se omite, hereda todas
tools: Read, Grep, Glob

# Herramientas a quitar de las heredadas
disallowedTools: Write, Edit

# sonnet, opus, haiku, fable, un ID completo o inherit
model:

# Modo de permisos propio (si tu sesión está en auto o acceptEdits, se ignora)
permissionMode:

# Skills que se precargan completos en su contexto al arrancar
skills:

# Servidores MCP solo para este subagente (así no ocupan contexto en la conversación principal)
mcpServers:

# Hooks que corren solo mientras está activo
hooks:

# Memoria persistente entre conversaciones: user, project o local
memory: project

# Límite de turnos antes de detenerse
maxTurns:

# worktree: trabaja en una copia aislada del repositorio
isolation: worktree
```

Si escribes mal un campo, Claude Code lo ignora sin avisar. Para encontrarlo, usa `claude --debug`.

**Cómo se usa**

```bash
# Automático: Claude decide según tu pedido y la description
Revisa los cambios que hice

# Lenguaje natural: nómbralo
Usa el subagente test-runner para arreglar los tests que fallan

# @-mención: elígelo del autocompletado, para una tarea
@"code-reviewer (agent)" revisa los cambios de auth

# Toda la sesión actúa como ese subagente
claude --agent code-reviewer

# Predeterminado para un proyecto: en .claude/settings.json
"agent": "code-reviewer"
```

**Cómo funciona**

- Empieza con un contexto **nuevo**: no ve tu historial, ni los archivos que Claude ya leyó. Claude le escribe un mensaje de delegación con la tarea, y el subagente trabaja desde ahí.
- Sí recibe tus `CLAUDE.md` (salvo Explore y Plan), el estado de git y los skills que listes en `skills`. No recibe tu auto memory ni tu estilo de salida.
- Si una regla debe llegar al subagente, repítela en el prompt cuando delegues.
- Por defecto, los subagentes que Claude lanza desde la conversación principal corren **en segundo plano**, y en ese caso tienen un conjunto de herramientas más reducido. Los ves con `/tasks`.
- Puede lanzar sus propios subagentes hasta tres capas de profundidad. Para cortarlo, quita `Agent` de su lista `tools`.
- Cada invocación crea una instancia nueva. Para continuar una, pídele a Claude que la reanude: conserva todo su historial.
- La salida de un subagente se escanea antes de que Claude la lea, por si trae instrucciones que imitan al sistema. No sustituye restringir qué puede alcanzar.

**Ejemplos de uso**

```bash
# Aislar operaciones con mucha salida
Usa un subagente para correr los tests y reportar solo los que fallan

# Investigación en paralelo
Investiga los módulos de auth, base de datos y API en paralelo con subagentes distintos

# Encadenar
Usa code-reviewer para encontrar problemas de rendimiento, y luego optimizer para corregirlos
```

Varios subagentes que devuelven resultados largos pueden consumir mucho contexto de la conversación principal.

**Fork**

Un fork es un subagente que hereda **toda** la conversación hasta ese momento, en vez de empezar de cero. Úsalo cuando cualquier otro subagente necesitaría demasiado contexto.

```bash
# Crea un fork que corre en segundo plano mientras sigues trabajando
/subtask redacta tests unitarios para los cambios del parser
```

Su resultado llega como un mensaje a tu conversación. Como comparte el system prompt y las herramientas con la conversación principal, reutiliza su caché y cuesta menos que un subagente nuevo.

**¿Subagente o conversación principal?**

- **Conversación principal:** si necesitas ir y venir, si varias fases comparten mucho contexto, o si es un cambio rápido y puntual.
- **Subagente:** si la tarea genera mucha salida que no necesitas, si quieres restringir herramientas, o si el trabajo es autocontenido y devuelve un resumen.
- **Skill:** si quieres un procedimiento reutilizable que corra en el contexto principal.
- **`/btw`:** para una pregunta sobre algo que ya está en la conversación.

Fuente: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md), consultado 2026-12-03

### 8.6. Hooks

Los **hooks** son comandos de shell automáticos y **deterministas** que se ejecutan en momentos fijos del ciclo de vida de Claude Code (por ejemplo, antes/después de editar archivos o antes de un commit). A diferencia de `CLAUDE.md` o las reglas —que son contexto y pueden pasarse por alto—, un hook se cumple sí o sí.

#### ¿Solo se usan a través de `/hooks` o hay otras formas?

**No**, no se limitan a un comando interactivo `/hooks`. De hecho, se configuran principalmente mediante **archivos de configuración JSON** (y también pueden venir empaquetados dentro de plugins o definirse de forma acotada en subagentes):

- **Archivos `settings.json`:** se definen en la configuración del usuario (`~/.claude/settings.json`), del proyecto (`.claude/settings.json`) o local (`.claude/settings.local.json`) asociando eventos del ciclo de vida con comandos a ejecutar.
    
- **Plugins:** un plugin puede incluir su propio `hooks/hooks.json` que se activa al cargar el plugin.
    
- **Subagentes:** pueden declarar `hooks` en su frontmatter para que apliquen solo mientras ese subagente está activo.
    
- **Gestión interactiva:** dentro de la sesión puedes revisar o gestionar hooks configurados desde los ajustes/menús interactivos (como `/config` o el gestor correspondiente).
    

#### Estructura de archivos típica

```bash
proyecto/
├── .claude/
│   ├── settings.json          # Hooks compartidos del proyecto (vía Git)
│   └── settings.local.json    # Hooks personales solo para tu entorno local
└── scripts/
    └── lint-check.sh          # Script invocado por el hook
```

#### Puntos clave

- **Deterministas y obligatorios:** se ejecutan según el evento configurado, sin depender de que el modelo decida seguir una instrucción.
- **Ideales para controles estrictos:** formateo automático, linters, validaciones de seguridad o bloqueos antes de acciones sensibles.
- **Cuidado con permisos y seguridad:** corren con tus permisos de usuario, por lo que conviene revisar bien qué comandos ejecutan (especialmente en repositorios o plugins de terceros).

## Vinculante y determinista

Son dos palabras para decir "esto se cumple sí o sí, no depende de que Claude lo decida":

- **Vinculante:** obligatorio, no una sugerencia. Algo vinculante no se puede ignorar.
- **Determinista:** ante la misma situación da siempre el mismo resultado. No depende de la interpretación del modelo.

Se usan aquí por una distinción que hace la documentación:

- **`CLAUDE.md` y las reglas son contexto, no configuración obligatoria.** Claude las lee e intenta seguirlas, pero no hay garantía de cumplimiento estricto, sobre todo si son vagas o se contradicen. Es como una nota pegada en el monitor: casi siempre se sigue, pero alguien puede olvidarla.
- **Los hooks son deterministas.** Son comandos de shell que se ejecutan en momentos fijos del ciclo de vida, por ejemplo antes de cada commit o después de cada edición de archivo. Se aplican decidiera lo que decidiera Claude.
- **Los ajustes como `permissions.deny` también son vinculantes.** Los hace cumplir el cliente, no Claude.

Un ejemplo: si escribes "nunca hagas push directo a `main`" en el `CLAUDE.md`, Claude probablemente lo respete, pero no está garantizado. Si lo bloqueas con un hook o con `permissions.deny`, no hay forma de que ocurra. Fuente: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md), consultado 2026-12-01.