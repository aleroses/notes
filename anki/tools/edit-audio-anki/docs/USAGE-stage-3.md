# Uso de la etapa 3

Esta etapa devuelve a Anki el recorte corto, cuando el corte ya quedó bien. El archivo anterior se guarda con el sufijo `_old`.

Los pasos del recorte siguen en [USAGE-stage-2.md](USAGE-stage-2.md). La guía general de la carpeta es `README.md`.

## Qué hace

1. Parte del mismo comando de las etapas anteriores.
2. Cuando aceptas que el corte quedó bien, el programa sigue abierto.
3. Si el audio vino de Anki, pregunta si lo devuelves.
4. Si aceptas, renombra el original de Anki a `nombre_old.mp3` y copia el recorte con el nombre original.
5. Si no aceptas, o si el audio no vino de Anki, el recorte se queda en `data/output_files/`.

## Qué tienes que tener listo

- El entorno de Python de esta carpeta.
- Anki cerrado, si vas a devolver el archivo.
- Los paquetes de `requirements.txt`. Esta etapa no pide paquetes nuevos.

Si todavía no los instalaste:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Pasos

1. Cierra Anki.
2. Abre una terminal.
3. Entra a la carpeta:

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
```

4. Activa el entorno:

```bash
source .venv/bin/activate
```

5. Ejecuta:

```bash
python3 translate_audios.py
```

6. Completa el recorte corto y, cuando el corte quede bien, elige `Sí, el corte quedó bien`.
7. Si el audio vino de Anki, elige `Sí, devolver el audio a Anki` o `No, dejarlo en data/output_files`.
8. Si lo devolviste, abre Anki y reproduce la misma tarjeta.

## Qué debes ver

En la terminal:

- El panel `edit-audio-anki` con el subtítulo `etapa 5`.
- Después de aceptar el corte, la pregunta `¿Devuelvo el audio a Anki?`.
- Si lo devuelves: el panel verde `Audio devuelto a Anki`.
- Si no lo devuelves: el panel verde `Listo`, con la ruta de `data/output_files/`.

En Anki, para un audio llamado `episode.mp3`:

```text
collection.media/
├── episode.mp3
└── episode_old.mp3
```

`episode.mp3` es el recorte. `episode_old.mp3` es el archivo anterior. Esa carpeta está en `/home/ghost/.local/share/Anki2/<perfil>/collection.media/`.

El recorte también se queda en `data/output_files/episode/episode.mp3`. El original de `data/` no se borra.

Ejemplo de la prueba con `No Big Deal`:

```text
data/5 - It’s No Big Deal. No Sweat.mp3
data/output_files/5 - It’s No Big Deal. No Sweat/5 - It’s No Big Deal. No Sweat.mp3

collection.media/
├── 5 - It’s No Big Deal. No Sweat.mp3
└── 5 - It’s No Big Deal. No Sweat_old.mp3
```

El SRT de esa prueba iba de `00:00:00,630` a `00:00:02,233`. El original dura unos 2,72 s y el recorte unos 1,85 s. El MP3 de Anki con el nombre original es el mismo recorte de `data/output_files/`.

## Si algo sale mal

**Ya existe `nombre_old.mp3`.** El programa no lo pisa. El recorte se queda en `data/output_files/`. Si quieres devolverlo, mueve o renombra ese `_old` y vuelve a ejecutar.

**No encuentra el original en Anki.** El recorte se queda en `data/output_files/`. Comprueba el perfil y el nombre del archivo.

**Anki sigue reproduciendo el audio viejo.** Cierra Anki del todo, vuelve a abrirlo y reproduce otra vez.

**Elegiste no devolver el audio.** Anki no cambia. El recorte está en `data/output_files/`.

**El audio no vino de Anki.** El programa no pregunta por la devolución. El recorte se queda en `data/output_files/`.

## Qué queda para después

- Cortar el audio largo por líneas: [USAGE-stage-4.md](USAGE-stage-4.md).
