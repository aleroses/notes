# Diagnóstico de plantillas Anki

Informe de revisión de `front.html`, `back.html` y `styles.css`. El HTML y el JavaScript actuales se tratan como código que ya funciona: este documento no propone aplicar cambios todavía. Cada hallazgo explica la causa y deja los pasos para una refactorización posterior.

Ámbito revisado:

- Frente: `front.html` (plantilla sin `html`, `head` ni `body`).
- Reverso: `back.html` (misma restricción).
- Estilos compartidos: `styles.css` (equivalente a la sección Styling de Anki).

Anki envuelve la plantilla en un `div` con clase `card` y, en modo oscuro, añade la clase `nightMode` al `body`. Esas dos piezas no aparecen en los HTML del repositorio y aun así forman parte de la cascada real.

## Resumen

La base BEM del bloque `media-card` está bien encaminada: elementos con `__` y modificadores con `--` coinciden entre el HTML, el CSS y las clases que el script añade en runtime (`--ready`, `--active`, `--playing`).

Lo que conviene corregir, en este orden, es otra cosa:

1. El modo oscuro deja el fondo de `.card` en `#fcfcfc` porque la regla que lo oscurecía está comentada, mientras el texto de varios bloques ya cambia a grises claros.
2. El reset de `box-sizing` se anula a sí mismo: la segunda regla universal impone `inherit` y el valor efectivo acaba en `content-box`.
3. Hay tres convenciones de nombre fuera de BEM (`icon-play`, `icon-pause`, `.meaning`), dos clases de HTML sin CSS (`.media-card__footer`, `.media-card__audio`) y un bloque final marcado como `Testing` que pinta los metadatos de carmesí y engancha cualquier `<footer>`.
4. Los IDs del reproductor solo existen para `getElementById`. `#myCard` no tiene ningún consumidor.
5. Colores, familias y medidas se repiten como literales. No hay `:root`.

Ninguna de esas correcciones debe hacerse en un solo paso. Más abajo, cada apartado cierra con una secuencia concreta y con lo que hay que mirar en Anki Desktop y AnkiMobile antes de borrar nada.

## Inventario de clases

Clases del bloque que sí tienen regla en `styles.css`:

| Clase | Frente | Reverso | CSS |
| --- | --- | --- | --- |
| `media-card` | sí | sí | sí |
| `media-card__figure` | sí | sí | sí |
| `media-card__video-container` | sí | sí | sí |
| `media-card__canvas` | sí | sí | sí |
| `media-card__canvas--active` | la añade el JS | la añade el JS | sí |
| `media-card__video` | sí | sí | sí |
| `media-card__video--ready` | la añade el JS | la añade el JS | sí |
| `media-card__play-button` | sí | sí | sí |
| `media-card__play-button--playing` | la añade el JS | la añade el JS | sí |
| `media-card__expression` | comentada | sí | sí |
| `media-card__expression-text` | comentada | sí | sí |
| `media-card__divider` | no | sí | sí |
| `media-card__meaning` | no | sí | sí |
| `media-card__meaning-text` | no | sí | sí |
| `media-card__extra` | no | sí | sí |
| `media-card__notes` | no | sí | sí |
| `media-card__notes-figure` | no | sí, vacía | sí |

Clases presentes en el HTML y ausentes en el CSS:

| Clase | Dónde | Efecto actual |
| --- | --- | --- |
| `media-card__footer` | `div` del frente y `<footer>` del reverso | Ninguno. El estilo visible del `<footer>` viene del selector de etiqueta del bloque `Testing`. |
| `media-card__audio` | `div` oculto del reverso | Ninguno. Lo oculta el atributo HTML `hidden`. |
| `icon`, `icon-play`, `icon-pause` | SVG de ambos lados | Sí hay CSS, pero el selector es `svg.icon`, `svg.icon-play` y `svg.icon-pause`, no una clase BEM suelta. |

Selector CSS sin clase equivalente en el HTML:

| Selector | Líneas en `styles.css` |
| --- | --- |
| `.meaning` | 225–240, agrupado con `.media-card__expression` |

IDs:

| ID | Frente | Reverso | ¿Lo usa el CSS? | ¿Lo usa el JS? |
| --- | --- | --- | --- | --- |
| `myCard` | sí | sí | no | no |
| `ambient-canvas` | sí | sí | no | `getElementById` |
| `videoAnki` | sí | sí | no | `getElementById` |
| `playPauseOutsideBtn` | sí | sí | no | `getElementById` |

---

## 1. Metodología BEM y nomenclatura

### Lo que ya cumple BEM

El bloque se llama `media-card`. Los elementos usan un solo nivel de `__` (`media-card__video`, `media-card__play-button`, `media-card__notes-figure`). Los modificadores usan `--` y se añaden junto a la clase del elemento, que es la forma correcta:

- `media-card__video` + `media-card__video--ready`
- `media-card__canvas` + `media-card__canvas--active`
- `media-card__play-button` + `media-card__play-button--playing`

`media-card__notes-figure` y `media-card__expression-text` llevan un guion dentro del nombre del elemento. Eso es BEM válido: el guion simple pertenece al nombre; el separador de elemento sigue siendo `__`. No hace falta convertirlos en `media-card__notes__figure`. BEM desaconseja elementos de elementos.

Esos modificadores están escritos igual en el script y en la hoja. Esa coincidencia hay que conservarla en cualquier renombre: si cambia la clase en un archivo y no en los otros, el video permanece en `opacity: 0` o el icono de pausa no llega a mostrarse.

### Desvíos

**Iconos.** En ambos HTML el SVG lleva `class="icon icon-play"` y `class="icon icon-pause"`. Un modificador BEM se escribe `icon icon--play`. Con un solo guion, `icon-play` se lee como otro bloque, no como modificador de `icon`. El CSS lo selecciona así:

```189:203:styles.css
.media-card__play-button svg.icon {
  display: none;
  width: 70%;
  height: 70%;
  fill: currentColor;
  stroke: currentColor;
}
.media-card__play-button svg.icon-play {
  display: block;
}
.media-card__play-button--playing svg.icon-pause {
  display: block;
}
.media-card__play-button--playing svg.icon-play {
  display: none;
}
```

El prefijo de etiqueta (`svg.`) sube la especificidad a (0, 1, 1) sin aportar una distinción que la clase no cubra ya. El botón solo contiene esos dos SVG.

**`.meaning`.** En la línea 226 el grupo es `.media-card__expression, .meaning`. En el reverso el párrafo es `media-card__meaning` y el texto es `media-card__meaning-text`. `.meaning` no aparece en ningún HTML. Las propiedades de ese grupo (familia, 23px, color blanco, padding, radio) alcanzan a la expresión y no al significado.

**`.media-card__footer` no tiene regla.** El frente mete el botón en un `div.media-card__footer` y los campos `season` / `episode_title` en un `<footer>` sin clase. El reverso mete el botón en `<footer class="media-card__footer">`. La clase parece compartida, pero quien pinta el pie es el selector de etiqueta `footer` del final de la hoja. Por eso el mismo nombre de clase describe dos estructuras distintas:

- Frente: la clase envuelve solo el botón; el pie de metadatos queda fuera de BEM.
- Reverso: la clase y la etiqueta `<footer>` son el mismo nodo, y ese nodo solo contiene el botón.

**`hr.media-card__divider`.** La clase sola bastaría. El prefijo `hr` obliga a que el elemento siga siendo un `<hr>` para recibir el estilo. Misma especificidad innecesaria que en `svg.icon`.

### Por qué importa

BEM sirve aquí para que frente, reverso, CSS y las tres clases que el JS conmuta sigan siendo el mismo contrato. Un selector de etiqueta o una clase suelta (`.meaning`, `footer`, `icon-play`) se sale de ese contrato: sigue funcionando hasta que alguien reordena el HTML o añade otro `<footer>`.

### Pasos antes de renombrar

1. Hacer la lista de clases del apartado anterior y tratarla como contrato. No renombrar un modificador que el JS añade (`--ready`, `--active`, `--playing`) sin actualizar `classList` en los dos scripts en el mismo cambio.
2. Unificar el pie en los dos HTML hacia una sola estructura, por ejemplo un `footer.media-card__footer` para metadatos y un elemento aparte para el botón, o al revés. Decidirlo antes de escribir CSS nuevo para `.media-card__footer`, porque hoy esa clase no tiene estilo y el aspecto real depende de `footer` / `footer span`.
3. Cambiar los iconos en los dos HTML y en el CSS en el mismo paso: `icon icon--play` e `icon icon--pause`, con selectores `.media-card__play-button .icon--play` (sin prefijo `svg.`).
4. Sustituir `.meaning` por `.media-card__meaning` solo después de decidir qué propiedades de ese grupo deben heredar el párrafo de traducción. Hoy el significado no recibe el color blanco ni el padding de ese bloque; copiar el grupo tal cual cambiaría el aspecto.
5. Quitar el prefijo `hr` del divisor cuando se toque esa regla, y comprobar en el reverso que la línea sigue centrada al 50%.

---

## 2. Uso de clases frente a IDs

### `#myCard`

Está en el `<section>` de las dos caras. Ninguna regla CSS lo usa. Ninguna llamada del script lo usa. Anki tampoco lo exige: el contenedor que Anki reconoce es `.card`, puesto por la aplicación alrededor de la plantilla.

Se puede eliminar en los dos HTML sin reemplazo.

### IDs del reproductor

`ambient-canvas`, `videoAnki` y `playPauseOutsideBtn` no tienen estilo asociado. Existen para `document.getElementById` en `initializeAmbientMode`, `togglePlayPauseVideo`, `updateVideoBottomButtonState` / `updateVideoUI` y `setupVideoPlayer` / `setupReverseCard`.

Cada uno ya tiene una clase única en la tarjeta:

| ID actual | Clase ya presente | Consulta equivalente |
| --- | --- | --- |
| `ambient-canvas` | `media-card__canvas` | `.media-card__canvas` |
| `videoAnki` | `media-card__video` | `.media-card__video` |
| `playPauseOutsideBtn` | `media-card__play-button` | `.media-card__play-button` |

El botón de estado ya se busca por clase (`querySelectorAll('.media-card__play-button')`). El alta del click sigue yendo al ID. Las dos vías conviven.

Anki no necesita estos IDs. Conviene conservarlos solo si se quieren como ancla estable del script mientras el HTML se reordena. En cuanto la estructura BEM quede fija, la clase es suficiente: hay un canvas, un video y un botón por cara.

### `{{FrontSide}}` y el documento único

Al final de `back.html` esta línea está comentada:

```html
<!-- {{FrontSide}} -->
```

Hoy cada cara es un documento distinto, así que repetir `id="videoAnki"` en el frente y en el reverso no choca. Si esa línea se activa, Anki inserta el frente dentro del reverso y el documento pasa a tener dos `myCard`, dos `ambient-canvas`, dos `videoAnki`, dos `playPauseOutsideBtn` y dos bloques `<script>`. `getElementById` devolvería el primer nodo (el del frente incrustado). Los listeners se registrarían dos veces.

Ese comentario debe seguir comentado mientras existan IDs y scripts duplicados. Pasar el script a clases no elimina el problema del doble `setup`: haría falta una sola inicialización para la tarjeta compuesta.

### Pasos antes de quitar IDs

1. Confirmar que `{{FrontSide}}` va a seguir comentado. Si la intención es usarlo, parar aquí y rediseñar la inicialización antes de tocar los IDs.
2. Quitar `id="myCard"` en los dos HTML. No hace falta clase nueva.
3. En una segunda pasada, sustituir cada `getElementById` por `querySelector` con la clase de la tabla. Hacerlo en los dos scripts a la vez y probar frente y reverso: play, pausa, fin de video, click en el video y click en el botón.
4. Solo después de esa prueba, borrar los tres IDs del HTML. El orden importa: si se borra el ID antes de cambiar el script, `getElementById` devuelve `null` y el reproductor deja de arrancar (las funciones salen en el `if (!videoElement) return`).

---

## 3. Variables CSS y estandarización

No hay bloque `:root` ni variables personalizadas. El modo oscuro está resuelto con `.nightMode` y `body.nightMode`, que es el mecanismo de Anki. Conviene mantener ese mecanismo. Las variables propias sirven para nombrar los literales; no sustituyen a la clase `nightMode`.

Anki reciente también publica tokens en el visor (`--fg`, `--canvas`, `--canvas-elevated`, `--border`, `--shadow`). Usarlos puede ser un paso posterior. Este informe se limita a variables de la propia plantilla, porque el aspecto actual está definido con hexadecimales fijos y no con esos tokens.

### Color

| Valor | Apariciones | Uso |
| --- | --- | --- |
| `#fcfcfc` | `body`, `.card` | Fondo de página y de tarjeta en modo claro |
| `#1f1f1f` | `body` | Texto de modo claro |
| `#131313` | `body.nightMode` | Fondo de `body` en modo oscuro. `.card` no lo recibe: su override está comentado |
| `#131415` | comentario en `.card` | Fondo de tarjeta oscura que hoy no se aplica |
| `#ddd` | `body.nightMode` | Texto heredado en modo oscuro |
| `#f3f3f3` | `.nightMode .media-card__expression` | Texto de la expresión en modo oscuro |
| `#999999` | `.nightMode .media-card__meaning-text` | Texto de la traducción en modo oscuro |
| `#ffa313` | `.media-card b, .media-card strong` | Énfasis dentro de la tarjeta |
| `#000` | `.media-card__video` | Fondo del video mientras `opacity` sigue en 0 |
| `rgba(0, 0, 0, 0.6)` | botón en reposo y `.media-card__meaning-text` | Superficie negra translúcida. El mismo valor cumple dos roles distintos |
| `rgba(0, 0, 0, 0.75)` | `:hover` y `:active` del botón | Estado presionado / hover |
| `rgba(0, 0, 0, 0.85)` | `.media-card__expression` | Fondo de la frase en inglés |
| `rgb(255, 255, 255)` y `white` | expresión y botón | El mismo blanco escrito de dos formas |
| `#303030` / `#444` | divisor, claro y oscuro | Línea entre frase y traducción |
| `#4b4e4f` / `#777878` | notas, claro y oscuro | Texto de notas |
| `#333` | imagen de notas | Fondo del hueco de imagen |
| `rgb(63, 63, 160)` | `.media-card__figure` | Fondo morado del marco. No se reutiliza; lee como color de prueba |
| `crimson` | `footer span` | Fondo de temporada y título. Está en el bloque `Testing` |

Sombras repetidas, candidatas a un solo token cada una: `0 3px 6px rgba(0, 0, 0, 0.23)` y `0 4px 8px rgba(0, 0, 0, 0.35)`.

### Tipografía

| Token posible | Valor actual | Dónde |
| --- | --- | --- |
| Familia de interfaz | `'Roboto', 'Helvetica Neue', 'Lato', sans-serif` | `body` |
| Familia de frase | `'Roboto', sans-serif` | grupo `.media-card__expression, .meaning` |
| Familia de notas | `'Notas Font', sans-serif` | segunda regla de `.media-card__notes` |
| Familia anulada | `'Helvetica Neue', sans-serif` | primera regla de `.media-card__notes`; la siguiente la pisa |
| Cuerpo | `20px` | `body` |
| Frase (grupo) | `23px` | grupo de expresión; luego la propia expresión lo sube a `26px` |
| Frase (final) | `26px` | `.media-card__expression` |
| Span de expresión | `1.5rem` | `.media-card__expression-text` (gana a los 26px del padre por especificidad) |
| Notas | `17px` | `.media-card__notes` |
| Interlineado de lectura | `1.5` | expresión y notas |

`1.5rem` se calcula contra el `font-size` del documento, no contra los 20px de `body`. Con el tamaño raíz habitual de 16px, el span queda en 24px dentro de un padre a 26px. Son tres tamaños para un solo texto.

### Espaciado y medida

| Valor | Dónde se repite |
| --- | --- |
| `max-width: 900px` | `.media-card` y `.media-card__figure` |
| `max-width: 700px` | `.media-card__expression` y `.media-card__extra` |
| `max-width: 560px` | `.media-card__video-container` |
| `margin: 15px auto` | video, bloque extra; el botón usa `15px auto 0 auto` |
| `gap: 20px` / `15px` | extra en escritorio y en el media query |
| `padding: 10px 15px` | grupo de la expresión |
| `border-radius: 10px` | expresión |
| `width: 160px` / `height: 160px` | figura de notas y su `flex-basis` |

### Propuesta de bloques, sin aplicarla todavía

Modo claro en `:root`. Modo oscuro en `body.nightMode` (y, si hace falta el mismo alcance, `.nightMode`), redefiniendo solo los tokens que cambian:

```css
:root {
  --card-bg: #fcfcfc;
  --card-fg: #1f1f1f;
  --accent: #ffa313;
  --media-bg: #000;
  --surface-veil: rgba(0, 0, 0, 0.6);
  --surface-veil-strong: rgba(0, 0, 0, 0.85);
  --control-bg: rgba(0, 0, 0, 0.6);
  --control-bg-hover: rgba(0, 0, 0, 0.75);
  --control-fg: #fff;
  --divider: #303030;
  --notes-fg: #4b4e4f;
  --font-ui: 'Roboto', 'Helvetica Neue', 'Lato', sans-serif;
  --font-notes: 'Notas Font', sans-serif;
  --text-body: 20px;
  --text-expression: 26px;
  --text-notes: 17px;
  --space-block: 15px;
  --measure-card: 900px;
  --measure-copy: 700px;
  --measure-video: 560px;
  --radius-copy: 10px;
}

body.nightMode {
  --card-bg: #131313;
  --card-fg: #ddd;
  --divider: #444;
  --notes-fg: #777878;
  --expression-fg: #f3f3f3;
  --meaning-fg: #999999;
}
```

Los nombres pueden ajustarse. Lo que no conviene mezclar en un solo token es `rgba(0, 0, 0, 0.6)`: hoy es fondo del botón y fondo de la traducción. Si más adelante uno de los dos cambia, un token compartido los arrastra a los dos.

`crimson` y `rgb(63, 63, 160)` no deberían entrar en `:root` hasta decidir si son colores de producto o restos de prueba. Ver el apartado 5.

### Pasos antes de introducir variables

1. Fijar el par claro/oscuro de `--card-bg` y `--card-fg` mirando la tarjeta real en los dos temas. Hoy `.card` permanece en `#fcfcfc` en modo oscuro (apartado 4). Si las variables se extraen del estado actual y se aplican tal cual, el modo oscuro seguirá con fondo claro.
2. Añadir `:root` y el bloque `body.nightMode` al inicio de la hoja, sin borrar todavía los literales.
3. Sustituir un grupo cada vez (fondos de página, luego texto, luego botón, luego divisor y notas) y revisar frente y reverso en claro y oscuro después de cada grupo.
4. Dejar `crimson` y el morado del `figure` fuera de esa pasada.
5. Unificar los tres tamaños de la expresión (23px, 26px, 1.5rem) en un solo token cuando se reescriba esa regla. Elegir el tamaño mirando la tarjeta, no copiando los tres.

---

## 4. Organización del CSS y cascada

### Comentarios de sección

Hay delimitadores, con tres estilos distintos:

- `/* ======= Reset & Globals ======= */`
- `/* === Estilos base (Modo Claro) === */`
- Bloques con línea doble `/* ====...==== */` para `media-card`, imagen/notas y fuentes
- `/* Testing */` al final, sin el mismo marco

Eso dificulta escanear la hoja. Falta un comentario de sección para el reproductor (video, canvas, keyframes), que hoy cuelga del epígrafe "Elemento: figure/video", y para el pie de página.

Orden de lectura actual:

1. Reset
2. `body` y `.card` en claro
3. `body.nightMode`, con `.card` oscuro comentado
4. Bloque `media-card`, video y canvas (el canvas oscuro va aquí, suelto)
5. Botón
6. Expresión, significado, divisor (el modo oscuro de cada uno va pegado, y eso está bien)
7. Extra, imagen, media query
8. Notas, interrumpidas por cuatro `@font-face` de "Notas Font"
9. Más reglas de notas
10. Dos `@font-face` de Roboto
11. `Testing` / `footer`

`@font-face` no depende del orden para aplicarse, pero partir `.media-card__notes` alrededor de las fuentes hace que la segunda declaración de `font-family` quede lejos de la primera. Quien lea solo el primer bloque creerá que las notas usan Helvetica Neue.

### El reset de `box-sizing` no deja `border-box`

```1:12:styles.css
* {
  padding: 0;
  margin: 0;
  box-sizing: border-box;
}

*,
*::before,
*::after {
  box-sizing: inherit;
}
```

Las dos reglas tienen la misma especificidad. Gana la segunda: todo elemento queda en `box-sizing: inherit`. En el elemento raíz, `inherit` usa el valor inicial de la propiedad, que es `content-box`. El resto de la tarjeta hereda `content-box`.

La primera declaración `border-box` es código muerto. Las únicas excepciones son los sitios que vuelven a pedir `border-box` a mano:

- `.media-card__expression, .meaning` (línea 239)
- `.media-card__extra` (línea 281)

Los hijos de esos dos nodos heredan `border-box` de su padre. El video, el botón y las notas siguen en `content-box`. Como casi no tienen padding, el fallo está oculto. Cualquier padding futuro en el botón o en el video se sumará a su ancho en lugar de caber dentro.

La forma estable de este reset es una sola de estas dos, no las dos a la vez:

```css
*, *::before, *::after {
  box-sizing: border-box;
}
```

o bien `box-sizing: border-box` solo en `html` y `inherit` en el universal. Después se pueden quitar las repeticiones de `.media-card__expression` y `.media-card__extra`.

### La expresión está declarada tres veces

| Líneas | Selector | Qué fija | Qué pasa después |
| --- | --- | --- | --- |
| 207–212 | `.media-card__expression` | centrado, ancho, `margin-top: 5px`, `max-width: 700px` | Sigue vigente |
| 214–217 | `.media-card__expression .media-card__expression-text` | `font-size: 1.5rem` | Sigue vigente: especificidad (0, 2, 0) |
| 225–240 | `.media-card__expression, .meaning` | Roboto, 23px, peso 400, blanco, padding, radio, `inline-block` | El 23px y el peso 400 los pisa el bloque siguiente en la expresión. `.meaning` no selecciona nada |
| 241–245 | `.media-card__expression` | peso 700, 26px, fondo `rgba(0, 0, 0, 0.85)` | Gana en esas tres propiedades por orden de fuente, misma especificidad (0, 1, 0) |
| 249–252 | `.nightMode .media-card__expression` | color `#f3f3f3`, fondo transparente | Gana en modo oscuro por especificidad (0, 2, 0) |

El span interior queda a `1.5rem` aunque el párrafo esté a 26px. El 23px del grupo no llega a verse en la expresión. Es una cascada legal y difícil de leer: el tamaño visible no es el de la regla que parece "la" de la expresión.

En modo claro el texto de `.media-card__meaning-text` no tiene `color` propio. Hereda `#1f1f1f` de `body` y se dibuja sobre `rgba(0, 0, 0, 0.6)`. Texto oscuro sobre un velo oscuro. El grupo que sí pone color blanco apunta a `.meaning`, no a `.media-card__meaning-text`.

### Modo oscuro de la tarjeta

```40:48:styles.css
body.nightMode {
  background-color: #131313;
  color: #ddd;
}

/* body.nightMode .card {
  background-color: #131415 !important;
} */
```

`.card` pide `min-height: 100vh` y `background-color: #fcfcfc`. Ese fondo tapa el de `body`. La regla que lo cambiaba en modo oscuro está comentada, así que la superficie de la tarjeta sigue clara mientras:

- el texto heredado pasa a `#ddd`;
- la expresión pasa a `#f3f3f3` y pierde su fondo oscuro (`background-color: transparent`);
- la traducción pasa a `#999999` y también pierde el velo;
- las notas pasan a `#777878`.

Esas reglas de texto se escribieron para un fondo oscuro. Con `.card` todavía en `#fcfcfc`, el inglés del reverso queda en claro sobre claro. El `!important` del comentario indica que, cuando esa regla estaba activa, había otro fondo compitiendo. Antes de reactivarla hay que mirar el estilo computado en Anki, no pegarla otra vez con `!important` por defecto.

El resto de overrides `.nightMode …` sí están bien colocados respecto a su regla base: llegan después y con más especificidad. Conviene mantener cada pareja junto a su componente, como ya ocurre con expresión, divisor, imagen y notas, en lugar de reunir todo el modo oscuro en un solo bloque lejano.

### `!important` en el botón

```178:188:styles.css
.media-card__play-button:hover {
  background: rgba(0, 0, 0, 0.75) !important;
  transform: scale(1.1);
}
.media-card__play-button:active {
  transform: scale(0.95);
  transition:
    transform 0.05s ease-in,
    background 0.05s ease-in;
  background: rgba(0, 0, 0, 0.75) !important;
}
```

Dentro de esta hoja ninguna regla posterior pisa el fondo del botón. El `!important` no resuelve un conflicto local. Puede estar defendiendo el botón frente al CSS del visor de Anki. Eso se comprueba en el estilo computado (Anki Desktop y AnkiMobile), no desde este archivo. Si el visor no impone un fondo, el `!important` sobra y hará más difícil un estado futuro (deshabilitado, foco, modo oscuro).

### Propiedades que la cascada anula o que no aplican

- `.media-card { align-content: space-between; }` (línea 60). El contenedor es flex column sin `flex-wrap`. `align-content` solo reparte líneas cuando hay más de una. Con una sola línea no cambia el diseño. El comentario de al lado, `align-items: center`, está desactivado.
- `.media-card__play-button { position: static; }` (línea 164). Es el valor inicial y nadie lo había cambiado antes.
- `.media-card__figure` fija `font-size: initial` y `flex: initial`. `initial` corta la herencia (el tamaño vuelve al del navegador, no a los 20px de `body`). Puede ser un reset deliberado contra estilos de Anki sobre `figure`. Hay que ver el estilo computado antes de quitarlo.
- `.media-card__notes` declara `font-family: 'Helvetica Neue', sans-serif` en la línea 330 y `font-family: 'Notas Font', sans-serif` en la línea 376. Misma especificidad: gana Notas Font. Helvetica en ese bloque es una declaración muerta. El `font-weight`, el tamaño, el color y el `white-space` del primer bloque sí siguen activos.
- `.media-card b, .media-card strong` pone el énfasis en `#ffa313`. Más abajo, `.media-card__notes b, .media-card__notes strong` devuelve `color: inherit` con especificidad mayor. El orden es el correcto: las notas no deben heredar el naranja. Si alguien mueve el bloque de énfasis por debajo de las notas, el naranja volverá a teñir las notas.

### El selector `footer` alcanza al reverso

```411:426:styles.css
/* Testing */

footer {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.25rem;
}

footer span {
  background-color: crimson;
}
```

En el frente hay un `<footer>` con dos `<span>` (temporada y título). Esos spans reciben fondo carmesí y el pie se alinea al final de la línea. Eso coincide con el marcado del frente.

En el reverso el botón vive dentro de `<footer class="media-card__footer">`. El selector de etiqueta también lo selecciona: ese pie pasa a ser flex column con `align-items: flex-end`. El botón sigue centrado porque su propia regla lleva `margin: 15px auto 0 auto`, y el margen automático horizontal gana a `align-items` en un flex. Si en una limpieza se quita el `auto` del botón, el control se irá al borde derecho del reverso. El acoplamiento ya está; el margen lo está tapando.

`footer span` no afecta al reverso: allí el pie no tiene spans.

### Pasos antes de reordenar la hoja

1. No reordenar y cambiar valores en el mismo commit. Primero dejar el comportamiento igual.
2. Corregir el reset a una sola estrategia de `box-sizing`. Revisar el ancho del video, del botón y del bloque de notas. Quitar después los `box-sizing` repetidos.
3. Juntar las tres reglas de `.media-card__expression` en una, conservando el resultado ganador (26px, peso 700, fondo oscuro, `max-width: 700px`) y decidiendo a propósito el `1.5rem` del span. Mover `.meaning` fuera del grupo en ese mismo momento, o borrarlo si se confirma que no hay HTML que lo use.
4. Juntar las dos reglas de `.media-card__notes` y dejar una sola `font-family`.
5. Subir los `@font-face` junto al reset, antes de los componentes.
6. Unificar el estilo de los comentarios (`/* === Nombre === */`) y añadir secciones para reproductor y pie. Colocar cada override `.nightMode` inmediatamente bajo su componente.
7. Tratar `footer` / `footer span` como el último bloque a tocar, junto con la decisión de estructura del apartado 1. Mientras el HTML del frente y del reverso no coincidan, una regla `.media-card__footer` no reproducirá el carmesí ni la alineación actual.

---

## 5. Código envejecido o no utilizado

Criterio acordado: lo que se vaya a retirar se comenta primero, se revisa frente y reverso en Anki (claro, oscuro, escritorio y móvil) y solo entonces se borra.

### CSS sin nodo que lo active

**`.meaning` (líneas 225–240).** No existe en `front.html` ni en `back.html`. El grupo sigue afectando a `.media-card__expression`. Comentar solo el selector `.meaning` y dejar las propiedades en `.media-card__expression` es el cambio seguro. Comentar el bloque entero quitaría padding, color y radio de la frase en inglés.

**Imagen de `.media-card__notes-figure` (líneas 284–323).** El reverso tiene `<figure class="media-card__notes-figure"></figure>` vacío. No hay campo `{{ }}` dentro, ni script que inserte un `img`. Las reglas de tamaño, `object-fit`, sombra y el media query de esa imagen no tienen destino hoy. El `flex: 0 0 160px` del figure sí ocupa 160px a la derecha de las notas en escritorio, aunque no haya imagen: eso es espacio vacío real, no una regla muerta. Antes de comentar el CSS de `img`, decidir si el figure va a recibir un campo (y entonces el CSS se queda) o si el hueco de 160px también sobra.

**`.media-card__audio`.** No tiene CSS. El `div` está vacío y con atributo `hidden`. Es un gancho de marcado, no una regla muerta. No borrarlo del HTML hasta confirmar que no se usa como punto de inserción de audio de Anki.

### Declaraciones pisadas o neutras

Comentar estas, en este orden, y mirar la tarjeta después de cada una:

1. `font-family: 'Helvetica Neue', sans-serif` de la primera regla de `.media-card__notes` (línea 330). La línea 376 ya impone Notas Font.
2. `position: static` del botón (línea 164).
3. `align-content: space-between` de `.media-card` (línea 60).
4. Los `box-sizing: border-box` repetidos, solo después de arreglar el reset del apartado 4.
5. La primera asignación `box-sizing: border-box` del universal, que la regla `inherit` anula. Mejor reemplazar el par completo que comentar una sola línea.

`font-size: initial` y `flex: initial` del figure no entran en esta lista hasta ver el estilo computado. Quitarlos puede cambiar el tamaño de fuente heredado dentro del marco.

### Comentarios que ya son código retirado

En CSS:

- `body.nightMode .card { background-color: #131415 !important; }` (líneas 46–48). No es basura: es el fondo oscuro de la tarjeta. Tratarlo en el apartado 4, no borrarlo como código muerto.
- `align-items: center` dentro de `.media-card` (línea 59).
- `line-height: 0.2` dentro del span de expresión (línea 216). Un interlineado de 0.2 colapsaría el texto; el comentario evita un bug. Puede borrarse cuando la regla de expresión quede unificada, porque no documenta un comportamiento vigente.
- `justify-content: flex-end` y `background-color: #fff` dentro de `footer` (líneas 418 y 422).

En el frente, el bloque `english_dialogs` está comentado (líneas 22–28). El reverso sí muestra ese campo. El CSS de la expresión sigue vivo por el reverso.

En el reverso hay tres restos comentados: el span directo `{{spanish_dialogues}}`, un `<p class="sentenceTranslation">` (clase que tampoco existe en el CSS) y `{{FrontSide}}`. `sentenceTranslation` se puede dejar comentado o sacar en una pasada de HTML; no tiene estilo que limpiar.

### Restos de prueba visibles

- `footer span { background-color: crimson; }` pinta temporada y título de episodio. Está bajo el comentario `Testing`.
- `.media-card__figure { background-color: rgb(63, 63, 160); }` pinta un marco morado alrededor del video. El contenedor del video es más estrecho (`width: 90%`, `max-width: 560px`) que el figure (`width: 100%`, `max-width: 900px`), así que el color puede verse como banda.

Ninguno de los dos está comentado. Los dos se ven. Confirmar con la tarjeta a la vista si son intencionales. Si no lo son, comentarlos (no borrarlos) y revisar el frente: el carmesí solo está en el frente; el morado está en las dos caras.

### Pasos de retirada

1. Añadir encima de cada regla candidata un comentario con la fecha y el motivo (`/* candidato a retirar: .meaning no está en el HTML */`).
2. Comentar la declaración, no el bloque entero cuando el bloque mezcla propiedades vivas y muertas (el grupo de la expresión, la primera regla de notas, el figure de la imagen).
3. Abrir una nota de prueba en Anki Desktop: frente con video, reverso con inglés, traducción, notas y sin notas. Repetir en modo oscuro. Repetir por debajo de 768px, que es el único breakpoint de la hoja.
4. Repetir el mismo recorrido en AnkiMobile. El visor de iOS no calcula `aspect-ratio` ni el desenfoque del canvas igual que el Chromium de escritorio en versiones viejas.
5. Borrar lo comentado solo cuando ese recorrido no muestre cambios, o cuando el cambio sea el que se buscaba (quitar el carmesí, por ejemplo).

---

## 6. Observaciones de HTML y JavaScript

Sin cambios propuestos sobre el comportamiento. Lo que sigue es para revisarlo antes de una refactorización.

### El pie no es el mismo componente en las dos caras

Frente:

```html
<div class="media-card__footer"><!-- botón --></div>
<footer>
  <span>{{season}}</span>
  <span>{{episode_title}}</span>
</footer>
```

Reverso:

```html
<footer class="media-card__footer"><!-- botón --></footer>
```

El frente muestra temporada y título; el reverso no. El botón del frente no está dentro de un `<footer>`, así que no recibe el flex del bloque `Testing`. El botón del reverso sí está dentro. El aspecto se sostiene por el `margin: auto` del botón, no por una clase compartida con CSS.

### Atributos que repiten al CSS

- `width="100%"` en el `<video>` de las dos caras. La regla compartida ya pone `width: 100%` y `height: 100%` con `position: absolute`.
- `width="70%"` y `height="70%"` en los SVG. La regla `svg.icon` repite `width: 70%` y `height: 70%`.
- `fill="currentColor"` y `stroke="currentColor"` en el SVG de play. El CSS también fija `fill` y `stroke` a `currentColor`. El SVG de pausa no lleva `stroke` en el HTML; el CSS se lo añade igual porque el selector es `svg.icon`.

Son redundancias de presentación. Quitarlas no cambia la lógica. Hacerlo junto con el renombre BEM de los iconos, para no tocar el SVG dos veces.

### `preload` distinto

El frente usa `preload="metadata"`. El reverso usa `preload="none"`. En el frente el script llama a `play()` al montar la tarjeta, así que el video arranca solo. En el reverso no hay `play()` inicial: el video espera al click, y `preload="none"` evita descargar hasta entonces. La diferencia encaja con ese comportamiento. Unificar el atributo sin unificar la política de autoplay cambiaría el gasto de red del reverso o la disponibilidad del frente.

### Dos scripts casi iguales, con diferencias que sí se notan

| | Frente (`setupVideoPlayer`) | Reverso (`setupReverseCard`) |
| --- | --- | --- |
| Arranque si el documento ya cargó | llama al setup al momento | `setTimeout(setupReverseCard, 0)` |
| Autoplay | `video.play()` al final, `muted = false` | no reproduce solo |
| Clase `--ready` | la quita y la vuelve a poner en `loadeddata` | solo la añade |
| Botón | `updateVideoBottomButtonState` | `updateVideoUI` (hace lo mismo, otro nombre) |
| `loadeddata` | quita el listener a mano | `{ once: true }` |
| Canvas nulo | `getContext` se llama antes del `if (!canvas)` | primero comprueba `canvas`, luego pide el contexto |

El `setTimeout(0)` del reverso encaja con la forma en que Anki inyecta el HTML del dorso cuando el documento ya está listo. El frente se monta con el documento. Igualar las dos llamadas de arranque puede dejar el reverso sin listeners.

En el frente, si `getElementById('ambient-canvas')` devolviera `null`, `canvas.getContext` lanzaría antes del `return`. Con la plantilla actual el canvas y el video están en el mismo `{{#video}}`, y `initializeAmbientMode` solo se llama cuando el video existe, así que el canvas existe también. El orden del reverso es el más seguro si alguna vez esos nodos se separan.

`media-card__canvas--active` se añade en el evento `play` y no se quita en `pause` ni en `ended`. Al pausar, `drawGlow` pinta un último frame y cancela el `requestAnimationFrame`, pero la animación CSS `ambient-breathing` sigue porque la clase sigue en el canvas. Si el resplandor debe apagarse al pausar, haría falta un listener simétrico que quite `--active`. Si debe quedarse, el comportamiento actual es el deseado: documentarlo en el script para que la siguiente pasada no lo "corrija".

`play().catch(() => {})` traga el rechazo. En AnkiMobile y en escritorio con política de autoplay estricta, el frente puede quedarse en pausa sin dejar rastro. Un comentario o un `console` condicional ayudaría a diagnosticar esa pausa. No cambia la lógica de reproducción.

Los nombres `var` y `const` conviven en los dos scripts (`var currentVideo` junto a `const isPaused`). Es estilo, no un fallo.

### Duplicación y `{{FrontSide}}`

Anki comparte el CSS de la nota entre las dos caras. No comparte el JavaScript, salvo copiándolo o insertando el frente con `{{FrontSide}}`. Por eso el reproductor está duplicado. La duplicación es razonable mientras las dos caras se rendericen por separado.

Activar `{{FrontSide}}` ejecutaría los dos scripts sobre un solo documento (ver apartado 2). Además el frente auto-reproduce y el reverso no: en una tarjeta compuesta los dos setups competirían por el mismo video, o por el primero de los dos si los IDs siguen duplicados.

### Contraste en modo claro y modo oscuro

- Expresión, modo claro: texto blanco sobre `rgba(0, 0, 0, 0.85)`. Legible.
- Expresión, modo oscuro: `#f3f3f3` sobre fondo transparente. Legible solo si `.card` es oscuro. Hoy `.card` sigue en `#fcfcfc` (apartado 4).
- Traducción, modo claro: color heredado `#1f1f1f` sobre `rgba(0, 0, 0, 0.6)`. El velo oscurece el fondo y el texto sigue siendo oscuro.
- Traducción, modo oscuro: `#999999` sobre transparente, pensado para un fondo `#131313` que la tarjeta no está aplicando.
- Notas, modo claro `#4b4e4f` sobre `#fcfcfc`: correcto. Modo oscuro `#777878`: correcto sobre fondo claro y justo sobre fondo oscuro. Depende de qué fondo gane.

Conviene decidir el fondo de `.card` en modo oscuro antes de retocar estos colores. Si no, se ajustará el texto a un fondo que luego va a cambiar.

### Fuentes y el almacén de medios de Anki

Los cuatro `@font-face` de Notas Font apuntan a `_hvn_medium.otf`, `_hvn_medium_italic.otf`, `_hvn_bold.otf` y `_hvn_bold_italic.otf`. El prefijo `_` hace que Comprobar medios de Anki ignore esos archivos y no los proponga como medios sin usar.

Roboto apunta a `Roboto-Regular.ttf` y `Roboto-Bold.ttf`, sin ese prefijo. Comprobar medios puede marcarlos como no usados, porque esa herramienta mira los campos de las notas y no siempre las `url()` del CSS. Borrar "medios no usados" en ese estado elimina la fuente de la colección y la tarjeta cae en Helvetica o Lato.

Cuando se renombre, el `url()` y el archivo tienen que cambiar juntos (`_Roboto-Regular.ttf`, `_Roboto-Bold.ttf`). Es un cambio de CSS y de colección, no solo de hoja de estilos.

`format('truetype')` está en Roboto y no en los `.otf`. No impide la carga. Se puede homogeneizar en una pasada de fuentes, después de proteger los nombres.

### Campo de traducción

El reverso muestra `{{hint:spanish_dialogues}}` dentro de `.media-card__meaning-text`. El span con `{{spanish_dialogues}}` directo está comentado justo encima. `hint:` es comportamiento de Anki (mostrar al pulsar), no un problema de maquetación. El `<hr class="media-card__divider">` está fuera del párrafo y dentro del condicional, así que la línea solo aparece cuando hay traducción. Coherente.

El `<div class="media-card__audio" hidden>` no tiene campo ni `<audio>` dentro. Si el audio de la nota lo inserta Anki por otro medio (reproducción automática del campo), este nodo no participa.

---

## Orden de refactor sugerido

Cada paso se valida en Anki antes del siguiente. Comentar antes de borrar.

1. **Comentarios y mapa de la hoja.** Unificar delimitadores, subir `@font-face`, juntar las reglas partidas de expresión y de notas sin cambiar valores ganadores. Objetivo: poder leer la cascada. El aspecto debe permanecer igual.
2. **Reset de `box-sizing`.** Una sola estrategia. Quitar repeticiones. Medir video, botón y notas.
3. **Variables, sin el carmesí ni el morado.** Primero tokens de fondo y texto de `body` / `.card`, resolviendo el modo oscuro de `.card` con la tarjeta delante. Después botón, divisor y notas.
4. **BEM de iconos y selector del divisor.** HTML y CSS de las dos caras en el mismo cambio. No tocar todavía los IDs.
5. **IDs.** Quitar `myCard`. Pasar el script a `querySelector` con las clases existentes. Probar play, pausa, fin, click en video y click en botón. Después borrar los IDs.
6. **Bloque `Testing` y pie.** Decidir la estructura única de `media-card__footer`, comentar `crimson` y el selector de etiqueta `footer`, y sustituirlo por la clase. Revisar que el botón del reverso siga centrado.
7. **Figure de notas e imagen.** Decidir si habrá campo de imagen. Si no, comentar el CSS de `img` y el `flex-basis` de 160px y comprobar que las notas ocupan el ancho esperado en escritorio y por debajo de 768px.
8. **Fuentes Roboto con prefijo `_`.** Renombrar archivos en la colección y las `url()` a la vez. Pasar Comprobar medios y abrir una tarjeta para confirmar que Roboto sigue cargada.

### Qué no tocar hasta haberlo visto en Anki Desktop y AnkiMobile

- La lógica de `play`, `pause`, `drawGlow` y el `setTimeout(0)` del reverso.
- `preload`, el autoplay del frente y la ausencia de autoplay en el reverso.
- La clase `media-card__canvas--active` en pausa, hasta decidir si el resplandor debe quedarse.
- `{{FrontSide}}`, que debe seguir comentado.
- `font-size: initial` y `flex: initial` del figure.
- El `!important` del botón, hasta leer el estilo computado en el visor.
- Reactivar `body.nightMode .card` copiando el `!important` antiguo. Primero observar qué fondo gana hoy; después poner el token de fondo sin `!important` si la especificidad de esta hoja basta.
