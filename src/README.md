# Generadores de las imágenes del perfil

Las imágenes animadas del README (`assets/*.svg`) salen de estos scripts. Sus textos están convertidos en
trazos (los contornos de las letras) para que se vean igual en cualquier sistema, así que **un texto no se
cambia editando el SVG: se cambia en su generador y se regenera la imagen**.

## Qué hay aquí

| Archivo | Genera | Textos que puedes cambiar |
|---|---|---|
| `header/generar.py` | `assets/header.svg` | `NAME`, `TAGLINE` (título profesional), `MOTTO` (lema de la barra) y `LEMA_C` (su degradado) |
| `bandas/generar.py` | `assets/bandas.svg` | — (emblema de bandas moradas de los títulos de sección) |
| `sobre-mi/generar.py` | `assets/sobre-mi.svg` | `SENT` (las frases de la descripción) |
| `trabajando/generar.py` | `assets/trabajando.svg` | `TILES` (título y descripción de cada casilla) |
| `footer/generar.py` | `assets/footer.svg` | `TITULO` y `LEMA` |
| `generar_todo.py` | todas las anteriores | regenera todo y lo comprueba |
| `vista_previa.html` | — | ábrelo en el navegador para ver las imágenes en tema oscuro y claro |
| `herramientas/` | — | `text2path.py` y `textblock.py` (texto → trazos), `bandas.py` (forma de las bandas), `check_svg.py` (comprobaciones) y `comun.py` (rutas) |

`assets/tecnologias.svg` no tiene generador: usa texto normal y se edita a mano ([ver más abajo](#tecnologías)).

## Títulos de sección

Cada título del README lleva delante el emblema de tres bandas moradas (`///`), dentro del propio encabezado,
así sigue siendo un título de verdad para los lectores de pantalla y para los enlaces:

```markdown
## <img src="./assets/bandas.svg" width="30" alt=""> &nbsp;Sobre mí
```

Las mismas bandas (de `herramientas/bandas.py`) flanquean el título profesional en la cabecera, y brillan
cuando el destello recorre el nombre.

## Requisitos (una sola vez)

- Python 3.8 o posterior.
- fontTools: `pip install fonttools` (en Arch/CachyOS: `sudo pacman -S python-fonttools`).
- Las fuentes Adwaita Sans y Adwaita Mono, del paquete `adwaita-fonts` (las imágenes actuales se hicieron con
  la versión 51.0). En Arch/CachyOS: `sudo pacman -S adwaita-fonts`. Se buscan en `/usr/share/fonts/Adwaita`;
  si están en otra carpeta: `PERFIL_FUENTES=/ruta/a/las/fuentes python3 src/generar_todo.py`.

## Cambiar un texto

1. Cambia la constante en el `generar.py` que toque (tabla de arriba).
2. Regenera y comprueba: `python3 src/generar_todo.py`
3. Abre `src/vista_previa.html` en el navegador para ver el resultado.
4. Actualiza el texto alternativo (`alt`) de esa imagen en el `README.md` principal, para que los lectores de
   pantalla lean lo mismo que se ve.
5. Sube los cambios: `git add -A`, `git commit -m "…"` y `git push`.

Si algo no cabe, el generador se detiene y explica qué acortar: por ejemplo, una descripción de más de dos
líneas, una frase demasiado larga para la terminal o un carácter que la fuente no tiene (como un emoji).

## Tecnologías

`assets/tecnologias.svg` se edita a mano. Cada tecnología es un bloque como este:

```svg
<g transform="translate(228 23)">                                   <!-- posición de la casilla -->
  <rect width="170" height="66" rx="10" fill="#120a20" stroke="#3b2566"/>
  <rect x="1" y="1" width="168" height="64" rx="9" fill="none" stroke="#a78bfa" class="rim r0"/>  <!-- borde que respira -->
  <g transform="translate(12 18)"><g class="lift l0"><g transform="scale(1.25)" fill="#659ad2">
    <path d="…"/>                                                    <!-- logo de 24×24 que flota -->
  </g></g></g>
  <text x="51" y="39" font-weight="600" font-size="18" fill="#f3e8ff">C++</text>
</g>
```

Las columnas están en x = 228, 410, 592 y 774. Las filas están en y = 23 (Backend y sistemas, borde `#a78bfa`),
100 (Web, `#c084fc`) y 177 (Datos y automatización, `#e879f9`). Las clases `l0`…`l10` y `r0`…`r10` desfasan
la animación de cada casilla y están definidas en el `<style>` del principio. Después de editar:
`python3 src/generar_todo.py --solo-comprobar`.

`assets/stack-v3.svg` es el diseño anterior, en azul y turquesa y con las mismas tecnologías. Para volver a
él, cambia `./assets/tecnologias.svg` por `./assets/stack-v3.svg` en el `README.md`.

## Reglas para que GitHub las muestre

GitHub muestra los SVG dentro de `<img>`, así que no pueden llevar JavaScript, enlaces, imágenes ni fuentes
externas. Las animaciones son solo CSS (`@keyframes`, nunca SMIL), y cada imagen tiene un bloque
`@media (prefers-reduced-motion: reduce)` que muestra el estado final quieto a quien tiene activado
«reducir movimiento». Cada imagen usa un prefijo propio en sus ids (`hd-`, `bd-`, `ab-`, `nw-` y `ft-`) para no
chocar con las demás. `generar_todo.py` lo comprueba todo con `herramientas/check_svg.py`.

## Paleta

| Uso | Colores |
|---|---|
| Fondo más oscuro | `#05030a` |
| Paneles | `#0b0714`, `#120a20` |
| Bordes | `#2a1a45`, `#3b2566` |
| Violetas | `#6d28d9`, `#7c3aed` |
| Morados | `#a855f7`, `#c084fc`, `#d8b4fe` |
| Acento fucsia | `#e879f9` |
| Texto | `#f3e8ff` (principal), `#a99bc4` (secundario) |

## La serpiente de contribuciones

La genera `.github/workflows/snake.yml` con [Platane/snk](https://github.com/Platane/snk) dos veces al día
(00:17 y 12:17 UTC) y la publica en la rama `output`; el README la enlaza desde ahí. Sus colores están en ese
archivo (`color_snake` y `color_dots`). Para regenerarla al momento: pestaña **Actions** →
«Serpiente de contribuciones» → **Run workflow**.

## Créditos

Los textos usan los contornos de Adwaita Sans (basada en Inter) y Adwaita Mono (basada en Iosevka), ambas con
licencia SIL Open Font License 1.1.
