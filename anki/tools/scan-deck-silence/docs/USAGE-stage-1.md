# Uso de la etapa 1

Esta guía describe la etapa 1, cuando el programa solo listaba los MP3 de un deck.

El comando actual ya mide silencios y puede copiar los MP3 marcados. Para usarlo, sigue [USAGE-stage-3.md](USAGE-stage-3.md).

## Qué vas a obtener

- En la terminal, la lista de MP3 del deck, con banner, paneles y menús de flechas.
- En la carpeta de trabajo, `scan-report.json` y `scan-report.md`.

## Antes de empezar

1. Cierra Anki.
2. Abre una terminal.

## Instalar, solo la primera vez

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Si el entorno ya existe, basta con:

```bash
cd /home/ghost/Documents/notes/anki/tools/scan-deck-silence
source .venv/bin/activate
```

## Ejecutar

```bash
python3 scan_deck_silence.py
```

## Qué vas a ver

1. Un banner de inicio.
2. Si hay varios perfiles, un menú. Elige con flechas y Enter.
3. Si hay un solo perfil, el programa lo indica y sigue.
4. Te pide un fragmento del deck, por ejemplo `4k` o `dictation`.
5. Si hay varias coincidencias, eliges el deck con flechas. El nombre se ve completo, por ejemplo `Padre::Hijo`.
6. Si hay más de 30 coincidencias, te pide un fragmento más largo.
7. Al terminar, ves una tabla de MP3 y un resumen con la ruta de los informes.

## Cómo revisar

Abre `scan-report.md` dentro de `data/<perfil>/<deck>/`.

Comprueba que los nombres coinciden con los audios del deck. Si un archivo sale como faltante, esa nota apunta a un MP3 que no está en `collection.media`.

## Si algo falla

- **Anki está abierto:** ciérralo y elige `Ya cerré Anki`.
- **No encuentra el deck:** escribe otro fragmento. Prueba una parte más corta o más larga del nombre.
- **No aparece ningún perfil:** revisa que exista `/home/ghost/.local/share/Anki2/<perfil>/collection.anki2`.
- **Falta un paquete:** activa `.venv` y repite `python3 -m pip install -r requirements.txt`.
- **No hay terminal interactiva:** ejecuta el comando en una terminal normal, no desde un entorno sin teclado.

## Qué no cambia

Anki no se modifica. Los MP3 siguen en `collection.media`. Esta etapa no recorta audio.
