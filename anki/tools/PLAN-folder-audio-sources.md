# Plan: MP3 de input en scan-deck-silence

Este documento evalúa cómo `scan-deck-silence` puede revisar MP3 que no vienen de Anki. El código no cambia en esta etapa. El plan se revisa aquí antes de implementar nada.

Rama de trabajo: `notes/folder-audio-sources-review`.

## Decisiones ya tomadas

| Tema | Decisión |
| --- | --- |
| Alcance | Por ahora solo `scan-deck-silence`. |
| `edit-audio-anki` | No se modifica. Ya trabaja con archivos en su propia `data/`. |
| Entrada | `scan-deck-silence/input/`. Ahí se colocan los MP3 a revisar. |
| Nivel de `input/` | Todos los MP3 van sueltos en `input/`. No hay subcarpetas como `input/lesson-a/`. |
| Salida | `scan-deck-silence/data/output-files/input/`. El primer nivel es `output-files`, no un perfil como `Ghost`. El segundo nivel hace falta para que `--from-scan` liste la carpeta sin cambiar `edit-audio-anki`. |
| Contenido de la salida | Los MP3 marcados, los JSON y el Markdown del informe, para revisar el resultado y poder seguir después con `edit-audio-anki`. |
| Flujo de Anki | Se queda igual. Un deck sigue escribiendo en `data/<perfil>/<deck>/`. |

## Respuesta corta

`scan-deck-silence` hoy no detecta archivos que no vienen de Anki. Aunque copies MP3 a `data/`, el programa no los mira. Siempre pide un perfil y un deck, lee `collection.anki2` y mide los archivos de `collection.media`.

La idea nueva es esta:

1. Copias los MP3 a `scan-deck-silence/input/`, todos al mismo nivel.
2. El programa mide esos archivos.
3. Deja en `data/output-files/input/` el informe y los MP3 que cumplen el criterio.
4. Más adelante, `edit-audio-anki` usa esa carpeta de resultado.

`edit-audio-anki` no se cambia en esta etapa.

## Estado actual

### scan-deck-silence

El programa está atado a Anki de punta a punta.

1. Lista perfiles en `~/.local/share/Anki2/`.
2. Pide cerrar Anki.
3. Abre `collection.anki2` en solo lectura.
4. Pide un deck y busca en las notas las marcas `[sound:archivo.mp3]`.
5. Mide esos MP3 dentro de `collection.media`.
6. Escribe informes y, si lo pides, copia los marcados a `data/<perfil>/<deck>/`.

Hoy copia solo los MP3 marcados, no todos los revisados. Un archivo marcado es el que tiene silencio al inicio o al final igual o mayor que el mínimo elegido.

`data/` es salida: informes, progreso y copias. No es entrada. `scan_deck_silence.py` no recibe argumentos.

La medición no depende de Anki. `silence_detect.py` mide cualquier ruta de MP3. Lo que falta es leer `input/` y copiar desde ahí.

La copia actual solo acepta originales que estén dentro de `collection.media`. Un MP3 de `input/` sería rechazado aunque el programa lo hubiera medido.

### edit-audio-anki, solo como destino posterior

Este proyecto no se modifica. Se revisa solo para saber si podrá usar la carpeta de resultado.

Hoy `--from-scan` hace esto:

1. Si no pasas ruta, lista carpetas de `scan-deck-silence/data/`.
2. Solo muestra una carpeta si tiene `scan-report.json` y al menos un MP3 marcado ya copiado ahí.
3. Esa lista busca dos niveles: `data/<primer-nivel>/<segundo-nivel>/`.
4. Lee del informe los campos `profile`, `deck` y `flagged`.
5. Recorta los MP3 copiados. No los vuelve a sacar de Anki.
6. Al final pregunta si copiar los recortes a Anki. Si aceptas, usa el `profile` del informe como perfil de Anki, sin preguntar otro.

Si pasas la ruta a mano, `--from-scan` lee esa carpeta aunque no tenga dos niveles. La lista automática, sin ruta, sí exige los dos niveles.

## Qué se quiere añadir

Solo en `scan-deck-silence`:

- Seguir revisando un deck de Anki, con el mismo flujo de ahora.
- Poder revisar los MP3 sueltos de `input/`.
- Dejar el resultado en una carpeta de `data/` distinta de las carpetas de perfil.

La carpeta externa se pidió al inicio. En el último mensaje el uso descrito es `input/`. Esa opción externa queda anotada y no entra en la primera implementación, salvo que la vuelvas a pedir.

## Principio de implementación

- Al arrancar, un menú nuevo pregunta el origen.
- Si eliges Anki, el programa sigue el código actual.
- Si eliges `input/`, entra un camino nuevo.
- Las funciones actuales de Anki no cambian de resultado.
- `edit-audio-anki` no se modifica.

## Menú de origen

Al arrancar, después de comprobar `ffmpeg` y `ffprobe`:

```text
¿De dónde salen los MP3?
- Anki
- Carpeta input
```

`Anki` conserva el flujo actual.

`Carpeta input` no pide perfil ni deck, y no abre `collection.anki2`. Tampoco hace falta cerrar Anki para medir `input/`.

## Carpeta input

```text
scan-deck-silence/
├── input/
│   ├── .gitkeep
│   ├── algo.mp3
│   └── otro.mp3
└── data/
```

Uso previsto:

1. Copias los MP3 a `input/`, todos al mismo nivel.
2. Arrancas `python3 scan_deck_silence.py`.
3. Eliges `Carpeta input`.
4. El programa lista y mide los `.mp3` sueltos de `input/`.

No se crean subcarpetas dentro de `input/`. Si aparece una carpeta ahí, el programa la ignora y mide solo los MP3 sueltos.

`input/` no se mezcla con `data/`. Así una corrida no toma como entrada los MP3 que el propio scan copió.

## Qué se mide y qué se deja

La medición no cambia: silencio al inicio o al final, mínimo por defecto 0.3 segundos, tandas, pausa y reanudación.

Se ignoran webm, imágenes, carpetas y cualquier archivo que no sea MP3.

Al terminar, la carpeta de salida guarda:

- `scan-progress.json`
- `scan-report.json`
- `scan-report.md`
- los MP3 marcados, si eliges copiarlos

Los originales se quedan en `input/`. El scan copia. No mueve ni borra.

Se copian los MP3 marcados, igual que ahora con un deck. No se copian los revisados que no cumplen el criterio. El informe sí habla de todos los revisados: cuántos se midieron, cuántos quedaron marcados y el detalle de cada marcado.

## Dónde queda la salida

Cuando el audio sale de Anki, la ruta sigue siendo la de ahora:

```text
data/Ghost/Refold-English-1k-English-|-Transcription/
```

Cuando el audio sale de `input/`, no se usa `Ghost`. La salida queda en dos niveles:

```text
scan-deck-silence/
├── input/
│   ├── algo.mp3
│   └── otro.mp3
└── data/
    ├── Ghost/
    │   └── Refold-English-1k-English-|-Transcription/
    └── output-files/
        └── input/
            ├── scan-progress.json
            ├── scan-report.json
            ├── scan-report.md
            ├── algo.mp3
            └── otro.mp3
```

- `output-files` es el nombre elegido para el resultado de archivos que no vienen de Anki.
- `input` es el segundo nivel, porque esos MP3 salieron de `input/`.
- `--from-scan`, sin ruta, busca `data/<primer-nivel>/<segundo-nivel>/`. Con esta forma puede listar `output-files/input` sin cambiar `edit-audio-anki`.

Una corrida nueva de `input/` reemplaza los informes de `data/output-files/input/`, igual que una corrida nueva del mismo deck reemplaza los informes de esa carpeta. Los MP3 ya copiados no se borran solos.

## Cómo sigue edit-audio-anki, sin cambiarlo

El flujo que describiste es el correcto:

1. Pones los MP3 en `input/`.
2. `scan-deck-silence` mide y deja el Markdown, el JSON y los MP3 marcados.
3. Si luego quieres recortar, usas `edit-audio-anki`.

`--from-scan`, sin ruta, lista carpetas de dos niveles que tengan `scan-report.json` y MP3 marcados copiados. Por eso la salida de `input/` queda en `data/output-files/input/`. Así el menú puede mostrar `output-files/input` sin cambiar `edit-audio-anki`.

También se puede pasar la ruta:

```bash
python3 edit_audio_anki.py --from-scan '../scan-deck-silence/data/output-files/input'
```

El informe de `input/` tiene que traer `profile`, `deck` y `flagged`, porque `--from-scan` los exige. Se rellenan con `output-files` e `input`. Eso no convierte `output-files` en un perfil de Anki.

Hay otro límite, y tampoco se corrige ahora:

- Recortar con `--from-scan` y dejar los recortes en la carpeta de trabajo de `edit-audio-anki` puede funcionar con el programa actual, si la carpeta tiene el informe y los MP3 copiados.
- Si al final eliges copiar esos recortes a Anki, `--from-scan` usa el `profile` del informe. Si ese valor es `output-files`, buscaría `~/.local/share/Anki2/output-files/collection.media` y no encontraría ese perfil. Los recortes se quedarían en la carpeta de trabajo.

Para esta primera versión, después de `--from-scan` conviene elegir no copiar a Anki, o copiar a mano.

## Qué se reutiliza y qué se añade

| Pieza actual | En el flujo de `input/` |
| --- | --- |
| `silence_detect.py` | Se reutiliza tal cual. |
| Tandas, umbral, pausa y reanudación | Se reutilizan. |
| `report_writer.py` | Se puede reutilizar pasando `output-files` e `input` como si fueran perfil y deck. Así la salida queda en `data/output-files/input/`. |
| `anki_collection.py` | No se usa en el flujo de `input/`. El flujo de Anki lo sigue usando. |
| `copy_flagged.py` | El flujo de Anki se queda igual. La copia desde `input/` necesita un camino nuevo. |
| `scan_deck_silence.py` | El `main()` actual de Anki se conserva. El menú de origen decide el camino. |
| `edit-audio-anki` | No se modifica. |

Archivos nuevos previstos, cuando se apruebe implementar:

- `folder_source.py`: listar los MP3 sueltos de `input/`.
- Ajustes de menú en `terminal_ui.py`.
- `input/.gitkeep`.
- Una entrada en `.gitignore` para `input/*`, dejando `input/.gitkeep`.
- `data/output-files/` queda dentro de `data/*`, que ya está fuera de Git.

La documentación de uso se actualiza al final, cuando el flujo nuevo ya esté revisado.

## Qué no hace el flujo de input

- No lee Anki.
- No mueve ni borra los MP3 de `input/`.
- No usa subcarpetas dentro de `input/`.
- No recorta audio.
- No modifica `edit-audio-anki`.
- No cambia el scan de un deck.
- No copia los MP3 revisados que no quedaron marcados.

## Orden de trabajo

Cada etapa se implementa solo después de aprobar este plan, y el código de una etapa espera a que la anterior esté revisada.

### Etapa 0. Este plan

Revisar este archivo. No hay cambios de código.

### Etapa 1. Elegir el origen

Añadir el menú `Anki` y `Carpeta input`.

Si eliges `Anki`, el programa hace exactamente lo de ahora. Esta etapa puede listar los MP3 de `input/` y todavía no medir.

### Etapa 2. Medir input

Medir los MP3 sueltos de `input/` con el mismo umbral, las mismas tandas y el mismo progreso. Los informes quedan en `data/output-files/input/`.

El scan de un deck sigue escribiendo en `data/<perfil>/<deck>/`.

### Etapa 3. Copiar los marcados de input

Copiar los MP3 marcados a `data/output-files/input/`. Los originales se quedan en `input/`. La copia actual desde `collection.media` no cambia.

Después de esta etapa se puede comprobar, sin cambiar `edit-audio-anki`, si `--from-scan` lista `output-files/input`.

### Etapa 4. Documentación

Actualizar el README de `scan-deck-silence`. El README de `edit-audio-anki` no cambia en esta etapa.

## Cómo comprobar que Anki no cambió

Después de cada etapa:

1. Elegir `Anki`, el mismo perfil y un deck ya conocido. El programa tiene que pedir lo mismo que ahora y escribir en `data/<perfil>/<deck>/`.
2. `input/` vacío, o solo con archivos que no son MP3, tiene que avisar y no medir.
3. Los originales de `input/` tienen que seguir ahí después de medir y copiar.

## Fuera de este plan

- Cambios en `edit-audio-anki`.
- Subcarpetas dentro de `input/`.
- Carpeta externa, salvo que la vuelvas a pedir.
- Recortar silencios dentro de `scan-deck-silence`.
- Mover o borrar originales.
- Cambiar el criterio de silencio.
- Un explorador gráfico de carpetas.
- Leer formatos que no sean MP3.
- Preguntar el perfil de Anki al devolver un lote que no salió de un deck.
