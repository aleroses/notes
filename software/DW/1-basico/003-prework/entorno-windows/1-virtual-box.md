# VirtualBox

## Instalación

- [Página oficial de VirtualBox](https://www.virtualbox.org/)
- [Descargas](https://www.virtualbox.org/wiki/Downloads)
- [Manual oficial](https://www.virtualbox.org/manual/)

Pasos:

1. Entrar a **Downloads** y descargar la **última versión estable 7.2.x**
2. Elegir **Windows hosts**
3. (Opcional) Descargar también el **Extension Pack** de la misma versión
4. Doble clic sobre el ejecutable
5. Next x2
6. Yes x2 (aviso de interfaces de red)
7. Install
8. Finish

> Nota: si usas Hyper-V, WSL2 o Memory Integrity en Windows, VirtualBox puede funcionar más lento. Es normal.

---

## Instalar Windows 11 en VirtualBox

### Requisitos previos

- Tener activada la **virtualización** en la BIOS/UEFI (Intel VT-x / AMD-V)
- Mínimo recomendado para la VM: 4 GB de RAM, 2 CPU, 64 GB de disco
- Windows 10 terminó su soporte el 14 de octubre de 2025, por eso se usa Windows 11

### Descargar imagen ISO

[Windows 11](https://www.microsoft.com/es-es/software-download/windows11)

1. Ir a la sección **Descargar imagen de disco de Windows 11 (ISO) para dispositivos x64**
2. Seleccionar **Windows 11 (multi-edition ISO for x64 devices)**
3. Clic en **Descargar ahora**
4. Seleccionar idioma del producto
    - Elegir uno
    - Confirmar
5. Clic en **Descarga de 64 bits**

> Ya no hace falta usar `Control + Shift + I` ni recargar la página. Eso era un truco de la página de Windows 10.

---

### Crear máquina virtual

Clic en **Nueva**

**Virtual machine Name and Operating System**

- Nombre: `Windows-11`
- ISO Image: buscar la ISO descargada
- Edition: **Windows 11 Pro**
- Marcar **Proceed with Unattended Guest OS Installation** (instalación desatendida)
- Next

**Unattended Guest OS Install Setup**

- Username: `tu-usuario`
- Password: `tu-contraseña-segura` _(no guardes la contraseña real en los apuntes)_
- Marcar **Install Guest Additions** (así queda la pantalla completa lista desde el inicio)
- Next

**Hardware**

- Memoria base: `4096 MB` (mínimo) u `8192 MB` si tu PC lo permite
- Processors: `2` o `4`
- Marcar **Enable EFI (special OSes only)** (recomendado para Windows 11)
- Next

**Virtual Hard disk**

- Create a Virtual Hard Disk Now: `80 GB` (mínimo oficial: 64 GB)
- Finish

Empieza a instalar Windows... (VirtualBox 7.x omite automáticamente la validación de TPM, Secure Boot y requisitos mínimos de Windows 11 en la instalación desatendida)

---

### Eliminar ISO (si no se expulsó sola)

1. Apagar la máquina virtual
2. Clic derecho sobre la máquina creada
3. Configuración
4. Almacenamiento
    - Controlador: SATA
5. Clic derecho sobre la ISO: **Quitar disco de la unidad virtual**

---

### Pantalla completa (Guest Additions)

**Si marcaste "Install Guest Additions" al crear la máquina:** ya está instalado. Solo ajusta lo siguiente.

1. Con la VM apagada: Configuración > Pantalla
    - Controlador gráfico: **VBoxSVGA**
    - Memoria de vídeo: **128 MB**
2. Iniciar la máquina virtual
3. Menú **Ver**
    - **Ajustar tamaño de pantalla automáticamente** (Auto-resize Guest Display)
    - **Modo pantalla completa** → atajo: `Ctrl derecho + F`

**Si NO se instalaron automáticamente:**

1. Iniciar máquina virtual
2. Menú **Dispositivos**
    - **Insertar imagen de CD de las "Guest Additions"**
3. Abrir el **Explorador de archivos**
    - Este equipo
    - Unidad de CD (D:) VirtualBox Guest Additions
4. Doble clic: `VBoxWindowsAdditions.exe`
5. Next y Install
6. Reiniciar

---

### Referencias

- [Manual oficial: Guest Additions](https://www.virtualbox.org/manual/ch04.html)
- [Manual oficial: instalación desatendida](https://www.virtualbox.org/manual/ch01.html)