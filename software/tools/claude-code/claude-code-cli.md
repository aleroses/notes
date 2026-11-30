# Claude Code CLI

[Claude Code Docs: Instalación](https://code.claude.com/docs/en/quickstart)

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
# Muestra la ayuda y los comandos disponibles
/help

# Sale de Claude Code (alias /quit; también Ctrl+D dos veces)
/exit

# Inicia una conversación nueva con el contexto vacío
/clear

# Retoma una conversación anterior o abre el selector
/resume

# Abre los ajustes (tema, modelo, estilo de salida)
/config

# Cambia el modelo y lo guarda como predeterminado
/model

# Ajusta el nivel de esfuerzo: low a xhigh, max o auto
/effort

# Lecciones interactivas con demos animadas
/powerup

# Muestra un QR para descargar la app móvil de Claude
/mobile

# Reporta un error o comparte la conversación (pide confirmación antes de enviar)
/bug

# Abre Claude FM, una radio lo-fi, en el navegador
/radio
```

Escribe `/` para ver todos los comandos y skills disponibles.

Fuente: [Commands](https://code.claude.com/docs/en/commands.md), consultado 2026-11-29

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

## Atajos (por verificar)

```bash
Esc

Alt + T

# Comandos rápidos
?
```

## Atajos

```bash
Esc

D + Shift + Tab # Revisar posible error

Alt + T

Shit + Tab
	# accept edits on: cuando tenga que editar cosas lo hace sin pedir permiso
	# auto mode on: toma todas las decisiones
	# plan mode on: planifica pero no edita
```