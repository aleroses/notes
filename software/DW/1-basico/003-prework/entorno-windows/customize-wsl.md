# Customize WSL

Guía para personalizar la terminal de WSL (Ubuntu u otra distribución) con un prompt moderno.

## Fuentes oficiales

- [Oh My Zsh (sitio oficial)](https://ohmyz.sh/)
- [Oh My Zsh (repositorio y README)](https://github.com/ohmyzsh/ohmyzsh)
- [Oh My Zsh (wiki: instalar Zsh, temas, plugins)](https://github.com/ohmyzsh/ohmyzsh/wiki)
- [Powerlevel10k (repositorio)](https://github.com/romkatv/powerlevel10k)
- [Oh My Posh (documentación)](https://ohmyposh.dev/)
- [Oh My Posh en Linux](https://ohmyposh.dev/docs/installation/linux)
- [Guía de Microsoft: prompt personalizado en WSL](https://learn.microsoft.com/windows/terminal/tutorials/custom-prompt-setup)
- [Tutorial en video](https://www.youtube.com/watch?v=235G6X5EAvM)

---

## 0. Qué es cada herramienta

|Herramienta       |Qué es                       |Shell|
|------------------|-----------------------------|---|
|**Zsh**           |El shell (reemplazo de bash) |-|
|**Oh My Zsh**     |Framework para administrar la configuración de Zsh (plugins, temas, atajos)|Solo Zsh|
|**Powerlevel10k** |Tema para Zsh (prompt), se instala encima de Oh My Zsh|Solo Zsh|
|**Oh My Posh**    |Motor de temas para el prompt, independiente|bash, zsh, fish, PowerShell|

Elige **una** de las dos rutas:

- **Ruta A: Oh My Posh.** Funciona con bash (el shell por defecto de WSL), no necesitas cambiar de shell.
- **Ruta B: Zsh + Oh My Zsh + Powerlevel10k.** Cambias de shell a Zsh y obtienes plugins y temas.

> Powerlevel10k indica en su README que el proyecto tiene **soporte muy limitado**. Para una configuración nueva, la Ruta A (Oh My Posh) es una opción más mantenida.

---

## 1. Preparar el sistema (común a ambas rutas)

Actualizar paquetes e instalar dependencias:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl git unzip
```

Verificar:

```bash
curl --version
git --version
unzip -v
```

Saber la arquitectura del equipo:

```bash
uname -m
```

|Resultado  |Significado         |
|-----------|--------------------|
|`x86_64`  |64 bits (Intel/AMD) |
|`aarch64` |ARM de 64 bits      |
|`armv7l`  |ARM de 32 bits      |

> Ya no hace falta instalar `zip`. Con `unzip` es suficiente.

---

## 2. Instalar una Nerd Font (común a ambas rutas)

Ambos prompts usan iconos y símbolos especiales. Sin una Nerd Font verás cuadros o signos `?`.

> **Importante en WSL:** la fuente se instala en **Windows**, no dentro de Linux. Windows Terminal usa las fuentes del sistema Windows.

### Para Oh My Posh (fuente recomendada: Meslo LGM NF)

Desde PowerShell en Windows:

```powershell
winget install JanDeDobbeleer.OhMyPosh --source winget
oh-my-posh font install meslo
```

Ver otras fuentes disponibles:

```powershell
oh-my-posh font list
```

Alternativa manual: descargar **Meslo** (u otra) desde [Nerd Fonts](https://www.nerdfonts.com/font-downloads), descomprimir, seleccionar los `.ttf` y elegir **Instalar para todos los usuarios**.

### Para Powerlevel10k (fuente recomendada: MesloLGS NF)

Descargar e instalar en Windows las 4 variantes (Regular, Bold, Italic, Bold Italic) desde el repositorio de medios de Powerlevel10k:

- [MesloLGS NF Regular.ttf](https://github.com/romkatv/powerlevel10k-media/raw/master/MesloLGS%20NF%20Regular.ttf)
- [MesloLGS NF Bold.ttf](https://github.com/romkatv/powerlevel10k-media/raw/master/MesloLGS%20NF%20Bold.ttf)
- [MesloLGS NF Italic.ttf](https://github.com/romkatv/powerlevel10k-media/raw/master/MesloLGS%20NF%20Italic.ttf)
- [MesloLGS NF Bold Italic.ttf](https://github.com/romkatv/powerlevel10k-media/raw/master/MesloLGS%20NF%20Bold%20Italic.ttf)

Doble clic en cada archivo e **Instalar**.

### Seleccionar la fuente en Windows Terminal

1. Abrir Windows Terminal
2. `Ctrl + ,` para abrir **Configuración**
3. Elegir el perfil de tu distribución (por ejemplo **Ubuntu**) o **Valores predeterminados**
4. **Apariencia**
5. **Tipo de fuente:**
    - Oh My Posh: `MesloLGM Nerd Font`
    - Powerlevel10k: `MesloLGS NF`
6. Guardar

> El nombre exacto puede variar un poco según cómo se instaló la fuente. Selecciónalo de la lista desplegable.

### Seleccionar la fuente en VS Code (terminal integrada)

En `settings.json`:

```json
{
  "terminal.integrated.fontFamily": "MesloLGM Nerd Font"
}
```

(Usa `MesloLGS NF` si elegiste Powerlevel10k.)

---

## 3. Ruta A: Oh My Posh

### 3.1 Comprobar `TERM`

Oh My Posh usa códigos de color ANSI. Si los colores no se ven bien, establece `TERM`.

Ver el valor actual:

```bash
echo $TERM
```

Cambiarlo en la sesión actual:

```bash
export TERM=xterm-256color
```

Hacerlo permanente:

```bash
echo 'export TERM=xterm-256color' >> ~/.bashrc
```

### 3.2 Instalar

```bash
curl -s https://ohmyposh.dev/install.sh | bash -s
```

Por defecto instala en `~/bin` o `~/.local/bin`, según cuál exista. Para elegir otra ruta:

```bash
curl -s https://ohmyposh.dev/install.sh | bash -s -- -d ~/bin
```

Si el comando no se encuentra, agrega la ruta al `PATH`:

```bash
echo 'export PATH=$PATH:$HOME/.local/bin' >> ~/.bashrc
source ~/.bashrc
```

Verificar:

```bash
oh-my-posh --version
```

Alternativa con Homebrew:

```bash
brew install jandedobbeleer/oh-my-posh/oh-my-posh
```

### 3.3 Activar en el shell

Saber qué shell usas:

```bash
oh-my-posh get shell
```

Agregar al final del archivo de configuración:

**Bash** (`~/.bashrc`):

```bash
eval "$(oh-my-posh init bash)"
```

**Zsh** (`~/.zshrc`):

```bash
eval "$(oh-my-posh init zsh)"
```

Recargar:

```bash
source ~/.bashrc
```

o

```bash
exec bash
```

### 3.4 Elegir y personalizar un tema

Catálogo: [ohmyposh.dev/docs/themes](https://ohmyposh.dev/docs/themes)

Aplicar un tema por nombre:

```bash
eval "$(oh-my-posh init bash --config jandedobbeleer)"
```

Exportar un tema a un archivo propio para editarlo:

```bash
oh-my-posh config export --config jandedobbeleer --output ~/.mytheme.omp.json
```

Usar tu archivo en `~/.bashrc`:

```bash
eval "$(oh-my-posh init bash --config ~/.mytheme.omp.json)"
```

Recarga automática mientras editas el tema:

```bash
oh-my-posh enable reload
```

> Si tu versión es antigua y no acepta el nombre del tema, descarga el `.omp.json` desde la página de temas y usa la ruta del archivo en `--config`.

### 3.5 Ejemplo final de `~/.bashrc`

```bash
export TERM=xterm-256color
export PATH=$PATH:$HOME/.local/bin
eval "$(oh-my-posh init bash --config ~/.mytheme.omp.json)"
```

### 3.6 Actualizar y desinstalar

Actualizar (volver a ejecutar el instalador):

```bash
curl -s https://ohmyposh.dev/install.sh | bash -s
```

Desinstalar:

```bash
rm "$(which oh-my-posh)"
```

Después elimina la línea `eval "$(oh-my-posh init ...)"` de tu `~/.bashrc` o `~/.zshrc`.

---

## 4. Ruta B: Zsh + Oh My Zsh + Powerlevel10k

### 4.1 Requisitos de Oh My Zsh

- **Zsh** instalado (se acepta v4.3.9 o superior, pero se prefiere 5.0.8 o más reciente)
- **curl** o **wget**
- **git** (se recomienda v2.4.11 o superior)

### 4.2 Instalar Zsh

```bash
sudo apt install -y zsh
zsh --version
```

Cambiar el shell por defecto:

```bash
chsh -s $(which zsh)
```

Cierra la sesión y vuelve a entrar. En WSL, desde **PowerShell** en Windows:

```powershell
wsl --shutdown
```

Luego abre de nuevo la terminal. Para comprobar el shell actual:

```bash
echo $SHELL
```

> La primera vez que abras Zsh sin configuración, puede aparecer el asistente `zsh-newuser-install`. Puedes salir con `q` porque Oh My Zsh creará el `~/.zshrc`.

### 4.3 Instalar Oh My Zsh

**Con curl** (comando oficial del [sitio oficial](https://ohmyz.sh/) y del repositorio):

```bash
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

**Con wget:**

```bash
sh -c "$(wget -O- https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

**Si `raw.githubusercontent.com` falla o está bloqueado** (algunos países e ISP lo bloquean), el proyecto ofrece un espejo oficial:

```bash
sh -c "$(curl -fsSL https://install.ohmyz.sh/)"
```

```bash
sh -c "$(wget -O- https://install.ohmyz.sh/)"
```

**Inspeccionar el script antes de ejecutarlo** (recomendado):

```bash
wget https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh
less install.sh
sh install.sh
```

**Instalación desatendida** (sin cambiar de shell ni abrir Zsh al terminar):

```bash
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended
```

**Instalación manual** (si ninguno de los scripts funciona):

```bash
git clone https://github.com/ohmyzsh/ohmyzsh.git ~/.oh-my-zsh
cp ~/.zshrc ~/.zshrc.orig 2>/dev/null
cp ~/.oh-my-zsh/templates/zshrc.zsh-template ~/.zshrc
chsh -s $(which zsh)
```

Directorio por defecto: `~/.oh-my-zsh`.

> **Nota sobre `raw.githubusercontent.com`:** este dominio es el que usa la instalación oficial. Es un servidor que entrega archivos de texto, por eso no tiene página de inicio y al buscarlo solo no verás nada. Si te da error al descargar el script, prueba el espejo `install.sh` de arriba o revisa tu conexión/DNS.

### 4.4 Plugins y temas de Oh My Zsh

Editar la configuración:

```bash
nano ~/.zshrc
```

Plugins (separados por espacios o saltos de línea, **sin comas**):

```bash
plugins=(
  git
)
```

Tema integrado (por ejemplo `agnoster`):

```bash
ZSH_THEME="agnoster"
```

- [Lista de plugins](https://github.com/ohmyzsh/ohmyzsh/wiki/Plugins)
- [Lista de temas](https://github.com/ohmyzsh/ohmyzsh/wiki/Themes)

Plugins recomendados de la comunidad (opcionales):

```bash
git clone --depth=1 https://github.com/zsh-users/zsh-autosuggestions ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-autosuggestions
git clone --depth=1 https://github.com/zsh-users/zsh-syntax-highlighting.git ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-syntax-highlighting
```

Activarlos en `~/.zshrc`:

```bash
plugins=(
  git
  zsh-autosuggestions
  zsh-syntax-highlighting
)
```

> Coloca `zsh-syntax-highlighting` al final de la lista de plugins.

Aplicar cambios:

```bash
source ~/.zshrc
```

### 4.5 Instalar Powerlevel10k

Requiere haber instalado la fuente **MesloLGS NF** en Windows (sección 2).

```bash
git clone --depth=1 https://github.com/romkatv/powerlevel10k.git ${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/themes/powerlevel10k
```

Editar `~/.zshrc` y cambiar el tema:

```bash
ZSH_THEME="powerlevel10k/powerlevel10k"
```

Reiniciar Zsh y ejecutar el asistente:

```bash
exec zsh
p10k configure
```

Volver a abrir el asistente en cualquier momento:

```bash
p10k configure
```

### 4.6 Actualizar y desinstalar

Actualizar Oh My Zsh:

```bash
omz update
```

Actualizar Powerlevel10k:

```bash
git -C "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/themes/powerlevel10k" pull
```

Desinstalar Oh My Zsh (revierte a tu configuración anterior de bash o zsh):

```bash
uninstall_oh_my_zsh
```

### 4.7 Usar Oh My Posh con Zsh y Oh My Zsh (opcional)

Es una configuración común en la comunidad, aunque no la he visto documentada en las guías oficiales que revisé. La idea es evitar que dos temas peleen por el prompt:

1. En `~/.zshrc` deja el tema de Oh My Zsh vacío:

```bash
ZSH_THEME=""
```

2. Conserva `source $ZSH/oh-my-zsh.sh` para los plugins.
3. Agrega Oh My Posh **después** de esa línea:

```bash
eval "$(oh-my-posh init zsh --config ~/.mytheme.omp.json)"
```

No uses Powerlevel10k y Oh My Posh a la vez.

---

## 5. Solución de problemas

|Problema|Solución|
|---|---|
|Se ven cuadros o `?` en vez de iconos|La Nerd Font no está instalada **en Windows** o no está seleccionada en la terminal|
|`oh-my-posh: command not found`|Agregar `~/.local/bin` al `PATH` (sección 3.2)|
|Colores raros o sin color|`export TERM=xterm-256color`|
|Los cambios no se aplican|`source ~/.bashrc`, `source ~/.zshrc` o `exec bash` / `exec zsh`|
|Falla el script de Oh My Zsh con `raw.githubusercontent.com`|Usar el espejo `https://install.ohmyz.sh/` o la instalación manual con `git clone`|
|Probar si tu red alcanza el dominio|`curl -I https://raw.githubusercontent.com` (responde con un código HTTP aunque no haya página de inicio)|
|Error por falta de `unzip`, `curl` o `git`|`sudo apt install -y curl git unzip`|
|`chsh` no cambia el shell en WSL|Ejecutar `wsl --shutdown` en PowerShell y abrir de nuevo la terminal|
|Prompt lento en `/mnt/c/...`|Es normal. Trabaja dentro del sistema de archivos de Linux (por ejemplo `~/proyectos`)|
|Powerlevel10k no muestra bien los iconos|Revisar que la fuente sea `MesloLGS NF` en Windows Terminal y en VS Code|

---

## 6. Checklist rápido

Esta es una lista de verificación que se usa **después** de seguir la guía.

**Común**

- [ ] `curl`, `git` y `unzip` instalados
- [ ] Nerd Font instalada **en Windows**
- [ ] Fuente seleccionada en Windows Terminal (y VS Code si lo usas)

**Ruta A: Oh My Posh**

- [ ] `TERM=xterm-256color`
- [ ] `oh-my-posh --version` funciona
- [ ] Línea `eval "$(oh-my-posh init bash ...)"` en `~/.bashrc`
- [ ] Terminal reiniciada o `source ~/.bashrc`

**Ruta B: Oh My Zsh + Powerlevel10k**

- [ ] `zsh --version` funciona y `echo $SHELL` muestra zsh
- [ ] Oh My Zsh instalado en `~/.oh-my-zsh`
- [ ] Powerlevel10k clonado en `custom/themes/powerlevel10k`
- [ ] `ZSH_THEME="powerlevel10k/powerlevel10k"` en `~/.zshrc`
- [ ] `p10k configure` ejecutado