# Uso de la etapa 2

Esta guía es para medir silencios al inicio o al final de los MP3 de un deck. El mínimo por defecto es **0.3 segundos**, y puedes elegir otro tiempo. Puedes revisar de 10 en 10, con otra cantidad o todo de una vez. También se puede pausar y retomar otro día. Todavía no copia archivos y no recorta audio.

La etapa 2 está revisada. Esta guía describe cómo usarla.

## Qué vas a obtener

- En la terminal, los MP3 marcados de cada tanda.
- En la carpeta de trabajo, `scan-progress.json`, `scan-report.json` y `scan-report.md`.

## Antes de empezar

1. Cierra Anki.
2. Abre una terminal.
3. Ten listo el entorno de la etapa 1.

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

1. El mismo inicio de la etapa 1: perfil y deck.
2. Pregunta el tiempo mínimo de silencio:
   - `Usar 0.3 segundos (por defecto)`
   - `Elegir otro tiempo`
3. Si eliges otro tiempo, escríbelo en **segundos**, por ejemplo `0.5` o `1`. No uses milisegundos: `0.3` segundos son 300 milisegundos.
4. Si ese deck ya tenía avance a medias, pregunta si retomar o empezar de nuevo.
5. Si ese deck ya se revisó por completo, lo dice y ofrece retomar, empezar de nuevo o salir.
6. Pregunta cómo revisar:
   - `Revisar de 10 en 10`
   - `Revisar todo de una vez`
   - `Elegir otra cantidad`
7. Si eliges otra cantidad, escribe un número, por ejemplo `50`. Entonces revisa de 50 en 50.
8. Mide esa tanda y muestra si encontró algo.
9. Si no elegiste todo de una vez, pregunta si continuar con los siguientes o parar y guardar.
10. Si paras, otro día puedes seguir por donde lo dejaste.
11. Al terminar o al parar, deja los informes actualizados.

Si una tanda no encuentra nada, igual puedes continuar. Si encuentra algo, puedes seguir o parar ahí.

`Revisar todo de una vez` mide todos los pendientes sin preguntar entre tandas.

## Cómo revisar

Abre `scan-report.md` dentro de `data/<perfil>/<deck>/`.

Ese Markdown muestra el resumen y solo los MP3 marcados. No lista cada archivo del deck.

Comprueba algunos archivos marcados: deben tener el tiempo mínimo elegido, o más, de silencio al inicio o al final. Un silencio solo en medio del audio no debe marcarlos.

## Cómo retomar

1. Cierra Anki.
2. Vuelve a ejecutar `python3 scan_deck_silence.py`.
3. Elige el mismo perfil y el mismo deck.
4. Elige otra vez el tiempo mínimo. Si cambias el tiempo, el avance anterior no se reutiliza.
5. Elige `Retomar donde se dejó`.
6. Elige otra vez cómo revisar: de 10 en 10, todo de una vez u otra cantidad.
7. El programa omite los ya revisados y sigue por los pendientes.

No elijas `Empezar de nuevo` si quieres conservar el avance. Esa opción borra solo el progreso de ese deck.

## Si el deck ya estaba revisado

1. Cierra Anki.
2. Vuelve a ejecutar `python3 scan_deck_silence.py`.
3. Elige el mismo perfil y el mismo deck.
4. Elige el mismo tiempo mínimo de la corrida anterior.
5. El programa dice que ese deck ya se revisó por completo.
6. Elige con flechas:
   - `Retomar donde se dejó`: muestra el informe anterior, sin volver a medir.
   - `Empezar de nuevo`: mide otra vez todos los MP3 de ese deck.
   - `Salir`: no cambia nada.

Si el avance anterior se midió con otro tiempo mínimo, el programa no lo reutiliza. Hay que medir otra vez con el tiempo elegido.

## Si algo falla

- **Anki está abierto:** ciérralo y vuelve a ejecutar.
- **Una tanda no marca nada:** puede ser correcto. Puedes continuar.
- **Quieres repetir el deck desde cero:** elige `Empezar de nuevo`. Eso borra solo el progreso de ese deck.
- **Falta `ffmpeg`:** esta etapa lo necesita para medir el silencio.
- **Falta un paquete de Python:** activa `.venv` y repite `python3 -m pip install -r requirements.txt`.
- **Cortaste a mitad de una tanda:** esa tanda incompleta se vuelve a medir. El avance de las tandas ya terminadas se conserva.
- **El informe no coincide con el tiempo que elegiste:** esa corrida usó otro umbral. Vuelve a ejecutar el comando y elige el tiempo otra vez.
- **Escribiste 300 pensando en milisegundos:** el programa pide segundos. 300 milisegundos se escriben `0.3`.

## Qué no cambia

Anki no se modifica. Los MP3 siguen en `collection.media`. Esta etapa no copia ni recorta audio.
