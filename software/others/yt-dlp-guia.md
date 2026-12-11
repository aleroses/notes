# Guía yt-dlp: video, audio y subtítulos

Video de ejemplo: `https://www.youtube.com/watch?v=P6ifE-BjeHY`

---

## Resumen de lo que pasó

| Intento | Qué pasó | Causa |
|---|---|---|
| 1 | Bajó el video, **sin** subtítulos | `--write-subs` solo baja subtítulos **manuales** (subidos por el autor). Este video no tiene. |
| 2 y 3 | Error `429 Too Many Requests` | Se añadió `--write-auto-subs` (correcto), pero YouTube bloqueó temporalmente tu IP por pedir subtítulos muchas veces seguidas. |

**Conclusión:** el comando original estaba bien para el video, pero le faltaba `--write-auto-subs`. El 429 es un límite temporal de YouTube, no un error de sintaxis.

---

## Qué hace cada opción

| Opción | Para qué sirve |
|---|---|
| `--format "bv*+ba/b"` | Mejor video + mejor audio, y los une. Si no se puede, usa el mejor archivo único. |
| `--merge-output-format mkv` | Une video y audio en un `.mkv`. Es el contenedor más compatible con cualquier códec. |
| `--merge-output-format webm` / `mp4` | Cambia el contenedor final. Con `mp4` hay que ajustar también `--format` (ver sección 7). |
| `-S "ext:mp4:m4a"` | Ordena los formatos por preferencia (prefiere mp4/m4a) sin filtrar de forma estricta. |
| `--write-subs` | Descarga subtítulos **manuales** (hechos por el autor). |
| `--write-auto-subs` | Descarga subtítulos **autogenerados** de YouTube. Es la clave en este video. |
| `--sub-langs "en"` | Idioma de los subtítulos. Los autogenerados a veces aparecen como `en-orig`. |
| `--convert-subs srt` | Convierte los subtítulos de `.vtt` a `.srt`. |
| `--sleep-subtitles 5` | Espera 5 segundos antes de cada descarga de subtítulos. Ayuda contra el 429. |
| `--cookies-from-browser firefox` | Usa las cookies de tu navegador. YouTube te trata como usuario normal y limita menos. Cambia `firefox` por `chrome`, `brave`, etc. |
| `--js-runtimes node` | Usa Node.js para resolver los desafíos de YouTube. Requiere `sudo apt install nodejs`. |
| `--skip-download` | No descarga el video, solo lo demás (por ejemplo, subtítulos). |
| `--ignore-no-formats-error` | No se detiene si no hay formatos de video disponibles. Imprescindible al bajar solo subtítulos cuando falla el desafío de JavaScript. |
| `-x --audio-format mp3` | Extrae solo el audio y lo convierte a mp3. |
| `-o "%(title)s.%(ext)s"` | Define el nombre del archivo de salida. |
| `--list-subs` | Lista los subtítulos disponibles sin descargar nada. |

---

## Antes de empezar (una sola vez)

```bash
# Runtime de JavaScript (quita la advertencia y mejora la compatibilidad)
sudo apt install nodejs

# Actualiza yt-dlp (YouTube cambia seguido y las versiones viejas fallan)
yt-dlp -U
```

---

## 1. Ver qué subtítulos existen

Hazlo primero. No descarga nada y confirma el código exacto del idioma.

```bash
yt-dlp --list-subs "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

Verás dos secciones: *Available automatic captions* (autogenerados) y *Available subtitles* (manuales). Si el inglés autogenerado aparece como `en-orig`, usa `--sub-langs "en-orig"` en los comandos de abajo.

---

## 2. Todo en uno: video + audio + subtítulos SRT

Este es el comando principal, con todas las mejoras.

```bash
yt-dlp \
  --format "bv*+ba/b" \
  --merge-output-format mkv \
  --write-subs \
  --write-auto-subs \
  --sub-langs "en" \
  --convert-subs srt \
  --sleep-subtitles 5 \
  --cookies-from-browser firefox \
  --js-runtimes node \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

Resultado: un `.mkv` y un `.en.srt` en la carpeta actual.

> **¿Prefieres WebM o MP4?** Solo cambia el formato de salida. Mira la sección 7.

> **Aviso:** si el 429 vuelve a aparecer en este comando, yt-dlp aborta y no termina de bajar nada. Por eso conviene usar los comandos separados de abajo.

---

## 3. Solo subtítulos (el que necesitas ahora)

Como el video ya lo tienes, baja **solo** el `.srt`. Es el comando más seguro contra el 429.

```bash
yt-dlp \
  --skip-download \
  --ignore-no-formats-error \
  --write-subs \
  --write-auto-subs \
  --sub-langs "en" \
  --convert-subs srt \
  --sleep-subtitles 5 \
  --cookies-from-browser firefox \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

Resultado: `How to build stacked PRs with the gh-stack skill [P6ifE-BjeHY].en.srt`

> **Probado y funcionando.** `--ignore-no-formats-error` es la clave: aunque uses `--skip-download`, yt-dlp intenta elegir un formato de video. Si el desafío de JavaScript de YouTube falla, no encuentra formatos y se detiene con error **antes** de escribir el `.srt`. Esta opción le dice que continúe, ya que solo quieres los subtítulos. Se quitó `--js-runtimes node` porque un Node viejo puede causar justamente ese fallo (ver sección 8).

Si sigue dando 429 después de esperar 15-60 minutos:

- Cambia de red (hotspot del celular) o usa una VPN.
- Verifica que estás logueado en YouTube en ese navegador.

---

## 4. Solo video (sin audio ni subtítulos)

```bash
yt-dlp \
  --format "bv*" \
  --js-runtimes node \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

Para video con audio, pero sin subtítulos:

```bash
yt-dlp \
  --format "bv*+ba/b" \
  --merge-output-format mkv \
  --js-runtimes node \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

---

## 5. Solo audio (mp3)

Requiere `ffmpeg` (`sudo apt install ffmpeg`).

```bash
yt-dlp \
  -x \
  --audio-format mp3 \
  --audio-quality 0 \
  --js-runtimes node \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

`--audio-quality 0` es la mejor calidad. Si prefieres conservar el audio original sin recodificar, usa `-x --audio-format best`.

---

## 6. Unir el `.srt` con el video que ya tienes

Cuando tengas el `.srt`, puedes meterlo dentro del video sin volver a descargar nada. Con `ffmpeg`:

```bash
ffmpeg \
  -i "How to build stacked PRs with the gh-stack skill [P6ifE-BjeHY].webm" \
  -i "How to build stacked PRs with the gh-stack skill [P6ifE-BjeHY].en.srt" \
  -c copy -c:s srt \
  "video_con_subs.mkv"
```

Esto crea un `.mkv` con los subtítulos incrustados como pista seleccionable. Si prefieres dejarlos como archivo aparte, no hace falta hacer nada: los reproductores como VLC o mpv cargan el `.srt` automáticamente si tiene el mismo nombre que el video.

---

## 7. Cambiar el formato de salida (WebM, MP4, MKV)

Los subtítulos `.srt` son un archivo aparte, así que **no cambian** según el formato. Solo cambian `--format` y/o `--merge-output-format`.

### WebM

Es el formato por defecto cuando YouTube ofrece video VP9/AV1 con audio Opus (lo que bajó tu primer intento). Solo cambia `mkv` por `webm`:

```bash
yt-dlp \
  --format "bv*+ba/b" \
  --merge-output-format webm \
  --write-subs --write-auto-subs \
  --sub-langs "en" --convert-subs srt \
  --sleep-subtitles 5 \
  --cookies-from-browser firefox \
  --js-runtimes node \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

### MP4

Aquí hay que cambiar también el filtro de formato, porque el audio Opus y el video VP9 no entran bien en MP4. Se piden códecs compatibles (H.264 o AV1 con audio AAC/m4a):

```bash
yt-dlp \
  --format "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" \
  --merge-output-format mp4 \
  --write-subs --write-auto-subs \
  --sub-langs "en" --convert-subs srt \
  --sleep-subtitles 5 \
  --cookies-from-browser firefox \
  --js-runtimes node \
  "https://www.youtube.com/watch?v=P6ifE-BjeHY"
```

Alternativa más corta, ordenando por preferencia en lugar de filtrar:

```bash
-S "ext:mp4:m4a" --merge-output-format mp4
```

### Comparación

| | WebM | MP4 | MKV |
|---|---|---|---|
| Compatibilidad | Navegadores, VLC, mpv | La más amplia (móvil, TV, editores) | Reproductores y editores buenos |
| Calidad máxima | La mejor (VP9/AV1, hasta 4K y más) | Puede ser menor: H.264 en YouTube suele llegar a 1080p | La mejor |
| Subtítulos incrustados | Solo WebVTT, no SRT | SRT como `mov_text` | SRT sin problema |

### Notas

- **MP4 puede darte menor resolución** que WebM, porque YouTube ofrece las resoluciones más altas solo en VP9/AV1. Si quieres máxima calidad, descarga en WebM o MKV y convierte después.
- **Convertir después** (lento, recodifica y requiere `ffmpeg`):
  ```bash
  ffmpeg -i video.webm -c:v libx264 -c:a aac salida.mp4
  ```
  O directamente desde yt-dlp: `--recode-video mp4`.
- **Incrustar el `.srt` en un MP4:** usa el comando de la sección 6 cambiando `-c:s srt` por `-c:s mov_text`.
- Si ya tienes el `.webm` descargado, **no lo bajes de nuevo**: baja solo los subtítulos (sección 3) y conviértelo con `ffmpeg` si lo necesitas.

---

## 8. Solución de problemas: `n challenge solving failed`

Si ves esto al descargar:

```
WARNING: n challenge solving failed: Some formats may be missing...
WARNING: Only images are available for download.
ERROR: Requested format is not available.
```

**Causa:** YouTube protege los formatos con un desafío en JavaScript. yt-dlp necesita un runtime compatible (Node 20 o superior, o deno) y los scripts del solucionador. Con `sudo apt install nodejs` suele instalarse un Node demasiado viejo.

**Para subtítulos:** usa el comando de la sección 3 (con `--ignore-no-formats-error`). No necesitas arreglar nada más.

**Para descargar video:** arregla el entorno.

```bash
# 1. Revisa versiones (Node debe ser v20 o superior)
node --version
yt-dlp --version

# 2. Instala deno, el runtime que yt-dlp usa por defecto
curl -fsSL https://deno.land/install.sh | sh
source ~/.bashrc

# 3. Actualiza yt-dlp con sus dependencias
pipx install "yt-dlp[default]"      # o: yt-dlp -U si lo instalaste manualmente
```

Luego **quita** `--js-runtimes node` de tus comandos y, si sigue fallando, agrega:

```bash
--remote-components ejs:github
```

Con eso, los comandos de las secciones 2, 4 y 7 deberían descargar el video completo sin la advertencia.

---

## Plan recomendado

1. `yt-dlp -U` y `sudo apt install nodejs`.
2. Espera 15-60 minutos sin reintentar.
3. Ejecuta el comando **3 (solo subtítulos)**.
4. Si falla, agrega cookies o cambia de red.
5. Opcional: ejecuta el comando **6** para unir todo en un solo archivo.

---

## Consejos para evitar el 429 en el futuro

- No reintentes el mismo comando muchas veces seguidas.
- Baja subtítulos y video por separado.
- Usa siempre `--cookies-from-browser`.
- Mantén yt-dlp actualizado.
- Si descargas varios videos, agrega `--sleep-interval 5 --max-sleep-interval 15` para espaciar las peticiones.
