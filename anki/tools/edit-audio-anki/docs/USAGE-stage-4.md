# Uso de la etapa 4

Esta etapa corta un audio largo por líneas. Deja un MP3 por cada subtítulo, el TSV y, si lo pides, el ZIP. Esos archivos se quedan en `data/output_files/`.

Si al inicio eliges `Corto: limpiar el inicio`, el programa no entra en esta etapa: deja un solo MP3 con el nombre original. Para el corte por líneas tienes que elegir `Largo: cortar por líneas`. Un clip de una frase también puede usarse así. En ese caso suele salir una sola línea, pero el archivo se llama `nombre_Line_0001.mp3` y aparece el TSV.

Los pasos de copiar el audio y crear el SRT siguen en [USAGE-stage-1.md](USAGE-stage-1.md). La guía general de la carpeta es `README.md`.

## Qué hace

1. Parte del mismo comando de las etapas anteriores.
2. Al inicio eliges `Largo: cortar por líneas`.
3. El SRT sale de Whisper, por líneas.
4. Después de que revisas el SRT y eliges `Continuar`, recuerda que el audio es largo.
5. Pregunta la traducción y el ZIP con las flechas y Enter.
6. Corta un MP3 por cada línea y escribe el TSV.
7. Si no quedó bien, te deja corregir el SRT y repetir solo el corte. No vuelve a preguntar traducción ni ZIP.
8. Si quedó bien, los archivos se quedan en `data/output_files/`. Anki no cambia.

## Qué tienes que tener listo

- El entorno de Python de esta carpeta.
- ffmpeg.
- Los paquetes de `requirements.txt`. Esta etapa no pide paquetes nuevos.
- Un audio cualquiera. Si tiene varias frases, el SRT debería salir por líneas. Si tiene una sola frase, suele salir una sola línea.

Si todavía no los instalaste:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Google y DeepL usan internet. DeepL pide la clave y no la muestra mientras la escribes. La primera vez la guarda en `.deepl_key`, fuera de Git, y las siguientes traducciones la reutilizan.

## Pasos

1. Abre una terminal.
2. Entra a la carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
```

3. Activa el entorno:

```bash
source .venv/bin/activate
```

4. Ejecuta:

```bash
python3 edit_audio_anki.py
```

5. Elige el origen, el perfil si viene de Anki, y el nombre del MP3.
6. Elige `Largo: cortar por líneas`.
7. Revisa el MP3 y el SRT en `data/`. Si hace falta, corrige el texto o los tiempos y guarda el SRT.
8. Vuelve a la terminal y elige `Continuar`.
9. Elige la traducción: `Ninguna`, `Google: sin clave` o `DeepL: con clave`.
10. Elige si crea el ZIP.
11. Espera el corte y abre los MP3 de `data/output_files/`.
12. Si cada línea quedó bien, elige `Sí, el corte quedó bien`.
13. Si no quedó bien, elige `No, corregir el SRT y repetir el corte`, corrige el SRT, guárdalo y elige `Repetir solo el corte`.

## Qué debes ver

En la terminal:

- El panel `edit-audio-anki` con el subtítulo `etapa 5`.
- Después de continuar, `¿Qué traducción quieres?` y `¿Crear el ZIP?`, con flechas.
- El indicador `Recortando el audio...`.
- El panel `Audio largo cortado`, con la carpeta, el número de MP3, el TSV y el ZIP.
- La pregunta `¿El corte quedó bien?`.
- Al aceptar: el panel verde `Listo`.

En las carpetas, para un audio largo llamado `episode.mp3`:

```text
data/
├── episode.mp3
└── output_files/
    └── episode/
        ├── episode_Line_0001.mp3
        ├── episode_Line_0002.mp3
        ├── episode_anki.tsv
        └── episode_package.zip
```

`episode_package.zip` solo aparece si elegiste crearlo. El original de `data/` se queda. Cada corte usa 0,10 s de margen antes y 0,10 s después de los tiempos del SRT.

Si el SRT tiene una sola línea, la carpeta queda así:

```text
data/
└── output_files/
    └── episode/
        ├── episode_Line_0001.mp3
        └── episode_anki.tsv
```

Si ves `episode.mp3` con el nombre original, esa ejecución fue el audio corto, no esta etapa.

Ejemplo de la prueba con `so excited`:

```text
data/6 - I’m so excited that it’s hard to calm down and go to sleep.mp3
data/output_files/6 - I’m so excited that it’s hard to calm down and go to sleep/6 - I’m so excited that it’s hard to calm down and go to sleep_Line_0001.mp3
data/output_files/6 - I’m so excited that it’s hard to calm down and go to sleep/6 - I’m so excited that it’s hard to calm down and go to sleep_anki.tsv
```

El SRT de esa prueba iba de `00:00:01,009` a `00:00:04,119`. El original dura unos 4,96 s y el corte unos 3,34 s. El TSV apunta a `..._Line_0001.mp3`. Esta etapa no copia ese corte de vuelta a Anki.

El TSV no lleva cabecera. Las columnas son:

1. Texto del subtítulo
2. Traducción
3. Audio para Anki, con la forma `[sound:episode_Line_0001.mp3]`

## Si algo sale mal

**El SRT salió en una sola línea.** Whisper a veces junta un clip de una frase. El corte igual deja `nombre_Line_0001.mp3` y el TSV. Si el audio tenía varias frases, corrige el SRT, sepáralas y repite solo el corte.

**Salió un MP3 con el nombre original y el programa preguntó si lo devolvías a Anki.** Esa ejecución fue audio corto. Vuelve a ejecutar y elige `Largo: cortar por líneas`.

**El corte deja silencio o parte una frase.** Elige que no quedó bien, corrige los tiempos del SRT y repite solo el corte.

**El SRT no se lee.** Guárdalo como UTF-8, con tiempos válidos, y vuelve a elegir repetir el corte.

**Una línea quedó sin traducción.** El MP3 se corta igual y la celda en español queda vacía. Con Google, el servicio a veces rechaza la petición. Con DeepL, revisa la clave y la conexión.

**Quieres cortar como antes, con un MP3 y un SRT ya listos.** Ese corte por líneas se conserva:

```bash
python3 edit_audio_anki.py --cut
```

## Qué queda para después

- El flujo completo, en un solo comando: [USAGE-stage-5.md](USAGE-stage-5.md).
