# Etapa 5: unir el flujo

Esta etapa deja `python3 translate_audios.py` como el comando del flujo completo. Copia el audio si viene de Anki, crea el SRT, se pausa para revisar, recorta el corto o corta el largo, y cierra esa misma ejecución. Las etapas 1 a 4 ya hacen cada paso. Aquí se unen y se documentan juntos.

La pausa para revisar el MP3 y el SRT se mantiene.

La guía de uso, con los pasos uno por uno, está en [USAGE-stage-5.md](USAGE-stage-5.md).

## Qué puedes hacer

1. Ejecutar un solo comando: `python3 translate_audios.py`.
2. Elegir con las flechas el origen, el perfil si viene de Anki, el nombre, y si el audio es corto o largo.
3. Revisar el MP3 y el SRT en la pausa, y continuar en la misma terminal.
4. Si el audio es corto, recortarlo. Si vino de Anki y el corte quedó bien, elegir si lo devuelves.
5. Si el audio es largo, elegir traducción y ZIP, cortar por líneas y dejar el resultado en `data/output_files/`.
6. Si el corte no quedó bien, corregir el SRT y repetir solo el corte, sin ejecutar el comando otra vez.

## Qué no cambia

- El audio corto sigue dejando un MP3 con el nombre original.
- Si el corto vino de Anki, la vuelta a Anki sigue preguntándose con las flechas. El original queda como `nombre_old.mp3`.
- El audio largo sigue dejando `nombre_Line_0001.mp3`, el TSV y, si lo pediste, el ZIP. No vuelve a Anki.
- `--cut` se queda como está, con las preguntas escritas de traducción y ZIP.
- Los módulos siguen separados. `translate_audios.py` solo une los pasos.
- Esta etapa no pide paquetes nuevos.

## Qué sí cambia

- El panel de arranque muestra el subtítulo `etapa 5`.
- `README.md` describe el comando como el flujo completo, con enlace a [USAGE-stage-5.md](USAGE-stage-5.md).
- Queda `docs/USAGE-stage-5.md` con el recorrido de punta a punta, corto y largo.

## Archivos de código

| Archivo | Para qué |
| --- | --- |
| `translate_audios.py` | Encadenar copia, SRT, pausa, corte y cierre. En esta etapa no cambia |
| `terminal_ui.py` | El panel de arranque del flujo unido |
| `README.md` | Presentar el comando como el flujo completo |

Los demás módulos se quedan como están: `anki_media.py`, `make_srt.py`, `cut_audio.py`, `translate_text.py` y `anki_export.py`.

## Cómo queda el flujo

```mermaid
flowchart TD
    A[Ejecuto python3 translate_audios.py] --> B[Elijo origen, perfil y nombre]
    B --> C[Elijo corto o largo una sola vez]
    C --> D[Se crea el SRT]
    D --> E[Pausa: reviso MP3 y SRT]
    E --> F[Continuo en la misma terminal]
    F --> G{El programa recuerda corto o largo}
    G -->|Corto| H[Recorto y dejo el MP3 con el nombre original]
    G -->|Largo| I[Elijo traduccion y ZIP]
    I --> J[Corto un MP3 por linea y escribo el TSV]
    H --> K[Pregunta si el corte quedo bien]
    J --> K
    K -->|No| L[Corrijo el SRT y repito solo el corte]
    L --> G
    K -->|Si y corto de Anki| M[Pregunta si lo devuelvo a Anki]
    K -->|Si y largo| N[El resultado se queda en data/output_files]
    M --> O[Fin de esa ejecucion]
    N --> O
```

## Instalación

Esta etapa no pide paquetes nuevos. Usa el mismo `.venv` de las etapas anteriores.

```bash
cd /home/ghost/Documents/notes/anki/tools/edit-audio-anki
source .venv/bin/activate
```

## Cómo probarla

1. Activa el entorno.
2. Ejecuta `python3 translate_audios.py`.
3. Comprueba que el panel muestra el subtítulo `etapa 5`.
4. Haz un audio corto de Anki de punta a punta, incluida la pausa. Si quieres, devuélvelo. Cierra Anki antes de devolver el archivo.
5. Haz un audio marcado como largo de punta a punta. Comprueba que el resultado se queda en `data/output_files/` y que Anki no cambia.
6. En uno de los dos, si puedes, di que el corte no quedó bien, corrige el SRT y repite solo el corte.
7. Comprueba que no hace falta lanzar el comando otra vez para terminar esa ejecución.

En la prueba del 2026-12-20, el panel mostró el subtítulo `etapa 5`. `_hope_sen` copió `ES_EN1K_hope_sentence.mp3` desde Anki, se marcó como corto y Whisper escribió el SRT `00:00:00,364 --> 00:00:02,173`, con el texto `Oliver hopes to visit Britain one day.` Después de la pausa, el programa recortó el audio, preguntó si lo devolvía y lo copió a Anki en esa misma ejecución. El original de 2,87 s quedó como `ES_EN1K_hope_sentence_old.mp3`. El recorte de 2,04 s quedó en `data/output_files/` y en `collection.media` con el nombre original. Esa prueba no recorrió el audio largo ni repitió el corte. El audio largo ya se había probado en la etapa 4.

## Criterio para darla por buena

- Un solo comando recorre copia, SRT, pausa, corte y el cierre de esa ejecución.
- La pausa para revisar el MP3 y el SRT sigue ahí.
- Corto o largo se elige una sola vez.
- Si el corte no queda bien, el programa sigue abierto y repite solo el corte.
- El audio corto de Anki puede volver en esa misma ejecución.
- El audio largo se queda en `data/output_files/`.
- Las elecciones siguen con flechas y Enter.
- El código sigue en varios archivos.
- Queda `docs/USAGE-stage-5.md` con los pasos uno por uno.
