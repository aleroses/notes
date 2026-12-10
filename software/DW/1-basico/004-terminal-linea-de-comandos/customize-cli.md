# Personalizar Interfaz de Línea de Comandos

## Prompt en Linux

### Bash Shell

Pasos para personalizar el prompt de "Konsole" en Debian. [Ohmyposh](https://ohmyposh.dev/docs/installation/linux)

```bash
sudo apt update && sudo apt upgrade
sudo apt install curl

# Check your shell
echo $0
echo $SHELL

# Install Ohmyposh
curl -s https://ohmyposh.dev/install.sh | bash -s

# Verify that the binary works
/home/ghost/.local/bin/oh-my-posh --version
27.4.0 # 👈🏼👀

# Replace "ghost" with your username.
```

Añade ese directorio a tu `PATH`.

```bash
# Edit your file
vim ~/.bashrc
```

Ingresa esto al final del archivo, respeta el siguiente orden:

```bash
# Add local bin to PATH
export PATH=$PATH:$HOME/.local/bin

# Initialize oh-my-posh prompt
eval "$(oh-my-posh init bash --config $HOME/.cache/oh-my-posh/themes/bubblesextra.omp.json)"

# Replace “bubblesextra” with whatever theme you like
```

En Vim  primero usa `i`, pega usando `Ctrl + Shift + V`, guarda y cierra el archivo con `Esc` - `:wq`.

> Nota: Cambia `bubblesextra` por el tema que a ti te guste. Ver [Themes](https://ohmyposh.dev/docs/themes)

```bash
# Apply changes without closing the terminal
source ~/.bashrc

# Verify that which oh-my-posh displays:
which oh-my-posh

/home/ghost/.local/bin/oh-my-posh # 👈🏼👀
```

Instala fuentes necesarias:

```bash
# Install fonts
oh-my-posh font install

# You can install "Meslo" only
oh-my-posh font install meslo
```

Selecciona la fuente dentro de "Konsole" o la CLI que estés usando.

1. Crea un nuevo perfil:  
	- Entra en `Settings/Manage Profiles/+New..`
	- Dale un nombre `ghost`
	- Apply + Ok
2. Cambia de perfil:  
	- Switch Profile: `ghost`
3. Edita el perfil actual  
	- Edit Profile "ghost"
	- Appearance
	- Choose
	- Escoge alguno que te guste: `MesloLGL Nerd Font Mono`
	- Apply + Ok

> Nota: Si hiciste alguno de estos pasos y los cambios no se ven reflejados, solo reinicia tu ordenador. 👈🏼👀

### Zsh Shell

```bash
sudo apt update && sudo apt upgrade

# Install Zsh
sudo apt install zsh
zsh --version

# Make Zsh your default shell
chsh -s $(which zsh)

# ☠️ Restart your computer ☢️
sudo reboot

# Check your shell
echo $0
echo $SHELL

sudo apt install curl
```

Añade esta línea en tu `~/.zshrc`:

```bash
# Add local bin to PATH
export PATH="$PATH:$HOME/.local/bin"

# Initialize Oh My Posh for Zsh
eval "$(oh-my-posh init zsh --config ~/.cache/oh-my-posh/themes/bubbles.omp.json)"
```

```bash
source ~/.zshrc
which oh-my-posh
```

Igual que en `Bash` instala las fuentes: 

```bash
oh-my-posh font install
oh-my-posh font install meslo
```

Agrega la fuente en la terminal que estés usando en mi caso en "Konsole". Esto para que reconozca iconos.

1. Crea un nuevo perfil:  
	- Entra en `Settings/Manage Profiles/+New..`
	- Dale un nombre `ghost`
	- Apply + Ok
2. Cambia de perfil:  
	- Switch Profile: `ghost`
3. Edita el perfil actual  
	- Edit Profile "ghost"
	- Appearance
	- Choose
	- Escoge alguno que te guste: `MesloLGL Nerd Font Mono`
	- Apply + Ok

> Nota: Si hiciste alguno de estos pasos y los cambios no se ven reflejados, solo reinicia tu ordenador. 👈🏼👀

## Visual Studio Code

Para que el `font` funcione dentro de la terminal de VSC debes entrar a los `settings.json` y añadir esto:

```json
"terminal.integrated.fontFamily": "MesloLGM Nerd Font",
```

## Zsh: autocompletado, sugerencias y resaltado de sintaxis

Configuración para tener autocompletado con Tab (incluido Git), sugerencias basadas en el historial y colores en los comandos. Probado en Pop!_OS con COSMIC y zsh.

### 1. Comprobar la shell

```bash
echo $0        # debe mostrar /usr/bin/zsh
```

### 2. Instalar los plugins

```bash
sudo apt install zsh-autosuggestions zsh-syntax-highlighting
```

- **zsh-autosuggestions**: muestra en gris un comando usado antes; se acepta con la flecha →.
- **zsh-syntax-highlighting**: colorea los comandos (verde si existen, rojo si no).

### 3. Configurar `~/.zshrc`

```bash
nano ~/.zshrc
```

Contenido completo:

```zsh
export PATH="$HOME/.local/bin:$PATH"
eval "$(oh-my-posh init zsh --config ~/.config/oh-my-posh/bubbles.omp.json)"

# Historial (necesario para que las sugerencias persistan entre sesiones)
HISTFILE=~/.zsh_history
HISTSIZE=10000
SAVEHIST=10000
setopt SHARE_HISTORY        # comparte historial entre terminales abiertas
setopt HIST_IGNORE_DUPS     # no guarda comandos repetidos seguidos

# Autocompletado nativo de zsh (incluye Git)
autoload -Uz compinit && compinit
zstyle ':completion:*' menu select                       # menú navegable con flechas
zstyle ':completion:*' matcher-list 'm:{a-z}={A-Za-z}'   # ignora mayúsculas/minúsculas

# Plugins (syntax-highlighting SIEMPRE al final)
source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh
source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
```

### 4. Aplicar los cambios

```bash
source ~/.zshrc
```

### 5. Probar

- `git checkout <Tab>` → lista las ramas.
- `git add <Tab>` → lista los archivos modificados.
- Escribir el inicio de un comando ya usado → aparece en gris; → para aceptarlo.
- Escribir un comando inexistente → se ve en rojo.

### Notas

- `compinit` es lo que activa el autocompletado; zsh lo trae pero viene desactivado.
- El orden importa: `zsh-syntax-highlighting` debe cargarse en la última línea.
- El prompt lo gestiona Oh My Posh (tema `bubbles`); no hace falta Oh My Zsh.
- Si el autocompletado falla tras instalar algo nuevo, regenerar la caché:
  `rm -f ~/.zcompdump* && exec zsh`

---

```
  --first-color: #090b10;
  --second-color: #0f111a;
```