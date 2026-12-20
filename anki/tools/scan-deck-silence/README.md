# scan-deck-silence

Herramienta de terminal para revisar los MP3 de un deck de Anki y encontrar los que tienen **3 segundos o más de silencio al inicio o al final**.

El diseño de la terminal es moderno: banner, paneles, menús de flechas y listados claros.

El plan de ataque está en [docs/PROPOSAL.md](docs/PROPOSAL.md).

## Estado

La etapa 1 está revisada. El uso está en [docs/USAGE-stage-1.md](docs/USAGE-stage-1.md). El plan y las pruebas quedan en [docs/STAGE-1.md](docs/STAGE-1.md).

La etapa 2, medir silencios, todavía no está hecha.

## Qué hace ahora

- Elige perfil y deck.
- Lista los MP3 de ese deck y de sus subdecks.
- Escribe `scan-report.json` y `scan-report.md`.

## Qué no hace todavía

- No detecta silencios.
- No copia archivos.
- No recorta audio.
- No modifica `edit-audio-anki`.
