# Uso de la etapa 2

Esta etapa recorta el audio corto después de la pausa. Deja un MP3 con el nombre original en `output_files/`. La vuelta a Anki sigue en [USAGE-stage-3.md](USAGE-stage-3.md).

Los pasos de copiar el audio y crear el SRT siguen en [USAGE-stage-1.md](USAGE-stage-1.md). La guía general de la carpeta es `README.md`.

## Qué hace

1. Parte del mismo comando de la etapa 1.
2. Después de que revisas el SRT y eliges `Continuar`, recuerda si el audio era corto o largo.
3. Si es corto, recorta el MP3 con los tiempos del SRT.
4. Deja el recorte en `output_files/<nombre>/`, con el nombre original.
5. Te pide que escuches el resultado.
6. Si no quedó bien, te deja corregir el SRT y repetir solo el corte, sin ejecutar el comando otra vez.
7. Si es largo, el corte por líneas está en [USAGE-stage-4.md](USAGE-stage-4.md).

En audio corto no pregunta traducción ni ZIP.

## Qué tienes que tener listo

- El entorno de Python de esta carpeta.
- ffmpeg.
- Los paquetes de `requirements.txt`. Esta etapa no pide paquetes nuevos.

Si todavía no los instalaste:

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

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

5. Completa los pasos de la etapa 1 hasta la pausa: origen, nombre, corto o largo, y SRT.
6. Revisa el MP3 y el SRT en `raw_data/`. Si hace falta, corrige el SRT y guárdalo.
7. Vuelve a la terminal y elige `Continuar`.
8. Si el audio es corto, espera el recorte y abre el MP3 de `output_files/`.
9. Si el habla empieza enseguida, elige `Sí, el corte quedó bien`.
10. Si no quedó bien, elige `No, corregir el SRT y repetir el corte`, corrige el SRT, guárdalo y elige `Repetir solo el corte`.

## Qué debes ver

En la terminal:

- El panel `traducir-audios` con el subtítulo `etapa 4`.
- Después de continuar, el indicador `Recortando el audio...`.
- El panel `Audio recortado`, con la ruta del MP3 nuevo.
- La pregunta `¿El corte quedó bien?`.
- Al aceptar: si el audio vino de Anki, la pregunta para devolverlo. Esa parte está en [USAGE-stage-3.md](USAGE-stage-3.md).

En las carpetas, para un audio corto llamado `episode.mp3`:

```text
raw_data/
└── episode.mp3

output_files/
└── episode/
    └── episode.mp3
```

El original de `raw_data/` se queda. El recorte usa 0,10 s de margen antes y 0,10 s después de los tiempos del SRT. Si después aceptas devolverlo a Anki, esa copia está en [USAGE-stage-3.md](USAGE-stage-3.md).

Ejemplo de la prueba con `No Big Deal`:

```text
raw_data/5 - It’s No Big Deal. No Sweat.mp3
output_files/5 - It’s No Big Deal. No Sweat/5 - It’s No Big Deal. No Sweat.mp3
```

El SRT de esa prueba iba de `00:00:00,630` a `00:00:02,233`. El original dura unos 2,72 s y el recorte unos 1,85 s.

Si el audio es largo, después de continuar el programa pregunta la traducción y el ZIP, y corta por líneas. Esa parte está en [USAGE-stage-4.md](USAGE-stage-4.md).

## Si algo sale mal

**El corte deja silencio al inicio o corta el habla.** Elige que no quedó bien, corrige los tiempos del SRT y repite solo el corte.

**El SRT no se lee.** Guárdalo como UTF-8, con tiempos válidos, y vuelve a elegir repetir el corte.

**Quieres ver otra vez el SRT.** En la pausa de corrección, elige `Volver a mostrar el SRT`.

**Elegiste audio largo.** El corte por líneas está en [USAGE-stage-4.md](USAGE-stage-4.md).

**Quieres cortar como antes, con un MP3 y un SRT ya listos.** Ese corte por líneas se conserva:

```bash
python3 translate_audios.py --cut
```

## Qué queda para después

- Copiar el recorte de vuelta a `collection.media`: [USAGE-stage-3.md](USAGE-stage-3.md).
- Cortar el audio largo por líneas: [USAGE-stage-4.md](USAGE-stage-4.md).
