# Anki: numerar el campo `id` y cambiar el tipo de nota

## El problema
1. **Numeración:** el campo `id` estaba vacío o incompleto en varios mazos.
2. **Tipos de nota:** originalmente había un solo tipo de tarjetas, `Transcription Cards`. De él nació una copia, `1k English | Dictation`, que fue mutando con campos y mejoras nuevas. Los mazos que seguían usando el original no recibían esos cambios.

## Cómo se está intentando solucionar
- Numerando el `id` con código Python en la Debug Console, con una vista previa antes de guardar.
- Pasando las notas de `Transcription Cards` al tipo `1k English | Dictation` con **Change Note Type**.

## Antes de cualquier cambio
1. Sincroniza el celular y luego la PC.
2. Crea una copia de seguridad: **File → Create Backup**.

## 1. Abrir la Debug Console
El código es Python y **solo funciona dentro de Anki**, no en la terminal (zsh da `parse error`).

En la ventana principal presiona `Ctrl + Shift + .` o `Ctrl + Shift + ;`, pega el código en el cuadro de arriba y ejecútalo con `Ctrl + Enter`.

![Debug Console](img/02-debug-console.png)

## 2. Numerar un mazo

![Campo id incompleto](img/01-id-incompleto.png)

Ejecuta primero con `APLICAR = False` (vista previa, no cambia nada). Si el orden es correcto, cambia a `True`. **Sobrescribe todos los `id` del mazo.**

```python
# CAMBIA: False = solo vista previa; True = guarda los números
APLICAR = False
# CAMBIA: nombre exacto de tu mazo (los subdecks se separan con ::)
MAZO = "Refold English::1k English | Dictation"


# Busca las notas del mazo (incluye sus subdecks) y las ordena
nids = sorted(mw.col.find_notes(f'"deck:{MAZO}"'))  # orden de creación
# Carga el contenido de cada nota
notes = [mw.col.get_note(n) for n in nids]
# CAMBIA "id" en todo el código si tu campo de numeración tiene otro nombre
# Notas que ya tienen número, y cuáles no coinciden con el orden
llenos = [(i, n["id"]) for i, n in enumerate(notes, 1) if n["id"].strip()]
distintos = [(i, v) for i, v in llenos if v.strip() != str(i)]
print("Notas:", len(notes), "Con id:", len(llenos), "No coinciden:", len(distintos))
print(distintos[:10])
# Muestra las 10 primeras
# CAMBIA "example_sentence" por un campo de texto de tus notas
for i, n in enumerate(notes[:10], 1):
    print(i, n["id"], n["example_sentence"])

# Escribe 1, 2, 3... y guarda (reemplaza los id que ya existan)
if APLICAR:
    for i, n in enumerate(notes, 1):
        n["id"] = str(i)
    mw.col.update_notes(notes)
    mw.reset()
    print("Numerado")
```

## 3. Numerar cada subdeck desde 1 (4k English)
Aquí se ordena por el nombre del audio (`01_0001_example.mp3`).

![Subdecks del 4k](img/03-subdecks-4k.png)

```python
# CAMBIA: False = solo vista previa; True = guarda los números
APLICAR = False

# CAMBIA: range(1, 7) recorre del 1 al 6 (el último número no se incluye)
for libro in range(1, 7):
    # CAMBIA la ruta por la de tus subdecks; {libro} es el número de cada uno
    nids = mw.col.find_notes(f'"deck:Essential English::4k English | Dictation::{libro}.Book"')
    # Ordena por audio. CAMBIA "sentence_audio" por el campo que marque tu orden
    # (los números en los nombres deben llevar ceros: 0001, 0002...)
    notes = sorted(map(mw.col.get_note, nids), key=lambda n: n["sentence_audio"])
    print(f"\nLibro {libro}: {len(notes)} notas")
    # Numera desde 1 en cada subdeck y muestra las 3 primeras y 3 últimas
    # CAMBIA "sentence_audio", "example_sentence" e "id" por tus campos
    for i, note in enumerate(notes, 1):
        if i <= 3 or i > len(notes) - 3:
            print(i, note["sentence_audio"], note["example_sentence"])
        if APLICAR:
            note["id"] = str(i)
    # Guarda los cambios de este subdeck
    if APLICAR:
        mw.col.update_notes(notes)
        print("Numerado")

# Actualiza la pantalla de Anki
if APLICAR:
    mw.reset()
```

Si ves la lista pero ningún `id` cambió, sigue en `APLICAR = False`.

![Vista previa](img/04-vista-previa.png)

## 4. Pasar de "Transcription Cards" a "1k English | Dictation"
1. En **Browse**, escribe `"note:Transcription Cards"` (con comillas) en la barra ancha sobre la tabla, **no** en "Sidebar filter".

   ![Barra de búsqueda](img/05-barra-de-busqueda.png)

2. Revisa la columna **Deck**, selecciona todo (`Ctrl + A`) y abre **Notes → Change Note Type** (`Ctrl + Shift + M`).
3. Empareja cada campo con el de su mismo nombre. `bg_mobile` y `bg_desktop` quedan en **(Nothing)**.
4. En **Templates** (el diseño de la tarjeta) deja `SentenceTranscription → SentenceTranscription`.
5. Pulsa **Save**.

![Change Note Type](img/06-change-note-type.png)

Un campo o plantilla sin asignar puede hacer que pierdas contenido o tarjetas.

Al sincronizar, si Anki pide sincronización completa, elige **Upload** en la PC y después **Download** en el celular.

## 5. Dudas frecuentes

![id faltante y columna Due](img/07-id-faltante-y-due.png)

- **Faltan `id` tras el cambio:** en `Transcription` solo 70 notas tenían `id` y coincidían con el orden. Se completa con el código de la sección 2, usando `MAZO = "Refold English::1k English | Transcription"`.
- **Columna Due:** una fecha es el próximo repaso; `New #897` es una tarjeta sin estudiar y su posición en la cola.
- **Aviso "Show Duplicates":** el primer campo (`id`) se repite entre mazos del mismo tipo de nota. No afecta los repasos. Si importas texto para actualizar notas, incluye el GUID.

## Lista de comprobación
- [ ] `1k English | Transcription` numerado hasta 1000
- [ ] Libros del 4k cambiados al nuevo tipo de nota
- [ ] Tarjetas revisadas con **Preview**
- [ ] PC y celular sincronizados
