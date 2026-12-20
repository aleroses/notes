# Etapa 3: devolver el audio a Anki

Esta etapa sigue cuando el recorte corto ya quedó bien. Si el audio vino de Anki, pregunta si lo devuelves. El corte del audio largo está en [STAGE-4.md](STAGE-4.md).

La guía de uso, con los pasos uno por uno, está en [USAGE-stage-3.md](USAGE-stage-3.md).

## Qué puedes hacer

1. Completar el recorte corto de la etapa 2 y aceptar que quedó bien.
2. Si el audio vino de Anki, elegir con las flechas si lo devuelves.
3. Si aceptas, el programa usa el mismo perfil que elegiste al copiar.
4. Renombra el original de `collection.media` a `nombre_old.mp3`.
5. Copia el recorte con el nombre original, para que Anki siga encontrando el mismo archivo.
6. Si eliges no devolverlo, o si el audio no vino de Anki, el recorte se queda en `output_files/`.

## Qué queda para las etapas siguientes

- Cortar el audio largo por líneas: [STAGE-4.md](STAGE-4.md).
- El flujo completo, en un solo comando: [STAGE-5.md](STAGE-5.md).

## Archivos de código

| Archivo | Para qué |
| --- | --- |
| `anki_media.py` | Renombrar el original a `_old` y copiar el MP3 nuevo |
| `terminal_ui.py` | Preguntar con flechas si se devuelve el audio a Anki |
| `translate_audios.py` | Después de aceptar el corte, preguntar y devolver el archivo |

## Reglas

- Si ya existe `nombre_old.mp3`, no se pisa: se avisa y el recorte se queda en `output_files/`.
- El archivo `_old` se queda por si hay que volver atrás.
- El recorte de `output_files/` también se queda.
- Esta etapa escribe fuera del repositorio, en el `collection.media` del perfil elegido.
- Conviene cerrar Anki antes de devolver el archivo.

## Instalación

Esta etapa no pide paquetes nuevos. Usa el mismo `.venv` de las etapas anteriores.

```bash
cd /home/ghost/Documents/notes/anki/tools/cortar-video-audio/traducir-audios
source .venv/bin/activate
```

## Cómo probarla

1. Cierra Anki.
2. Activa el entorno.
3. Ejecuta `python3 translate_audios.py`.
4. Elige un audio corto de Anki, recórtalo y acepta que el corte quedó bien.
5. Elige devolver el audio a Anki.
6. Comprueba que en `collection.media` está el recorte con el nombre original.
7. Comprueba que el archivo anterior quedó como `nombre_old.mp3`.
8. Abre Anki y reproduce la misma tarjeta: el habla tiene que empezar enseguida.
9. Repite y elige no devolver el audio. Anki no tiene que cambiar.

En la prueba del 2026-12-20, `No Big Deal` se recortó y se devolvió a Anki. El SRT iba de `00:00:00,630` a `00:00:02,233`. En `collection.media` quedó `5 - It’s No Big Deal. No Sweat.mp3` con el recorte de 1,85 s, igual al de `output_files/`, y el original de 2,72 s quedó como `5 - It’s No Big Deal. No Sweat_old.mp3`. El original de `raw_data/` no se borró.

## Criterio para darla por buena

- Puedo elegir con las flechas y Enter si devuelvo el audio a Anki.
- Esa copia ocurre en la misma ejecución, después de aceptar que el corte quedó bien.
- En Anki, la misma tarjeta reproduce el audio sin el silencio largo.
- El original sigue disponible como `_old`.
- La copia de vuelta queda en `anki_media.py`.
- Queda `docs/USAGE-stage-3.md` con los pasos uno por uno.
