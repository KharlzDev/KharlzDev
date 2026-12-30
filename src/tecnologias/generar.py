#!/usr/bin/env python3
"""Genera assets/tecnologias.svg: el stack tecnológico, una fila por área (prefijo de ids: tk-).

Uso:  python3 src/tecnologias/generar.py   (o python3 src/generar_todo.py para regenerarlo todo)

Textos: la lista FILAS (título del área, descripción de una o dos líneas y sus tecnologías). La lista de
tecnologías es la del perfil: no la cambies sin que el dueño lo pida. Los logos están en logos.py.
Si cambias algo, actualiza también el texto alternativo (alt) de la imagen en el README.md.

Cada fila: a la izquierda un icono de línea animado (servidor, navegador, base de datos, mando), el área y su
descripción; a la derecha las tecnologías como fichas con su logo. El borde de las fichas «respira» en
diagonal y los logos flotan un poco; con «reducir movimiento» todo queda quieto.
"""
import os, sys
from html import escape

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'herramientas'))
sys.path.insert(0, AQUI)
from comun import guardar  # noqa: E402
from textblock import layout  # noqa: E402
from logos import LOGOS  # noqa: E402

FILAS = [
    dict(k='srv', titulo='Backend y sistemas',
         desc='Servicios, APIs y programas de alto rendimiento.',
         techs=['C++', 'C#', 'Java', 'Rust', 'Python']),
    dict(k='web', titulo='Web',
         desc='Interfaces y aplicaciones web, del diseño a la puesta en marcha.',
         techs=['TypeScript', 'JavaScript', 'HTML', 'CSS']),
    dict(k='db', titulo='Datos y automatización',
         desc='Modelado de datos, consultas y automatización de tareas.',
         techs=['SQL', 'SurrealDB', 'Shell']),
    dict(k='juego', titulo='Videojuegos',
         desc='Juegos en 2D: mecánicas, animación y cooperativo en red.',
         techs=['Godot', 'GDScript']),
]

# ---------------------------------------------------------------- geometry
W = 960
PADY = 10                 # space above the first row and below the last
ROW_H = 112
H = 2 * PADY + ROW_H * len(FILAS)
X0, X1 = 28, W - 28       # content edges
WELL = 56                 # icon well
TX = X0 + WELL + 20       # text column
DESC_WRAP = 232
CX0 = 356                 # first chip
CGAP = 12
COLS = 4                  # chips per row; a row with more makes its own narrower
CH = 52
LOGO = 24                 # drawn logo size (the logos are 30 px boxes)

# palette (same as the other cards)
VOID, INK, LINE, LINE2 = '#05030a', '#0b0714', '#2a1a45', '#3b2566'
V600, P500, P400, P300 = '#7c3aed', '#a855f7', '#c084fc', '#d8b4fe'
LILAC, MUTED, FUCH = '#f3e8ff', '#a99bc4', '#e879f9'


def n(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


# ---------------------------------------------------------------- text (outlined glyphs)
lines = []
for i, f in enumerate(FILAS):
    lines.append({'id': f't{i}', 'text': f['titulo'], 'style': 't', 'x': 0, 'y': 0})
    lines.append({'id': f'd{i}', 'text': f['desc'], 'style': 'd', 'x': 0, 'y': 0, 'wrap': DESC_WRAP, 'leading': 20})
    for j, t in enumerate(f['techs']):
        lines.append({'id': f'c{i}_{j}', 'text': t, 'style': 'c', 'x': 0, 'y': 0})
tb = layout({'prefix': 'tk', 'fonts': {
    't': {'font': 'sans', 'weight': 600, 'opsz': 20, 'size': 19},
    'd': {'font': 'sans', 'weight': 400, 'opsz': 16, 'size': 14.5},
    'c': {'font': 'sans', 'weight': 600, 'opsz': 16, 'size': 15}}, 'lines': lines})
if tb['missing']:
    sys.exit(f'La fuente no tiene estos caracteres: {" ".join(tb["missing"])}. Cámbialos en el texto.')
TL = tb['lines']


def uses(key, dx, dy, row=None):
    rows = TL[key] if row is None else [TL[key][row]]
    out = ''
    for r in rows:
        out += f'<g transform="translate({n(dx)} {n(dy)})">{r["svg"]}</g>'   # rows already carry their own y
    return out


# ---------------------------------------------------------------- icons (32 x 32 box, stroke 2)
ICONS = {
    'srv': ('<rect x="4.5" y="5" width="23" height="9.5" rx="2.5"/><rect x="4.5" y="17.5" width="23" height="9.5" rx="2.5"/>'
            '<path d="M15 9.75H23M15 22.25H23" stroke-opacity=".55"/>'
            '<circle class="tk-led" cx="9.5" cy="9.75" r="1.5" fill="#f3e8ff" stroke="none"/>'
            '<circle class="tk-led tk-led2" cx="9.5" cy="22.25" r="1.5" fill="#f3e8ff" stroke="none"/>'),
    'web': ('<rect x="3.5" y="5.5" width="25" height="21" rx="3.5"/><path d="M3.5 11H28.5"/>'
            '<g fill="#c084fc" stroke="none"><circle cx="7.3" cy="8.25" r="1.05"/><circle cx="10.6" cy="8.25" r="1.05"/>'
            '<circle cx="13.9" cy="8.25" r="1.05"/></g>'
            '<path d="M12.2 15L9.4 18.6L12.2 22.2M19.8 15L22.6 18.6L19.8 22.2"/>'
            '<path class="tk-slash" d="M17.4 14.4L14.6 22.8" stroke="#f3e8ff"/>'),
    'db': ('<ellipse cx="16" cy="7.6" rx="10" ry="3.6"/>'
           '<path d="M6 7.6V24.4a10 3.6 0 0 0 20 0V7.6"/>'
           '<path d="M6 13.2a10 3.6 0 0 0 20 0M6 18.8a10 3.6 0 0 0 20 0" stroke-opacity=".7"/>'
           '<path class="tk-scan" d="M6 13.2a10 3.6 0 0 0 20 0" stroke="#f3e8ff"/>'),
    'juego': ('<path d="M10.5 9.5H21.5C26.2 9.5 28.6 13.6 29 20.2C29.2 24.6 25.2 25.6 22.8 22.6L20.6 19.8H11.4L9.2 22.6'
              'C6.8 25.6 2.8 24.6 3 20.2C3.4 13.6 5.8 9.5 10.5 9.5Z"/>'
              '<path d="M10.8 12.4V17.2M8.4 14.8H13.2" stroke-opacity=".75"/>'
              '<circle class="tk-led" cx="19.4" cy="16.2" r="1.4" fill="#f3e8ff" stroke="none"/>'
              '<circle class="tk-led tk-led2" cx="22.8" cy="13.2" r="1.4" fill="#f3e8ff" stroke="none"/>'),
}

# ---------------------------------------------------------------- rows
body = []
chip_k = 0
for i, f in enumerate(FILAS):
    y0 = PADY + i * ROW_H
    cy = y0 + ROW_H / 2
    if i:
        body.append(f'<rect x="{X0}" y="{n(y0)}" width="{X1 - X0}" height="1" fill="url(#tk-sep)"/>')
    # icon well
    wy = cy - WELL / 2
    body.append(f'<rect x="{X0}" y="{n(wy)}" width="{WELL}" height="{WELL}" rx="14" fill="#120a20" stroke="{LINE2}"/>'
                f'<rect x="{X0 + 1}" y="{n(wy + 1)}" width="{WELL - 2}" height="{WELL - 2}" rx="13" fill="url(#tk-wellg)"/>'
                f'<g transform="translate({n(X0 + (WELL - 30) / 2)} {n(wy + (WELL - 30) / 2)}) scale({n(30 / 32)})" '
                f'fill="none" stroke="{P400}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
                f'{ICONS[f["k"]]}</g>')
    # title + description, centred as one block on the row
    nd = len(TL[f'd{i}'])
    if nd > 2:
        sys.exit(f'La descripción de «{f["titulo"]}» ocupa {nd} líneas (máximo 2): acórtala.')
    block = 14 + 24 + 20 * (nd - 1)          # cap height of the title + gap + extra description lines
    tby = cy - block / 2 + 14
    body.append(f'<g fill="{LILAC}">{uses(f"t{i}", TX, tby)}</g>')
    body.append(f'<g fill="{MUTED}">{uses(f"d{i}", TX, tby + 24)}</g>')
    # chips
    cols = max(COLS, len(f['techs']))
    CW = (X1 - CX0 - (cols - 1) * CGAP) / cols
    for j, t in enumerate(f['techs']):
        x = CX0 + j * (CW + CGAP)
        y = cy - CH / 2
        k = chip_k; chip_k += 1
        dl = -(i * 0.55 + j * 0.35)         # diagonal wave: down the rows and across the chips
        body.append(
            f'<g transform="translate({n(x)} {n(y)})">'
            f'<rect width="{n(CW)}" height="{CH}" rx="11" fill="#120a20" stroke="{LINE2}"/>'
            f'<rect class="tk-rim" style="animation-delay:{n(dl)}s" x="1" y="1" width="{n(CW - 2)}" height="{CH - 2}" rx="10" fill="none" stroke="#a78bfa"/>'
            f'<g transform="translate(12 {n((CH - LOGO) / 2)})"><g class="tk-lift" style="animation-delay:{n(dl)}s">'
            f'<g transform="scale({n(LOGO / 30)})">{LOGOS[t]}</g></g></g>'
            f'<g fill="{LILAC}">{uses(f"c{i}_{j}", 12 + LOGO + 10, CH / 2 + 5.6)}</g>'
            f'</g>')
        right = 12 + LOGO + 10 + TL[f'c{i}_{j}'][0]['width']
        if right > CW - 6:
            sys.exit(f'«{t}» no cabe en su ficha ({right:.0f} de {CW - 6:.0f} px): reduce el tamaño de letra «c».')

css = (
    '.tk-rim{opacity:.12;animation:tk-rim 3.8s ease-in-out infinite}'
    '@keyframes tk-rim{0%,100%{opacity:.12}50%{opacity:.85}}'
    '.tk-lift{animation:tk-lift 3.8s ease-in-out infinite}'
    '@keyframes tk-lift{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}'
    '.tk-led{animation:tk-led 2.4s steps(1,end) infinite}.tk-led2{animation-delay:-1.1s}'
    '@keyframes tk-led{0%,64%{opacity:1}65%,78%{opacity:.25}79%,100%{opacity:1}}'
    '.tk-steam{animation:tk-steam 2.6s ease-in-out infinite}.tk-steam2{animation-delay:-1.3s}'
    '@keyframes tk-steam{0%,100%{opacity:.4;transform:translateY(1px)}50%{opacity:1;transform:translateY(-1px)}}'
    '.tk-slash{animation:tk-fade 3.2s ease-in-out infinite}'
    '@keyframes tk-fade{0%,100%{opacity:.35}50%{opacity:1}}'
    '.tk-scan{stroke-dasharray:6 40;animation:tk-scan 2.8s linear infinite}'
    '@keyframes tk-scan{from{stroke-dashoffset:46}to{stroke-dashoffset:0}}'
    '@media (prefers-reduced-motion:reduce){.tk-rim,.tk-lift,.tk-led,.tk-slash,.tk-scan,.tk-steam{animation:none}'
    '.tk-rim{opacity:.35}.tk-scan{stroke-dasharray:none;opacity:.6}}'
)

defs = (
    f'<style>{css}</style>'
    f'<linearGradient id="tk-bg" x2="1" y2="1"><stop stop-color="#140b25"/><stop offset=".55" stop-color="{INK}"/>'
    f'<stop offset="1" stop-color="{VOID}"/></linearGradient>'
    f'<radialGradient id="tk-glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(90 60) scale(420 260)">'
    f'<stop stop-color="{V600}" stop-opacity=".28"/><stop offset="1" stop-color="{V600}" stop-opacity="0"/></radialGradient>'
    f'<radialGradient id="tk-glow2" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(900 {H - 20}) scale(380 220)">'
    f'<stop stop-color="{P500}" stop-opacity=".16"/><stop offset="1" stop-color="{P500}" stop-opacity="0"/></radialGradient>'
    f'<linearGradient id="tk-sep" x1="0" x2="1"><stop stop-color="{LINE}" stop-opacity="0"/><stop offset=".2" stop-color="{LINE}"/>'
    f'<stop offset=".5" stop-color="#4a2a80"/><stop offset=".8" stop-color="{LINE}"/><stop offset="1" stop-color="{LINE}" stop-opacity="0"/></linearGradient>'
    f'<linearGradient id="tk-wellg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{V600}" stop-opacity=".18"/>'
    f'<stop offset="1" stop-color="{V600}" stop-opacity="0"/></linearGradient>'
    f'<linearGradient id="tk-top" x1="0" x2="1"><stop stop-color="{P400}" stop-opacity="0"/><stop offset=".5" stop-color="{P300}" stop-opacity=".45"/>'
    f'<stop offset="1" stop-color="{P400}" stop-opacity="0"/></linearGradient>'
    + tb['defs']
)

aria = 'Stack tecnológico de KharlzDev. ' + ' '.join(
    f'{f["titulo"]}: {f["desc"]} {", ".join(f["techs"][:-1])} y {f["techs"][-1]}.' for f in FILAS)
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    f'aria-label="{escape(aria)}"><title>KharlzDev · Stack tecnológico</title><defs>{defs}</defs>'
    f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#tk-bg)"/>'
    f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#tk-glow)"/>'
    f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#tk-glow2)" stroke="{LINE}"/>'
    f'<rect x="40" y="1" width="{W - 80}" height="1" fill="url(#tk-top)"/>'
    + ''.join(body) + '</svg>'
)
ruta = guardar('tecnologias.svg', svg)
print(f'{ruta}: {len(svg.encode()) / 1024:.1f} KB, {H} px de alto')
