# Claude Code CLI

[Claude Code](https://claude.com/product/claude-code)

## Agente de IA

Es un sistema de inteligencia artificial que percibe su entorno, toma decisiones y ejecuta acciones de forma autónoma para cumplir un objetivo. A diferencia de un _chatbot_ tradicional que solo responde preguntas, un agente planifica pasos, usa herramientas externas y adapta su proceso según los resultados que obtiene.

### Bucle agéntico

Un **bucle agéntico** (_agentic loop_) es el ciclo repetitivo de razonamiento, acción y observación que permite a un agente de IA avanzar hacia un objetivo de forma autónoma. En lugar de dar una sola respuesta y detenerse, el agente evalúa los resultados de cada paso y decide si debe seguir ejecutando acciones o si ya terminó la tarea.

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

## Versiones de Claude Code

- CLI
- Desktop
- Web
- Mobile

## Instalación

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

## Primer uso

Desde la carpeta de tu proyecto:

```bash
# Inicia el modo interactivo
claude
```

La primera vez pide elegir el estilo a usar. Luego pide iniciar sesión en el navegador con una de estas cuentas:

- Claude Pro, Max, Team o Enterprise (recomendado).
- Claude Console (API con créditos prepago).
- Un proveedor cloud compatible (Bedrock, Google Cloud o Foundry).

Las credenciales quedan guardadas. Para cambiar de cuenta, usa `/login` dentro de la sesión.

Fuente: [Quickstart](https://code.claude.com/docs/en/quickstart), consultado 2026-11-29

## Comandos de terminal

```bash
# Inicia el modo interactivo
claude

# Inicia con un prompt inicial
claude "tarea"

# Ejecuta una consulta puntual y sale
claude -p "consulta"

# Continúa la conversación más reciente de la carpeta actual
claude -c

# Retoma una conversación anterior
claude -r
```

Fuente: [Quickstart](https://code.claude.com/docs/en/quickstart), consultado 2026-11-29

## Comandos dentro de la sesión

```bash
# Comandos rápidos
?

# Sale de Claude Code (alias /quit; también Ctrl+D dos veces)
/exit

# Muestra la ayuda y los comandos disponibles
/help

# Cambia el modelo y lo guarda como predeterminado
/model

# Lecciones interactivas con demos animadas
/powerup

# Inicia una conversación nueva con el contexto vacío
/clear

# Retoma una conversación anterior o abre el selector
/resume

# Abre los ajustes (tema, modelo, estilo de salida)
/config

# Ajusta el nivel de esfuerzo: low a xhigh, max o auto
/effort
# Muestra el nivel actual
/effort status

# Muestra un QR para descargar la app móvil de Claude
/mobile

# Reporta un error o comparte la conversación (pide confirmación antes de enviar)
/bug

# Abre Claude FM, una radio lo-fi, en el navegador
/radio

# Pregunta sobre lo que ya está en la sesión sin interrumpir a Claude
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

# Vuelve la conversación y/o el código a un punto anterior
# También permite resumir la conversación desde un mensaje elegido
/rewind
# Con el prompt vacío, `Esc + Esc` abre el mismo menú
# Con texto escrito, `Esc + Esc` solo borra el borrador, así que ahí hay que usar `/rewind`.

# Muestra el uso del contexto como una cuadrícula de colores
# Incluye sugerencias para reducirlo
/context
# Si el contexto está casi lleno puedes usar /clear
# Con las felchas arriba abajo tienes los mensajes anteriores
# Expande el desglose por elemento
/context all

# Libera espacio resumiendo la conversación y sigue en la misma
/compact
# Con instrucciones sobre qué conservar en el resumen
/compact enfócate en los cambios de la base de datos

# Analiza el proyecto y genera un CLAUDE.md inicial
# Si ya existe, propone mejoras en vez de sobrescribirlo
/init en ingles

# AGENTS.md
```

Escribe `/` para ver todos los comandos y skills disponibles.

`/init` crea un `CLAUDE.md` con los comandos de build, pruebas y convenciones que descubre en tu código. Claude también puede leer el `AGENTS.md` del repo en lugar del `CLAUDE.md`.

Fuente: [Commands](https://code.claude.com/docs/en/commands.md), consultado 2026-11-29

Fuente: [How Claude remembers your project](https://code.claude.com/docs/en/memory), consultado 2026-11-30

## Referenciar archivos

```bash
# Escribe @ para abrir el menú de rutas
# Enter o Tab aceptan la ruta; Enter otra vez envía el mensaje
@filename

# Una carpeta
@folder/

# Varios archivos en un mismo mensaje
@file1.js y @file2.js
```

- Un archivo referenciado se incluye en la conversación si cabe en el límite de la herramienta Read (25 000 tokens por defecto). Un archivo de texto de más de 256 KB no se incluye.
- Una carpeta muestra el listado de archivos, no su contenido.
- También se agregan al contexto los `CLAUDE.md` de la carpeta del archivo y de sus carpetas superiores.

Fuente: [Common workflows](https://code.claude.com/docs/en/common-workflows), consultado 2026-11-30

## Comandos de shell con `!`

```bash
# Ejecuta el comando directo, sin pasar por Claude
# Su salida se agrega a la conversación y Claude responde a ella
! cursor .
! git status
```

Para salir del modo shell, usa `Esc`, `Backspace` o `Ctrl+U` con el prompt vacío.

Fuente: [Modo interactivo](https://code.claude.com/docs/es/interactive-mode.md), consultado 2026-11-30

## Modos de permisos

Con `Shift + Tab` se cambia de modo durante la sesión. La barra de estado muestra el modo activo.

```bash
Shift + Tab
	# manual mode on: pide permiso antes de editar archivos o ejecutar comandos
	# accept edits on: edita archivos sin pedir permiso
	# plan mode on: planifica y explora, pero no edita
	# auto mode on: un modelo clasificador revisa las acciones en vez de ti
```

`auto` reduce los avisos, pero no garantiza seguridad: no lo uses en operaciones sensibles sin revisar.

Fuente: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md), consultado 2026-11-29

## Atajos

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

El historial se guarda por carpeta de trabajo y sobrevive a `/clear`. En macOS, `Alt` es `Option`.

Fuente: [Modo interactivo](https://code.claude.com/docs/es/interactive-mode.md), consultado 2026-11-30