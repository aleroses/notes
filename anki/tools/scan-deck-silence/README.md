# scan-deck-silence

Herramienta de terminal para revisar los MP3 de un deck de Anki y encontrar los que tienen silencio al inicio o al final. El mínimo por defecto es **0.3 segundos**, y se puede cambiar.

El diseño de la terminal es moderno: banner, paneles, menús de flechas y listados claros.

El plan de ataque está en [docs/PROPOSAL.md](docs/PROPOSAL.md). La guía completa está en [docs/USAGE.md](docs/USAGE.md).

## Instalar y ejecutar

Hace falta `ffmpeg` y `ffprobe`. La instalación de Python la haces tú.

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scan_deck_silence.py
```

Si el entorno ya existe, basta con activar `.venv` y ejecutar `python3 scan_deck_silence.py`. Cierra Anki antes de empezar.

## Estado

La etapa 1 está revisada. El uso está en [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md). El plan y las pruebas quedan en [docs/STAGE-1.md](docs/STAGE-1.md).

La etapa 2 está revisada. Mide con un mínimo por defecto de 0.3 segundos, y deja elegir otro tiempo. Se puede revisar de 10 en 10, con otra cantidad o todo de una vez, y también parar y retomar. El uso está en [docs/USAGE-stage-2.md](docs/USAGE-stage-2.md). El plan y las pruebas quedan en [docs/STAGE-2.md](docs/STAGE-2.md).

La etapa 3 está revisada. Copia a la carpeta de trabajo los MP3 marcados y deja los originales en Anki. El uso está en [docs/USAGE-stage-3.md](docs/USAGE-stage-3.md). El plan y las pruebas quedan en [docs/STAGE-3.md](docs/STAGE-3.md).

La etapa 4 está revisada. La guía completa está en [docs/USAGE.md](docs/USAGE.md). No cambia el programa.

## Qué hace ahora

- Elige perfil y deck.
- Lista los MP3 de ese deck y de sus subdecks.
- Mide el silencio al inicio y al final.
- Deja usar 0.3 segundos o elegir otro tiempo mínimo, en segundos.
- Deja revisar de 10 en 10, con otra cantidad o todo de una vez.
- Tras cada tanda, deja continuar o parar y guardar, salvo cuando se revisa todo de una vez.
- Al volver al mismo deck, retoma lo pendiente y omite lo ya revisado.
- Si el deck ya estaba revisado por completo, avisa y deja retomar el informe, empezar de nuevo o salir.
- Marca los que tengan el tiempo mínimo elegido, o más, en cualquiera de esos extremos.
- Escribe `scan-progress.json`, `scan-report.json` y `scan-report.md`.
- `scan-report.md` muestra el resumen y solo los MP3 marcados.
- Si la revisión está completa, deja copiar los MP3 marcados a `data/<perfil>/<deck>/`.
- Si un marcado ya está en esa carpeta, avisa y deja omitir, reemplazar la copia o cancelar.
- Los informes anotan qué se copió y dónde quedó.

## Qué no hace todavía

- No recorta audio.
- No modifica `edit-audio-anki`.
- No mueve ni borra los originales de `collection.media`.
