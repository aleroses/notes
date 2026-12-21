# Uso de la etapa 3

Esta guía es para copiar a la carpeta de trabajo los MP3 marcados de un deck. Los originales se quedan en Anki. Esta etapa no recorta audio.

La etapa 3 está revisada. Esta guía describe la copia. Para el flujo completo, sigue [USAGE.md](USAGE.md). El comando es `python3 scan_deck_silence.py`.

## Qué vas a obtener

- En la terminal, cuántos MP3 se copiaron y en qué carpeta quedaron.
- En `data/<perfil>/<deck>/`, los MP3 marcados, con su nombre original, junto a los informes.

## Antes de empezar

1. Cierra Anki.
2. Abre una terminal.
3. Ten listo el entorno de las etapas anteriores.
4. Conviene tener la revisión de ese deck ya completa. Si quedó a medias, el programa guarda el avance y no copia.

## Instalar, si aún no está el entorno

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

## Qué vas a ver

1. El mismo inicio de la etapa 2: perfil, deck y tiempo mínimo.
2. Si hace falta, la revisión por tandas, o retomar lo pendiente.
3. Cuando la revisión está completa, el listado de marcados y el resumen.
4. Si hay marcados, pregunta con flechas:
   - `Copiar los MP3 marcados`
   - `No copiar ahora`
5. Si algún marcado ya está en la carpeta de trabajo, pregunta:
   - `Omitir los que ya están`
   - `Reemplazar los que ya están`
   - `Cancelar la copia`
6. Copia los archivos y muestra cuántos quedaron en la carpeta de trabajo.

Si no hay ningún marcado, lo dice y no copia nada.

Si eliges `No copiar ahora`, los informes se quedan sin copia nueva.

## Si el deck ya estaba revisado

1. Cierra Anki.
2. Vuelve a ejecutar `python3 scan_deck_silence.py`.
3. Elige el mismo perfil, el mismo deck y el mismo tiempo mínimo.
4. Elige `Retomar donde se dejó`.
5. El programa muestra el informe anterior.
6. Si hay marcados, ofrece copiarlos.

`Empezar de nuevo` borra solo el progreso de ese deck. Los MP3 ya copiados no se borran.

## Cómo revisar

Abre la carpeta `data/<perfil>/<deck>/`.

Comprueba tres cosas:

1. Los MP3 marcados están ahí, con el mismo nombre que en Anki.
2. Esos mismos archivos siguen en `collection.media`.
3. `scan-report.md` dice qué se copió y dónde quedó.

Un deck útil para esta prueba es `Refold English::1k English | Transcription`. La última revisión completa, con `0.4` segundos, dejó 111 marcados.

## Si algo falla

- **Anki está abierto:** ciérralo y vuelve a ejecutar.
- **La revisión quedó a medias:** retoma hasta que no queden pendientes. La copia espera a ese momento.
- **No hay marcados:** no hay nada que copiar.
- **El archivo ya estaba en la carpeta de trabajo:** elige omitir, reemplazar la copia de trabajo o cancelar.
- **Un marcado ya no está en `collection.media`:** queda anotado como error de copia. El resto se copia igual.
- **Quieres repetir la medición:** elige `Empezar de nuevo`. Eso no borra los MP3 ya copiados.
- **Falta un paquete de Python:** activa `.venv` y repite `python3 -m pip install -r requirements.txt`.

## Qué no cambia

Anki no se modifica. Los MP3 originales siguen en `collection.media`. Esta etapa copia y no recorta audio.
