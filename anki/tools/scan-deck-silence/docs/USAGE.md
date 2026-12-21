# Uso de scan-deck-silence

Esta guía reúne el flujo completo. Sirve para elegir un perfil y un deck, medir el silencio al inicio o al final, leer los informes y copiar los MP3 marcados.

Las guías de cada etapa se mantienen. Esta es la guía para usar el programa ahora. La etapa 4 quedó revisada el 2026-12-20.

## Qué hace

- Pide un perfil de Anki y un deck.
- Revisa los MP3 de ese deck y de sus subdecks.
- Marca los que tengan silencio al inicio o al final. Por defecto, 0.3 segundos o más.
- Deja revisar de 10 en 10, con otra cantidad o todo de una vez.
- Guarda el avance para retomar otro día.
- Cuando la revisión está completa, deja copiar los MP3 marcados a la carpeta de trabajo.
- Deja los originales en Anki.

No recorta audio y no modifica `edit-audio-anki`.

## Antes de empezar

1. Cierra Anki.
2. Abre una terminal.
3. Comprueba que existen `ffmpeg` y `ffprobe`. El programa los usa para medir el silencio.

## Instalar

Solo hace falta la primera vez, o si todavía no existe el entorno:

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Si el entorno ya existe:

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
source .venv/bin/activate
```

## Ejecutar

```bash
python3 scan_deck_silence.py
```

## Corrida completa

1. Si hay varios perfiles, elige uno con flechas. Si hay uno solo, el programa lo usa y lo indica.
2. Escribe el nombre del deck o un fragmento.
   - Si hay una coincidencia, usa ese deck.
   - Si hay varias, elige con flechas.
   - Si hay más de 30, pide un fragmento más largo.
3. Elige el tiempo mínimo de silencio:
   - `Usar 0.3 segundos (por defecto)`
   - `Elegir otro tiempo`
4. Si eliges otro tiempo, escríbelo en **segundos**, por ejemplo `0.5` o `1`. No uses milisegundos: `0.3` segundos son 300 milisegundos.
5. Elige cómo revisar:
   - `Revisar de 10 en 10`
   - `Revisar todo de una vez`
   - `Elegir otra cantidad`
6. Si eliges otra cantidad, escribe un número, por ejemplo `50`. Entonces revisa de 50 en 50.
7. El programa mide esa tanda y muestra si encontró algo.
8. Si no elegiste todo de una vez, pregunta si continuar o `Parar y guardar`.
9. Cuando no quedan pendientes, muestra los marcados y el resumen.
10. Si hay marcados, pregunta:
    - `Copiar los MP3 marcados`
    - `No copiar ahora`
11. Si algún marcado ya está en la carpeta de trabajo, pregunta:
    - `Omitir los que ya están`
    - `Reemplazar los que ya están`
    - `Cancelar la copia`

Si una tanda no encuentra nada, igual puedes continuar. Si paras, el avance queda guardado.

`Revisar todo de una vez` mide todos los pendientes sin preguntar entre tandas.

## Informes

Cada corrida escribe en `data/<perfil>/<deck>/`:

- `scan-progress.json`: avance para retomar.
- `scan-report.json`: detalle de la revisión y de la copia.
- `scan-report.md`: resumen y solo los MP3 marcados.

En la tabla de marcados:

- **Duración** es el largo total del MP3.
- **Inicio** es el silencio al comienzo, en segundos.
- **Final** es el silencio al final, en segundos.
- Un `0.000 s` significa que no se detectó, en ese extremo, un silencio igual o mayor que el tiempo elegido.

Los nombres de carpeta cambian espacios y `::` por `-`. El nombre real del deck queda dentro de los informes.

Esos archivos no se suben a Git.

## Copia

La copia solo ocurre cuando la revisión del deck está completa. Si quedan pendientes, el programa guarda el avance y no copia.

Los MP3 marcados se copian a la misma carpeta de los informes, con el nombre original. Los originales siguen en `collection.media`.

Si no hay ningún marcado, lo dice y no copia nada.

## Cómo retomar

1. Cierra Anki.
2. Vuelve a ejecutar `python3 scan_deck_silence.py`.
3. Elige el mismo perfil y el mismo deck.
4. Elige otra vez el tiempo mínimo. Si cambias el tiempo, el avance anterior no se reutiliza.
5. Elige `Retomar donde se dejó`.
6. Si aún quedan pendientes, elige otra vez cómo revisar. El programa omite los ya revisados.
7. Si la revisión ya estaba completa, muestra el informe anterior y ofrece copiar.

## Si el deck ya estaba revisado

El programa lo dice y ofrece:

- `Retomar donde se dejó`: muestra el informe anterior, sin volver a medir, y luego ofrece copiar.
- `Empezar de nuevo`: mide otra vez todos los MP3 de ese deck.
- `Salir`: no cambia nada.

`Empezar de nuevo` borra solo el progreso de ese deck. No borra los audios de Anki ni los MP3 ya copiados.

## Cómo revisar el resultado

Abre `data/<perfil>/<deck>/`.

Comprueba:

1. `scan-report.md` muestra el resumen, los marcados y, si hubo copia, qué se copió.
2. Los MP3 copiados están ahí, con el mismo nombre que en Anki.
3. Esos mismos archivos siguen en la carpeta de medios del perfil.

## Si algo falla

- **Anki está abierto:** ciérralo y vuelve a ejecutar.
- **No hay decks con ese fragmento:** escribe otra parte del nombre.
- **Una tanda no marca nada:** puede ser correcto. Puedes continuar.
- **La revisión quedó a medias:** retoma hasta que no queden pendientes. La copia espera a ese momento.
- **Cortaste a mitad de una tanda:** esa tanda incompleta se vuelve a medir. El avance de las tandas ya terminadas se conserva.
- **El archivo ya estaba en la carpeta de trabajo:** elige omitir, reemplazar la copia de trabajo o cancelar.
- **Un marcado ya no está en `collection.media`:** queda anotado como error de copia. El resto se copia igual.
- **Falta `ffmpeg`:** el programa lo necesita para medir el silencio.
- **Falta un paquete de Python:** activa `.venv` y repite `python3 -m pip install -r requirements.txt`.
- **Escribiste 300 pensando en milisegundos:** el programa pide segundos. 300 milisegundos se escriben `0.3`.

## Qué no cambia

Anki no se modifica. Los MP3 originales siguen en `collection.media`. Este programa copia y no recorta audio.
