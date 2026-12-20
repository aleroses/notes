# scan-deck-silence

Herramienta de terminal para revisar los MP3 de un deck de Anki y encontrar los que tienen **3 segundos o más de silencio al inicio o al final**.

El diseño de la terminal debe ser moderno: banner, paneles, menús de flechas y listados claros.

El plan de ataque está en [docs/PROPOSAL.md](docs/PROPOSAL.md).

## Estado

La etapa 1 está en plan. Todavía no hay código. El comando `python3 scan_deck_silence.py` no existe aún y no se ha revisado.

- Plan de la etapa 1: [docs/STAGE-1.md](docs/STAGE-1.md)
- Uso previsto: [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md)

## Qué no hace todavía

- No lista decks.
- No detecta silencios.
- No copia archivos.
- No recorta audio.
- No modifica `edit-audio-anki`.
