# Uso de la etapa 1

Esta etapa copia el audio, crea el SRT y se pausa para que lo revises. Después de continuar, el recorte del audio corto sigue en [USAGE-stage-2.md](USAGE-stage-2.md). La copia de vuelta a Anki está en [USAGE-stage-3.md](USAGE-stage-3.md). El corte del audio largo está en [USAGE-stage-4.md](USAGE-stage-4.md).

Los pasos detallados de esta etapa están aquí. La guía general de la carpeta es `README.md`.

## Qué hace

1. Te pregunta si el audio viene de Anki o si ya está en `raw_data/`.
2. Si viene de Anki, te deja elegir el perfil y escribir el nombre del archivo.
3. Copia el MP3 a `raw_data/`.
4. Te pregunta si el audio es corto o largo.
5. Crea el SRT.
6. Se pausa para que revises el MP3 y el SRT.
7. Cuando continúas, si el audio es corto pasa al recorte de la etapa 2. Si es largo, pasa al corte por líneas de la etapa 4.

En la terminal verás un panel con el subtítulo `etapa 5`, menús en cian, un indicador mientras se genera el SRT y el SRT dentro de un recuadro.

## Qué tienes que tener listo

- El entorno de Python de esta carpeta.
- ffmpeg.
- Los paquetes de `requirements.txt`, incluidos `questionary`, `faster-whisper` y PyAV por debajo de la versión 19.

Si todavía no los instalaste:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Si `.venv` ya existe, basta con activarlo e instalar:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

`faster-whisper` 1.2.1 no puede abrir el audio con PyAV 19. Por eso `requirements.txt` pide `av<19`.

## Silencio y Whisper

En un audio corto eliges cómo crear el SRT. En un audio largo el SRT sale siempre de Whisper.

| Opción | Texto del SRT | Tiempos | Cuándo usarla |
| --- | --- | --- | --- |
| Silencio | El nombre del MP3, sin la extensión | ffmpeg marca dónde empieza y termina el habla | Si solo quieres ver los tiempos |
| Whisper | La transcripción del audio | ffmpeg marca el inicio y el final del habla | Si también quieres revisar el texto |

Whisper corre en tu máquina. El audio no se envía a un servicio de transcripción. El modelo es `small`, de `faster-whisper`. La primera vez se descarga y hace falta internet. Después queda en la caché de tu usuario y las siguientes ejecuciones lo reutilizan.

Si en esa primera descarga ves un aviso de Hugging Face sobre peticiones sin autenticar, es un aviso de límite de descarga. No pide una clave para transcribir. `HF_TOKEN` es opcional y solo sube ese límite.

En un audio corto, Whisper junta el texto en una sola línea. El inicio y el final de esa línea salen de la detección de silencio, igual que en el modo Silencio. En un audio largo, Whisper separa el texto por líneas: el inicio de la primera línea y el final de la última se alinean con el habla detectada, y los tiempos entre líneas siguen saliendo de Whisper.

Si Whisper no saca texto, el SRT usa el nombre del MP3 entre esos mismos tiempos de habla.

## Pasos

1. Abre una terminal.
2. Entra a la carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
```

3. Activa el entorno:

```bash
source .venv/bin/activate
```

4. Ejecuta:

```bash
python3 translate_audios.py
```

5. En cada menú, mueve las flechas y pulsa Enter.
6. Elige `Anki` o `Ya está en raw_data`.
7. Si viene de Anki, elige el perfil. Hoy en esta máquina aparece `Ghost`. El programa copia el MP3 a `raw_data/` y no borra el de Anki. Los archivos de Anki están en `/home/ghost/.local/share/Anki2/<perfil>/collection.media/`.
8. Si eliges `Ya está en raw_data`, el MP3 tiene que estar suelto en esa carpeta.
9. Escribe el nombre completo o solo una parte, por ejemplo `No Big Deal`. No hace falta copiar espacios raros ni el apóstrofo exacto. Si hay varias coincidencias, elige el archivo con las flechas. Si hay más de 30, escribe más letras.
10. Elige si el audio es corto o largo.
11. Si es corto, elige Silencio o Whisper, según la tabla de arriba.
12. Si es largo, espera a que Whisper genere el SRT.
13. Cuando veas la pausa, abre el MP3 y el SRT en `raw_data/`.
14. Si los tiempos o el texto no están bien, corrige el SRT y guárdalo.
15. Vuelve a la terminal y elige `Continuar`.

## Qué debes ver

En la terminal:

- El panel `traducir-audios` con el subtítulo `etapa 5`.
- Los menús con flechas.
- El indicador `Generando el SRT...`.
- El SRT generado, con la ruta relativa del archivo.
- El panel `Pausa para revisar`.
- Al continuar un audio corto: el recorte de la etapa 2.
- Al continuar un audio largo: el corte por líneas de la etapa 4.

En la carpeta `raw_data/`:

- El MP3.
- Un SRT con el mismo nombre, por ejemplo `episode.mp3` y `episode.srt`.

Ejemplo de un audio corto con Whisper, después de alinear los tiempos con el habla:

```text
1
00:00:00,630 --> 00:00:02,233
It's no big deal, no sweat.
```

Hasta la pausa, el programa deja `output_files/` como estaba. El recorte corto o el corte largo empiezan cuando eliges `Continuar`.

## Si algo sale mal

**El nombre no aparece.** Escribe otra parte del nombre. No hace falta el nombre completo. Si hay demasiadas coincidencias, escribe más letras.

**Quieres ver otra vez el SRT en la pausa.** Elige `Volver a mostrar el SRT`.

**El SRT no tiene los tiempos o el texto bien.** Corrígelo durante la pausa, antes de continuar.

**La primera ejecución de Whisper tarda.** Está descargando el modelo. Espera a que termine. Las siguientes veces usa la copia local.

**Falta questionary o faster-whisper.** Activa `.venv` y vuelve a instalar:

```bash
python3 -m pip install -r requirements.txt
```

**Sale `metadata_errors` al generar el SRT con Whisper.** PyAV 19 no sirve con `faster-whisper` 1.2.1. Activa `.venv` e instala una versión anterior:

```bash
python3 -m pip install "av<19"
```

**Quieres cortar como antes, con un MP3 y un SRT ya listos.** Esta etapa todavía conserva ese corte:

```bash
python3 translate_audios.py --cut
```

## Qué queda para después

- Recortar el audio corto: [USAGE-stage-2.md](USAGE-stage-2.md).
- Copiar el archivo de vuelta a `collection.media`: [USAGE-stage-3.md](USAGE-stage-3.md).
- Cortar el audio largo por líneas: [USAGE-stage-4.md](USAGE-stage-4.md).
- El flujo completo, en un solo comando: [USAGE-stage-5.md](USAGE-stage-5.md).
- Después de la pausa, el programa recuerda si el audio era corto o largo. Esa pregunta sale una sola vez, al inicio.
