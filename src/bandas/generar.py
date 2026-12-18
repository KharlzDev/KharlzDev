#!/usr/bin/env python3
"""Genera assets/bandas.svg: el emblema de tres bandas moradas que va delante de cada título de sección
(prefijo de ids: bd-).

Uso:  python3 src/bandas/generar.py        (o python3 src/generar_todo.py para regenerarlo todo)

En el README se pone dentro del título, así el título sigue siendo un encabezado de verdad:
    ## <img src="./assets/bandas.svg" width="30" alt=""> &nbsp;Sobre mí

Animación (solo CSS): cada 6 s un destello recorre las bandas; con «reducir movimiento» quedan quietas.
"""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas'))
from bandas import ALTO, ANCHO_GRUPO, bandas  # noqa: E402
from comun import guardar  # noqa: E402

PAD = .25
W = round(ANCHO_GRUPO + 2 * PAD, 2)   # 30
H = ALTO                              # 16
TRAMOS = bandas(PAD, 0)

css = ('.bd-sh{animation:bd-sh 6s cubic-bezier(.45,0,.55,1) 1.4s infinite}'
       f'@keyframes bd-sh{{0%{{transform:translateX(0)}}22%,100%{{transform:translateX({round(W + 22)}px)}}}}'
       '@media (prefers-reduced-motion:reduce){.bd-sh{animation:none}}')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:g}" height="{H:g}" viewBox="0 0 {W:g} {H:g}" role="img" '
       f'aria-label="Bandas moradas">'
       f'<title>Bandas moradas</title>'
       f'<defs><style>{css}</style>'
       f'<clipPath id="bd-c"><path d="{"".join(d for d, _c in TRAMOS)}"/></clipPath>'
       f'<linearGradient id="bd-s" x1="0" x2="1" y1="0" y2="0"><stop stop-color="#fff" stop-opacity="0"/>'
       f'<stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
       f'</linearGradient></defs>'
       + ''.join(f'<path d="{d}" fill="{c}"/>' for d, c in TRAMOS) +
       f'<g clip-path="url(#bd-c)"><g transform="skewX(-27)"><rect class="bd-sh" x="-12" width="9" height="{H:g}" '
       f'fill="url(#bd-s)"/></g></g>'
       f'</svg>\n')

ruta = guardar('bandas.svg', svg)
print(f'{ruta}: {len(svg.encode()) / 1024:.1f} KB · {W:g}×{H:g}')
