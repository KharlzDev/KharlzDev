#!/usr/bin/env python3
"""Genera assets/trabajando.svg: la tarjeta «En qué estoy trabajando» (prefijo de ids: nw-).

Uso:  python3 src/trabajando/generar.py    (o python3 src/generar_todo.py para regenerarlo todo)

Textos: la lista TILES (título y descripción de cada una de las 4 casillas; las descripciones se reparten en
dos líneas según WRAP, en el mismo orden). Si los cambias, actualiza también el texto alternativo (alt) de la imagen en el
README.md. Cada casilla tiene su icono animado (k = ia, api, web, sql) y una etiqueta «EN CURSO».
"""
import os, sys
from html import escape

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas'))
from comun import guardar  # noqa: E402
from textblock import layout  # noqa: E402

# ---------------------------------------------------------------- geometry
W = 960
PAD = 20            # panel inner padding
GAP = 16            # gap between tiles
TW = (W - 2 * PAD - GAP) // 2   # 452
TH = 124            # tile height
H = PAD + TH + GAP + TH + PAD   # 304

WELL = 60           # icon well size
WX = 22             # well x inside tile
WY = (TH - WELL) / 2
TX = WX + WELL + 20  # text column x inside tile
ISZ = 36            # drawn icon size (designed on a 32 grid)
ISW = 2.1           # effective icon stroke width, shared by every icon
TB_TITLE = 44       # title baseline (tile-local)
DESC_GAP = 27       # title baseline -> first description baseline
LEAD = 23           # description leading

TILES = [
    dict(k='ia', title='Proyectos con IA',
         desc='Dando vida a ideas propias con IA: asistentes, agentes y automatizaciones.'),
    dict(k='api', title='Backend y APIs',
         desc='Diseñando APIs sólidas que conectan datos, servicios y modelos de IA.'),
    dict(k='web', title='Aplicaciones web',
         desc='Creando interfaces rápidas y cuidadas, desde el diseño hasta el despliegue.'),
    dict(k='sql', title='Datos con SQL',
         desc='Modelando datos y escribiendo consultas: los cimientos de todo lo que construyo.'),
]
POS = [(PAD, PAD), (PAD + TW + GAP, PAD), (PAD, PAD + TH + GAP), (PAD + TW + GAP, PAD + TH + GAP)]
# rim "breathing" travels clockwise: TL -> TR -> BR -> BL (period RIM_T)
RIM_T = 8.0
# POS order is TL, TR, BL, BR -> peaks TL 4 s, TR 6 s, BR 8 s, BL 10 s (clockwise loop)
RIM_DELAY = [0.0, -6.0, -2.0, -4.0]

# per-tile wrap widths, chosen for balanced two-line rags (checked against the renders)
WRAP = [300, 284, 295, 319]

PILL_H = 24
PILL_FS = 12
PILL_TRACK = 1.5
PILL_TEXT_W = 8 * PILL_FS * 0.6 + 7 * PILL_TRACK   # "EN CURSO" in mono
PILL_PADL, PILL_DOT_R, PILL_DOT_GAP, PILL_PADR = 11, 3.2, 8, 11
PILL_W = PILL_PADL + 2 * PILL_DOT_R + PILL_DOT_GAP + PILL_TEXT_W + PILL_PADR
PILL_X = TW - 20 - PILL_W
PILL_CY = TB_TITLE - 15.28 / 2          # optical middle of the title caps
PILL_Y = PILL_CY - PILL_H / 2
MONO_CAP = 8.82


def textblock():
    lines = []
    for i, t in enumerate(TILES):
        lines.append({'id': f't{i}', 'text': t['title'], 'style': 't', 'x': TX, 'y': TB_TITLE})
        lines.append({'id': f'd{i}', 'text': t['desc'], 'style': 'd', 'x': TX, 'y': TB_TITLE + DESC_GAP,
                      'wrap': WRAP[i], 'leading': LEAD})
    tx = PILL_PADL + 2 * PILL_DOT_R + PILL_DOT_GAP
    lines.append({'id': 'pill', 'text': 'EN CURSO', 'style': 'm', 'x': tx,
                  'y': round(PILL_H / 2 + MONO_CAP / 2, 2), 'tracking': PILL_TRACK})
    spec = {'prefix': 'nw', 'fonts': {
        't': {'font': 'sans', 'weight': 600, 'opsz': 20, 'size': 21},
        'd': {'font': 'sans', 'weight': 400, 'opsz': 16, 'size': 16},
        'm': {'font': 'mono', 'weight': 700, 'size': PILL_FS}},
        'lines': lines}
    res = layout(spec)
    if res['missing']:
        raise SystemExit(f'La fuente no tiene estos caracteres: {" ".join(res["missing"])}. Cámbialos en el texto.')
    return res


# ---------------------------------------------------------------- icons (32 x 32 box, stroke 2)
def icon_api():
    # { ∿ } : braces with a heartbeat-like data pulse; a bright packet runs along it
    lb = ('M11.5 4.5C8.6 4.5 7.8 5.8 7.8 8.4V12.3C7.8 14.6 6.9 16 4.6 16'
          'C6.9 16 7.8 17.4 7.8 19.7V23.6C7.8 26.2 8.6 27.5 11.5 27.5')
    rb = ('M20.5 4.5C23.4 4.5 24.2 5.8 24.2 8.4V12.3C24.2 14.6 25.1 16 27.4 16'
          'C25.1 16 24.2 17.4 24.2 19.7V23.6C24.2 26.2 23.4 27.5 20.5 27.5')
    pulse = 'M10.8 16H13.2L14.6 12.2L17.4 19.8L18.8 16H21.2'   # length ~21
    return (f'<path d="{lb}"/><path d="{rb}"/>'
            f'<path d="{pulse}" stroke-opacity=".5"/>'
            f'<path class="nw-pulse" d="{pulse}" stroke="#f3e8ff" stroke-dasharray="6 40"/>')


def icon_web():
    return ('<rect x="3.5" y="5.5" width="25" height="21" rx="3.5"/>'
            '<path d="M3.5 11H28.5"/>'
            '<g fill="#c084fc" stroke="none"><circle cx="7.3" cy="8.25" r="1.05"/>'
            '<circle cx="10.6" cy="8.25" r="1.05"/><circle cx="13.9" cy="8.25" r="1.05"/></g>'
            '<path d="M9 17.5H23" stroke-opacity=".28"/>'
            '<path class="nw-load" d="M9 17.5H23" stroke="url(#nw-barg)" stroke-dasharray="14 40"/>'
            '<path d="M9 22H16.5" stroke-opacity=".45"/>')


def icon_sql():
    arc = 'a10 3.6 0 0 0 20 0'
    return ('<ellipse cx="16" cy="7.6" rx="10" ry="3.6"/>'
            f'<path d="M6 7.6V24.4{arc}V7.6"/>'
            f'<path d="M6 13.2{arc}" stroke-opacity=".7"/><path d="M6 18.8{arc}" stroke-opacity=".7"/>'
            '<g stroke="#f3e8ff">'
            '<ellipse class="nw-ring" cx="16" cy="7.6" rx="10" ry="3.6"/>'
            f'<path class="nw-ring nw-r1" d="M6 13.2{arc}"/>'
            f'<path class="nw-ring nw-r2" d="M6 18.8{arc}"/>'
            f'<path class="nw-ring nw-r3" d="M6 24.4{arc}"/></g>')


def _n(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def _spark(cx, cy, r, k=.2):
    # 4-point sparkle (the same shape as the sparkles of the header and the footer)
    q = r * k
    pts = [(cx, cy - r), (cx + q, cy - q), (cx + r, cy), (cx + q, cy + q), (cx, cy + r), (cx - q, cy + q),
           (cx - r, cy), (cx - q, cy - q)]
    d = f'M{_n(pts[0][0])} {_n(pts[0][1])}'
    for i in range(1, 8, 2):
        (qx, qy), (ex, ey) = pts[i], pts[(i + 1) % 8]
        d += f'Q{_n(qx)} {_n(qy)} {_n(ex)} {_n(ey)}'
    return d + 'Z'


def icon_ia():
    # ✦ sparkles, today's usual symbol for AI: a big outlined sparkle that breathes, a bright dash that keeps
    # circling its edge ("thinking") and two small sparkles that twinkle in turn
    big = _spark(13.5, 17.5, 11)
    return (f'<g class="nw-breathe"><path d="{big}" fill="#a855f7" fill-opacity=".14"/>'
            f'<path class="nw-orbit" pathLength="1" d="{big}" stroke="#f3e8ff"/></g>'
            f'<path class="nw-spark" d="{_spark(25.5, 6.5, 4.4, .16)}" fill="#e879f9" stroke="none"/>'
            f'<path class="nw-spark nw-tw2" d="{_spark(27, 23.5, 2.7, .16)}" fill="#d8b4fe" stroke="none"/>')


ICONS = {'ia': icon_ia, 'api': icon_api, 'web': icon_web, 'sql': icon_sql}

CSS = f"""
.nw-rim{{animation:nw-rim {RIM_T}s ease-in-out infinite}}
.nw-halo{{animation:nw-halo {RIM_T}s ease-in-out infinite}}
{''.join(f'.nw-s{i}{{animation-delay:{d}s}}' for i, d in enumerate(RIM_DELAY))}
@keyframes nw-rim{{0%,100%{{opacity:.12}}50%{{opacity:.9}}}}
@keyframes nw-halo{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
.nw-pulse{{stroke-dashoffset:7;animation:nw-pulse 3s ease-in-out infinite}}
@keyframes nw-pulse{{0%{{stroke-dashoffset:7}}60%,100%{{stroke-dashoffset:-22}}}}
.nw-load{{stroke-dashoffset:5;animation:nw-load 4.4s ease-in-out infinite}}
@keyframes nw-load{{0%{{stroke-dashoffset:14.5;opacity:1}}70%{{stroke-dashoffset:0;opacity:1}}88%,100%{{stroke-dashoffset:0;opacity:0}}}}
.nw-ring{{opacity:0;animation:nw-ring 3.6s ease-in-out infinite}}
.nw-r1{{animation-delay:.35s}}.nw-r2{{animation-delay:.7s}}.nw-r3{{animation-delay:1.05s}}
@keyframes nw-ring{{0%,24%,100%{{opacity:0}}9%{{opacity:.9}}}}
.nw-breathe{{transform-box:fill-box;transform-origin:center;animation:nw-breathe 4.2s ease-in-out infinite}}
@keyframes nw-breathe{{0%,100%{{transform:scale(.93)}}50%{{transform:scale(1)}}}}
.nw-orbit{{stroke-dasharray:.16 .84;animation:nw-orbit 3.4s linear infinite}}
@keyframes nw-orbit{{to{{stroke-dashoffset:-1}}}}
.nw-spark{{transform-box:fill-box;transform-origin:center;animation:nw-spark 4s ease-in-out infinite}}
.nw-tw2{{animation-delay:-2s}}
@keyframes nw-spark{{0%,100%{{opacity:.25;transform:scale(.55)}}50%{{opacity:1;transform:scale(1)}}}}
.nw-ping{{transform-box:fill-box;transform-origin:center;opacity:0;animation:nw-ping 3.2s ease-out infinite}}
@keyframes nw-ping{{0%{{opacity:.6;transform:scale(1)}}70%,100%{{opacity:0;transform:scale(2.7)}}}}
@media (prefers-reduced-motion:reduce){{
.nw-rim,.nw-halo,.nw-pulse,.nw-load,.nw-ring,.nw-breathe,.nw-orbit,.nw-spark,.nw-ping{{animation:none}}
.nw-rim{{opacity:.5}}.nw-halo{{opacity:.7}}.nw-pulse{{stroke-dasharray:none}}.nw-ring{{opacity:0}}
.nw-spark{{opacity:.9;transform:none}}.nw-orbit{{opacity:0}}.nw-ping{{opacity:0}}
}}
"""


def build():
    tb = textblock()
    L = tb['lines']
    for i in range(4):
        rows = L[f'd{i}']
        print(f'casilla {i}: ' + ' | '.join(f'{r["text"]} ({r["width"]})' for r in rows))
        if len(rows) > 2:
            sys.exit(f'La descripción de «{TILES[i]["title"]}» ocupa {len(rows)} líneas y solo caben 2: '
                     f'acórtala o aumenta WRAP[{i}] (máximo {TW - TX - 24}).')
        if TX + L[f't{i}'][0]['width'] > PILL_X - 12:
            sys.exit(f'El título «{TILES[i]["title"]}» es demasiado largo y choca con la etiqueta EN CURSO: acórtalo.')
    defs = [
        # panel background + soft glows (rhymes with the tech card)
        '<linearGradient id="nw-bg" x2="1" y2="1"><stop stop-color="#140b25"/>'
        '<stop offset=".55" stop-color="#0b0714"/><stop offset="1" stop-color="#05030a"/></linearGradient>',
        f'<radialGradient id="nw-gl1" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate(120 60) scale(440 240)"><stop stop-color="#7c3aed" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="nw-gl2" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate(880 {H - 30}) scale(400 220)"><stop stop-color="#a855f7" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>',
        # rim gradient
        '<linearGradient id="nw-rimg" x2="1" y2="0"><stop stop-color="#a78bfa"/><stop offset=".6" stop-color="#c084fc"/>'
        '<stop offset="1" stop-color="#e879f9"/></linearGradient>',
        # light inside each tile, centred on the icon well (tile-local user space)
        f'<radialGradient id="nw-tglow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate({WX + WELL / 2} {TH / 2}) scale(300 150)"><stop stop-color="#7c3aed" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>',
        # glassy highlight on the top edge of each tile (horizontal line: user space, not bbox)
        f'<linearGradient id="nw-edgeg" x1="48" x2="{TW - 48}" y1="0" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop stop-color="#f3e8ff" stop-opacity="0"/><stop offset=".5" stop-color="#f3e8ff" stop-opacity=".75"/>'
        f'<stop offset="1" stop-color="#f3e8ff" stop-opacity="0"/></linearGradient>',
        # icon well fill + halo
        '<linearGradient id="nw-wellg" x2="0" y2="1"><stop stop-color="#1e1238"/><stop offset="1" stop-color="#150c27"/></linearGradient>',
        '<radialGradient id="nw-halog"><stop stop-color="#8b5cf6" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>',
        # icon stroke + loading bar gradient (user space of the 32x32 icon box)
        '<linearGradient id="nw-icong" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse">'
        '<stop stop-color="#e9d5ff"/><stop offset="1" stop-color="#a855f7"/></linearGradient>',
        '<linearGradient id="nw-barg" x1="9" y1="0" x2="23" y2="0" gradientUnits="userSpaceOnUse">'
        '<stop stop-color="#a855f7"/><stop offset="1" stop-color="#e879f9"/></linearGradient>',
        '<filter id="nw-glow" x="-40%" y="-40%" width="180%" height="180%">'
        '<feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/>'
        '<feMergeNode in="SourceGraphic"/></feMerge></filter>',
        tb['defs'],
    ]
    body = []
    body.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#nw-bg)"/>')
    body.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#nw-gl1)"/>')
    body.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#nw-gl2)" stroke="#2a1a45"/>')
    pill_rows = L['pill'][0]['svg']
    for i, (t, (x, y)) in enumerate(zip(TILES, POS)):
        g = [f'<g transform="translate({x} {y})">']
        g.append(f'<rect x=".5" y=".5" width="{TW - 1}" height="{TH - 1}" rx="12" fill="#120a20" fill-opacity=".92" stroke="#3b2566"/>')
        g.append(f'<rect x="1" y="1" width="{TW - 2}" height="{TH - 2}" rx="11.5" fill="url(#nw-tglow)" '
                 f'class="nw-halo nw-s{i}"/>')
        g.append(f'<g class="nw-rim nw-s{i}" fill="none">'
                 f'<rect x="1.5" y="1.5" width="{TW - 3}" height="{TH - 3}" rx="11" stroke="url(#nw-rimg)" stroke-width="1.2"/>'
                 f'<path d="M48 1.5H{TW - 48}" stroke="url(#nw-edgeg)" stroke-width="1.2"/></g>')
        # icon well
        g.append(f'<rect x="{WX + .5}" y="{WY + .5}" width="{WELL - 1}" height="{WELL - 1}" rx="13" '
                 f'fill="url(#nw-wellg)" stroke="#3b2566"/>')
        cx, cy = WX + WELL / 2, WY + WELL / 2
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{WELL / 2 - 4}" fill="url(#nw-halog)" class="nw-halo nw-s{i}"/>')
        g.append(f'<g transform="translate({cx - ISZ / 2} {cy - ISZ / 2}) scale({ISZ / 32})" fill="none" '
                 f'stroke="url(#nw-icong)" stroke-width="{ISW * 32 / ISZ:.3f}" stroke-linecap="round" '
                 f'stroke-linejoin="round" filter="url(#nw-glow)">'
                 f'{ICONS[t["k"]]()}</g>')
        # text
        g.append(f'<g fill="#f3e8ff">{L[f"t{i}"][0]["svg"]}</g>')
        g.append(f'<g fill="#a99bc4">{"".join(r["svg"] for r in L[f"d{i}"])}</g>')
        # pill
        dcx = PILL_PADL + PILL_DOT_R
        g.append(f'<g transform="translate({PILL_X:.2f} {PILL_Y:.2f})">'
                 f'<rect x=".5" y=".5" width="{PILL_W - 1:.2f}" height="{PILL_H - 1}" rx="{(PILL_H - 1) / 2}" '
                 f'fill="#7c3aed" fill-opacity=".14" stroke="#6d28d9" stroke-opacity=".55"/>'
                 f'<circle class="nw-ping" cx="{dcx}" cy="{PILL_H / 2}" r="{PILL_DOT_R}" fill="#e879f9"/>'
                 f'<circle cx="{dcx}" cy="{PILL_H / 2}" r="{PILL_DOT_R}" fill="#f0abfc"/>'
                 f'<g fill="#d8b4fe">{pill_rows}</g></g>')
        g.append('</g>')
        body.append(''.join(g))
    label = ('En qué estoy trabajando. ' + ' '.join(f'{t["title"]}: {t["desc"]}' for t in TILES))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'role="img" aria-label="{escape(label)}"><title>KharlzDev · En qué estoy trabajando</title>'
           f'<defs>{"".join(defs)}<style>{CSS.strip()}</style></defs>\n' + '\n'.join(body) + '\n</svg>\n')
    path = guardar('trabajando.svg', svg)
    print(f'{path}: {len(svg.encode()) / 1024:.1f} KB')


if __name__ == '__main__':
    build()
