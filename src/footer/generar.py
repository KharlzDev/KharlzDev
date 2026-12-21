#!/usr/bin/env python3
"""Genera assets/footer.svg: el cierre del perfil, una invitación a contactar (prefijo de ids: ft-).

Uso:  python3 src/footer/generar.py        (o python3 src/generar_todo.py para regenerarlo todo)

Textos: ETIQUETA (línea pequeña con las bandas moradas), LINEA1 y LINEA2 (la frase grande, la segunda con
degradado) y ENLACE (lo que se escribe en la barra de terminal). Si los cambias, actualiza también el texto
alternativo (alt) de la imagen en el README.md.

Escena (a la derecha): una ventana de noche con la ciudad synthwave y un sol con rendijas que se pone sobre el
agua (cierra el amanecer de la cabecera); delante, un escritorio con un monitor retro que muestra código
desplazándose, un teclado y una taza con vapor. Animación solo con CSS: el enlace se escribe letra a letra
y después parpadea el cursor; en bucle titilan las estrellas y las ventanas de los edificios, brillan los
reflejos del agua, sube el vapor y el código avanza. Con «reducir movimiento» queda quieto.
"""
import math, os, random, sys
from html import escape

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas'))
from comun import guardar  # noqa: E402
from text2path import outline  # noqa: E402
from textblock import layout  # noqa: E402
from bandas import ALTO as BANDA_ALTO, ANCHO_GRUPO, bandas  # noqa: E402

ETIQUETA = 'HABLEMOS'
LINEA1 = 'Construyamos'
LINEA2 = 'algo juntos.'
ENLACE = 'github.com/KharlzDev'

W, H = 960, 300


def f(v, d=1):
    s = f'{v:.{d}f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


# ================================================================ left: text
LX = 46
EY = 78                       # eyebrow baseline
L1Y, L2Y, LS = 136, 188, 48   # headline baselines and size
BY, BH = 214, 46              # terminal bar
MS = 17
ADV = MS * 0.6
BPAD = 20
CUR_W = 9

spec = {'prefix': 'ft', 'fonts': {
    'e': {'font': 'mono', 'weight': 700, 'size': 13},
    'p': {'font': 'mono', 'weight': 700, 'size': MS},
    'm': {'font': 'mono', 'weight': 400, 'size': MS}},
    'lines': [
        {'id': 'eye', 'text': ETIQUETA, 'style': 'e', 'x': 0, 'y': 0, 'tracking': 4},
        {'id': 'pr', 'text': '❯', 'style': 'p', 'x': 0, 'y': 0},
        {'id': 'ln', 'text': ENLACE, 'style': 'm', 'x': 0, 'y': 0},
    ]}
tb = layout(spec)
if tb['missing']:
    sys.exit(f'La fuente no tiene estos caracteres: {" ".join(tb["missing"])}. Cámbialos en el texto.')
eye, pr, ln = (tb['lines'][k][0] for k in ('eye', 'pr', 'ln'))
h1 = outline(LINEA1, weight=700, opsz=32, size=LS, x=LX, y=L1Y, tracking=-1, decimals=1)
h2 = outline(LINEA2, weight=700, opsz=32, size=LS, x=LX, y=L2Y, tracking=-1, decimals=1)
TEXT_R = max(h1['x_start'] + h1['width'], h2['x_start'] + h2['width'])
if TEXT_R > 480:
    sys.exit(f'La frase es demasiado larga (llega a x={TEXT_R:.0f}; máximo 480): acórtala.')

BW = round(BPAD + 2 * ADV + len(ENLACE) * ADV + 4 + CUR_W + BPAD)
TBASE = BY + BH / 2 + 6
MX = LX + BPAD + 2 * ADV

# typing: human rhythm, starts once the panel is in view
T0 = 0.9
rt = random.Random(5)
key_t, t = [], T0
for i, ch in enumerate(ENLACE):
    if i:
        t += 0.055 * rt.uniform(0.7, 1.35) + (0.12 if ENLACE[i - 1] in './' else 0)
    key_t.append(t)
T_END = key_t[-1]
D_MOVE = T_END + 0.01
typed = ''.join(c['use'].replace('<use ', f'<use class="ft-ch" style="animation-delay:{f(key_t[i] - .02, 2)}s" ')
                for i, c in enumerate(ln['chars']) if c['use'])
cur_frames = ['0%{transform:translateX(0)}'] + [
    f'{f(tk / D_MOVE * 100, 3)}%{{transform:translateX({f((i + 1) * ADV, 2)}px)}}' for i, tk in enumerate(key_t)] + [
    f'100%{{transform:translateX({f(len(ENLACE) * ADV, 2)}px)}}']

BND_S = 12 / BANDA_ALTO
band_svg = ''.join(f'<path d="{d}" fill="{c}"/>' for d, c in bandas(LX, EY - 10.5, BND_S))
EYE_X = LX + ANCHO_GRUPO * BND_S + 12

# ================================================================ right: the scene
WX0, WX1, WY0, WY1 = 520, 930, 24, 238      # window opening
HZ = 186                                     # horizon inside the window
DESK = 262                                   # desk top
SUN_CX, SUN_R = 628, 50
rnd = random.Random(21)

# stars (inside the window, above the skyline, away from the sun)
stars = []
tries = 0
while len(stars) < 26 and tries < 5000:
    tries += 1
    x, y = rnd.uniform(WX0 + 10, WX1 - 10), rnd.uniform(WY0 + 8, HZ - 62)
    if math.hypot(x - SUN_CX, y - HZ) < SUN_R + 22:
        continue
    if any(math.hypot(x - a, y - b) < 30 for a, b, *_ in stars):
        continue
    stars.append((x, y, rnd.choice([.6, .7, .8, 1, 1.2]), rnd.choice(['#f3e8ff', '#f3e8ff', '#d8b4fe', '#e879f9']),
                  rnd.choice((1, 2, 3)), -rnd.uniform(0, 6)))
star_svg = ''.join(f'<circle class="ft-t{k}" style="animation-delay:{f(dl, 2)}s" cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{c}"/>'
                   for x, y, r, c, k, dl in stars)

# sun with slits (thinner towards the top), sinking behind the city
SUN_TOP = HZ - SUN_R
cuts, bands_, y = [], [], HZ + .5
for i in range(4):
    b = 2.2 + 1.2 * i
    g = 4.6 - 0.9 * i
    cuts.append((y - b, y)); y = y - b - g
cuts.append((SUN_TOP - 1, y))
sun_clip = ''.join(f'<rect x="{SUN_CX - SUN_R - 1}" y="{f(a)}" width="{2 * SUN_R + 2}" height="{f(b - a)}"/>' for a, b in cuts)

# skyline: two layers of buildings; the near one has windows that twinkle
def skyline(seed, x0, x1, hmin, hmax, wmin, wmax):
    r = random.Random(seed)
    out, x = [], x0
    while x < x1:
        w = r.uniform(wmin, wmax)
        h = r.uniform(hmin, hmax)
        d = abs(x + w / 2 - SUN_CX)
        if d < SUN_R + 6:                        # keep the sun visible: low buildings in front of it
            h = min(h, 6 + 20 * d / (SUN_R + 6))
        out.append((x, w, h))
        x += w + r.choice([0, 0, 2, 4])
    return out


far = skyline(3, WX0 - 4, WX1, 14, 44, 16, 30)
near = skyline(8, WX0 - 6, WX1, 18, 66, 18, 34)
far_svg = ''.join(f'<rect x="{f(x)}" y="{f(HZ - h)}" width="{f(w)}" height="{f(h)}"/>' for x, w, h in far)
near_svg, win_svg = '', ''
for bi, (x, w, h) in enumerate(near):
    top = HZ - h
    near_svg += f'<rect x="{f(x)}" y="{f(top)}" width="{f(w)}" height="{f(h + .5)}"/>'
    if bi % 4 == 1 and h > 44:                     # an antenna with a blinking light now and then
        near_svg += f'<rect x="{f(x + w / 2 - .6)}" y="{f(top - 10)}" width="1.2" height="10"/>'
        win_svg += f'<circle class="ft-beacon" style="animation-delay:{f(-bi * .7, 2)}s" cx="{f(x + w / 2)}" cy="{f(top - 10)}" r="1.4" fill="#e879f9"/>'
    cols = max(1, int((w - 6) // 6))
    for row in range(int((h - 8) // 8)):
        for c in range(cols):
            if rnd.random() < 0.3:
                wx = x + 4 + c * 6
                wy = top + 6 + row * 8
                col = rnd.choice(['#e9d5ff', '#d8b4fe', '#c084fc', '#f0abfc'])
                k = rnd.choice(('', '', ' class="ft-t2"', ' class="ft-t3"'))
                dl = f' style="animation-delay:{f(-rnd.uniform(0, 7), 2)}s"' if k else ''
                win_svg += f'<rect{k}{dl} x="{f(wx)}" y="{f(wy)}" width="2.4" height="3" fill="{col}" opacity=".8"/>'

# water glints under the sun
glints = [(5, 40, -4), (10, 24, 10), (16, 56, -8), (23, 30, 14), (31, 74, -2), (40, 44, 8)]
glint_svg = ''.join(f'<ellipse class="ft-gl ft-dl{i % 5 + 1}" cx="{SUN_CX + dx}" cy="{HZ + dy}" rx="{w / 2:g}" ry="1.2" fill="url(#ft-glint)"/>'
                    for i, (dy, w, dx) in enumerate(glints) if HZ + dy < WY1 - 2)

# monitor (retro CRT) on the desk
MX0, MX1, MY0, MY1 = 706, 872, 132, 238
SX0, SX1, SY0, SY1 = MX0 + 14, MX1 - 34, MY0 + 14, MY1 - 16
ROWS, PITCH = 9, 8.5
CODE_H = ROWS * PITCH
# code lines on the screen: one set of rows, drawn twice (stacked) so the scroll loops seamlessly
code_r = random.Random(4)
code = ''
rows_def = []
for i in range(ROWS):
    indent = code_r.choice([0, 0, 8, 8, 16])
    segs, x = [], SX0 + 9 + indent
    for s in range(code_r.choice([1, 2, 2, 3])):
        w = code_r.uniform(8, 30)
        if x + w > SX1 - 8:
            break
        segs.append((x, w, code_r.choice(['#c084fc', '#e879f9', '#a78bfa', '#d8b4fe', '#7c3aed'])))
        x += w + 4
    rows_def.append(segs)
for k in range(2):
    for i, segs in enumerate(rows_def):
        y = SY0 + 9 + i * PITCH + k * CODE_H
        code += ''.join(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="3" rx="1.5" fill="{c}"/>' for x, w, c in segs)

steam = ''.join(f'<path class="ft-steam" style="animation-delay:{dl}s" d="M{x} 236c-4-5 4-8 0-13s4-8 0-13" '
                f'fill="none" stroke="#d8b4fe" stroke-width="1.6" stroke-linecap="round"/>'
                for x, dl in ((905, 0), (913, -1.4)))

# keyboard (seen slightly from above)
KX0, KX1, KY0, KY1 = 590, 690, 250, 262
keys = ''
for row in range(2):
    for c in range(11):
        kx = KX0 + 6 + row * 2 + c * 8.2
        keys += f'<rect x="{f(kx)}" y="{f(KY0 + 2.6 + row * 4.4)}" width="6.4" height="3" rx=".8"/>'

# ================================================================ css
css = (
    '.ft-ch{animation:ft-in 1s step-start both}'
    '@keyframes ft-in{from{opacity:0}to{opacity:1}}'
    f'.ft-cur{{animation:ft-move {f(D_MOVE, 2)}s steps(1,end) both,ft-blink 1.05s ease-in-out {f(T_END + .3, 2)}s infinite}}'
    f'@keyframes ft-move{{{"".join(cur_frames)}}}'
    '@keyframes ft-blink{0%,38%{opacity:1}50%,88%{opacity:0}100%{opacity:1}}'
    '.ft-t1{animation:ft-tw 3.6s ease-in-out infinite}.ft-t2{animation:ft-tw 5.4s ease-in-out infinite}'
    '.ft-t3{animation:ft-tw 7.8s ease-in-out infinite}'
    '@keyframes ft-tw{0%,100%{opacity:.25}50%{opacity:1}}'
    '.ft-beacon{animation:ft-bc 2.6s ease-in-out infinite}'
    '@keyframes ft-bc{0%,60%,100%{opacity:.2}70%,80%{opacity:1}}'
    '.ft-gl{transform-box:fill-box;transform-origin:center;animation:ft-gl 4.8s ease-in-out infinite}'
    '@keyframes ft-gl{0%,100%{opacity:.35;transform:scaleX(.8)}50%{opacity:1;transform:scaleX(1.08)}}'
    '.ft-dl1{animation-delay:-.8s}.ft-dl2{animation-delay:-1.9s}.ft-dl3{animation-delay:-3.1s}'
    '.ft-dl4{animation-delay:-4.2s}.ft-dl5{animation-delay:-5.3s}'
    '.ft-halo{animation:ft-br 7s ease-in-out infinite}'
    '@keyframes ft-br{0%,100%{opacity:.7}50%{opacity:1}}'
    f'.ft-code{{animation:ft-code 9s linear infinite}}'
    f'@keyframes ft-code{{from{{transform:translateY(0)}}to{{transform:translateY(-{f(CODE_H, 2)}px)}}}}'
    '.ft-scur{animation:ft-blink 1.05s ease-in-out infinite}'
    '.ft-screen{animation:ft-flick 6s ease-in-out infinite}'
    '@keyframes ft-flick{0%,100%{opacity:.75}50%{opacity:1}}'
    '.ft-steam{stroke-dasharray:26 60;animation:ft-steam 2.8s ease-in-out infinite}'
    '@keyframes ft-steam{0%{stroke-dashoffset:30;opacity:0;transform:translateY(4px)}'
    '30%{opacity:.7}100%{stroke-dashoffset:-30;opacity:0;transform:translateY(-6px)}}'
    '.ft-rim{animation:ft-rim 8s ease-in-out infinite}'
    '@keyframes ft-rim{0%,100%{opacity:.18}50%{opacity:.6}}'
    '@media (prefers-reduced-motion:reduce){'
    '.ft-ch,.ft-cur,.ft-t1,.ft-t2,.ft-t3,.ft-beacon,.ft-gl,.ft-halo,.ft-code,.ft-scur,.ft-screen,.ft-steam,.ft-rim{animation:none}'
    f'.ft-cur{{transform:translateX({f(len(ENLACE) * ADV, 2)}px)}}.ft-beacon{{opacity:.8}}.ft-steam{{opacity:.5}}.ft-rim{{opacity:.35}}}}'
)

# ================================================================ svg
defs = f'''<style>{css}</style>
<clipPath id="ft-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17"/></clipPath>
<clipPath id="ft-win"><rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}" rx="14"/></clipPath>
<clipPath id="ft-above"><rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{HZ - WY0 + .5}"/></clipPath>
<clipPath id="ft-scr"><rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" rx="9"/></clipPath>
<linearGradient id="ft-fadelg" x1="480" x2="590" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="ft-fadel" maskUnits="userSpaceOnUse" x="480" y="{DESK - 2}" width="{W - 480}" height="{H - DESK + 2}"><rect x="480" y="{DESK - 2}" width="{W - 480}" height="{H - DESK + 2}" fill="url(#ft-fadelg)"/></mask>
<clipPath id="ft-slits">{sun_clip}</clipPath>
<linearGradient id="ft-bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#120a22"/><stop offset=".55" stop-color="#0b0714"/><stop offset="1" stop-color="#05030a"/></linearGradient>
<radialGradient id="ft-lglow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(170 150) scale(330 190)">
<stop stop-color="#7c3aed" stop-opacity=".22"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<linearGradient id="ft-sky" x1="0" y1="{WY0}" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse">
<stop stop-color="#07040e"/><stop offset=".45" stop-color="#110826"/><stop offset=".8" stop-color="#25104a"/><stop offset="1" stop-color="#4a1d7a"/></linearGradient>
<radialGradient id="ft-sunhalo" cx="{SUN_CX}" cy="{HZ}" r="{SUN_R + 70}" gradientUnits="userSpaceOnUse">
<stop offset="{f(SUN_R / (SUN_R + 70), 3)}" stop-color="#a855f7" stop-opacity=".42"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<linearGradient id="ft-sun" x1="0" y1="{SUN_TOP}" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse">
<stop stop-color="#5b21b6"/><stop offset=".45" stop-color="#8b3cf0"/><stop offset=".8" stop-color="#c06cf6"/><stop offset="1" stop-color="#f0abfc"/></linearGradient>
<linearGradient id="ft-far" x1="0" y1="{HZ - 44}" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse"><stop stop-color="#2a1250"/><stop offset="1" stop-color="#1d0d3a"/></linearGradient>
<linearGradient id="ft-near" x1="0" y1="{HZ - 66}" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse"><stop stop-color="#170b2f"/><stop offset="1" stop-color="#0d0720"/></linearGradient>
<linearGradient id="ft-water" x1="0" y1="{HZ}" x2="0" y2="{WY1}" gradientUnits="userSpaceOnUse"><stop stop-color="#1c0c38"/><stop offset="1" stop-color="#07040e"/></linearGradient>
<radialGradient id="ft-refl" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="matrix(120 0 0 40 {SUN_CX} {HZ})">
<stop stop-color="#c084fc" stop-opacity=".45"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<radialGradient id="ft-glint"><stop stop-color="#fbf7ff"/><stop offset=".4" stop-color="#e9d5ff" stop-opacity=".75"/><stop offset="1" stop-color="#c084fc" stop-opacity="0"/></radialGradient>
<linearGradient id="ft-hz" x1="{WX0}" x2="{WX1}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#a855f7" stop-opacity=".2"/><stop offset="{f((SUN_CX - WX0) / (WX1 - WX0), 3)}" stop-color="#f5d0fe"/><stop offset="1" stop-color="#a855f7" stop-opacity=".2"/></linearGradient>
<linearGradient id="ft-desk" x1="0" y1="{DESK}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop stop-color="#1b1030"/><stop offset="1" stop-color="#0b0714"/></linearGradient>
<linearGradient id="ft-deskl" x1="480" x2="{W}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#c084fc" stop-opacity="0"/><stop offset=".45" stop-color="#d8b4fe" stop-opacity=".7"/><stop offset="1" stop-color="#c084fc" stop-opacity=".1"/></linearGradient>
<linearGradient id="ft-crt" x1="0" y1="{MY0}" x2="0" y2="{MY1}" gradientUnits="userSpaceOnUse"><stop stop-color="#2a1a48"/><stop offset="1" stop-color="#170d2b"/></linearGradient>
<radialGradient id="ft-scrg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="matrix({(SX1 - SX0) / 1.4} 0 0 {(SY1 - SY0) / 1.2} {(SX0 + SX1) / 2} {(SY0 + SY1) / 2})">
<stop stop-color="#2a1150"/><stop offset="1" stop-color="#0a0616"/></radialGradient>
<radialGradient id="ft-spill" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="matrix(130 0 0 22 {(MX0 + MX1) / 2} {DESK + 2})">
<stop stop-color="#a855f7" stop-opacity=".35"/><stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>
<linearGradient id="ft-h1" x1="{f(LX)}" x2="{f(h1['x_start'] + h1['width'])}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#f6eeff"/><stop offset="1" stop-color="#e2cdff"/></linearGradient>
<linearGradient id="ft-h2" x1="{f(LX)}" x2="{f(h2['x_start'] + h2['width'])}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#c084fc"/><stop offset=".6" stop-color="#d77cf9"/><stop offset="1" stop-color="#e879f9"/></linearGradient>
<filter id="ft-blur" x="{LX - 20}" y="{L2Y - 60}" width="{f(h2['width'] + 40)}" height="90" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="9"/></filter>
<radialGradient id="ft-cglow" cx=".5" cy=".5" r=".5"><stop stop-color="#c084fc" stop-opacity=".55"/><stop offset="1" stop-color="#c084fc" stop-opacity="0"/></radialGradient>
<linearGradient id="ft-border" x1="0" y1="0" x2="{W}" y2="{H}" gradientUnits="userSpaceOnUse"><stop stop-color="#4a2f7a"/><stop offset=".5" stop-color="#2a1a45"/><stop offset="1" stop-color="#45277a"/></linearGradient>
<linearGradient id="ft-top" x1="40" x2="920" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="#c084fc" stop-opacity="0"/><stop offset=".5" stop-color="#d8b4fe" stop-opacity=".45"/><stop offset="1" stop-color="#c084fc" stop-opacity="0"/></linearGradient>
<linearGradient id="ft-rimg" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#7c3aed" stop-opacity=".1"/><stop offset=".5" stop-color="#c084fc"/><stop offset="1" stop-color="#7c3aed" stop-opacity=".1"/></linearGradient>
{tb['defs']}'''

scene = f'''<g clip-path="url(#ft-win)">
<rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{HZ - WY0}" fill="url(#ft-sky)"/>
{star_svg}
<circle class="ft-halo" cx="{SUN_CX}" cy="{HZ}" r="{SUN_R + 70}" fill="url(#ft-sunhalo)"/>
<g clip-path="url(#ft-above)"><circle cx="{SUN_CX}" cy="{HZ}" r="{SUN_R}" fill="url(#ft-sun)" clip-path="url(#ft-slits)"/></g>
<g fill="url(#ft-far)">{far_svg}</g>
<g fill="url(#ft-near)">{near_svg}</g>
{win_svg}
<rect x="{WX0}" y="{HZ}" width="{WX1 - WX0}" height="{WY1 - HZ}" fill="url(#ft-water)"/>
<rect x="{WX0}" y="{HZ}" width="{WX1 - WX0}" height="{WY1 - HZ}" fill="url(#ft-refl)"/>
{glint_svg}
<rect x="{WX0}" y="{HZ - .6}" width="{WX1 - WX0}" height="1.2" fill="url(#ft-hz)"/>
</g>
<rect x="{(WX0 + WX1) / 2 - 3}" y="{WY0}" width="6" height="{WY1 - WY0}" fill="#1a1030" stroke="#3b2566"/>
<rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}" rx="14" fill="none" stroke="#3b2566" stroke-width="3"/>
<rect x="{WX0 - 10}" y="{WY1}" width="{WX1 - WX0 + 20}" height="5" rx="2.5" fill="#24163d"/>
<g mask="url(#ft-fadel)"><rect x="480" y="{DESK}" width="{W - 480}" height="{H - DESK}" fill="url(#ft-desk)"/>
<rect x="480" y="{DESK}" width="{W - 480}" height="1.2" fill="url(#ft-deskl)"/></g>
<ellipse cx="{(MX0 + MX1) / 2}" cy="{DESK + 2}" rx="130" ry="22" fill="url(#ft-spill)"/>
<path d="M{MX0 + 52} {MY1}L{MX0 + 44} {DESK}H{MX1 - 44}L{MX1 - 52} {MY1}Z" fill="#1d1233" stroke="#3b2566"/>
<rect x="{MX0}" y="{MY0}" width="{MX1 - MX0}" height="{MY1 - MY0}" rx="14" fill="url(#ft-crt)" stroke="#4a2f7a" stroke-width="1.5"/>
<rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" rx="9" fill="url(#ft-scrg)" stroke="#0a0616" stroke-width="2"/>
<g clip-path="url(#ft-scr)"><g class="ft-screen"><g class="ft-code">{code}</g></g>
<rect class="ft-scur" x="{SX0 + 9}" y="{SY1 - 13}" width="6" height="7" rx="1" fill="#f3e8ff"/></g>
<rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" rx="9" fill="none" stroke="#c084fc" stroke-opacity=".35"/>
<circle cx="{MX1 - 17}" cy="{MY0 + 28}" r="5" fill="#120a20" stroke="#4a2f7a"/><circle cx="{MX1 - 17}" cy="{MY0 + 46}" r="5" fill="#120a20" stroke="#4a2f7a"/>
<g fill="#0f0a1c">{''.join(f'<rect x="{MX1 - 23}" y="{MY0 + 62 + i * 6}" width="12" height="2.4" rx="1.2"/>' for i in range(4))}</g>
<circle class="ft-beacon" cx="{MX1 - 17}" cy="{MY1 - 12}" r="2" fill="#e879f9"/>
<path d="M{KX0 + 6} {KY0}H{KX1 - 2}L{KX1 + 4} {KY1}H{KX0}Z" fill="#1d1233" stroke="#3b2566"/>
<g fill="#2f1f50">{keys}</g>
{steam}
<path d="M896 {DESK}V238H922V{DESK}Z" fill="#24163d" stroke="#4a2f7a"/>
<path d="M922 244c8 0 8 12 0 12" fill="none" stroke="#4a2f7a" stroke-width="2"/>
<rect x="896" y="238" width="26" height="3" fill="#c084fc" opacity=".55"/>'''

text = f'''{band_svg}
<g transform="translate({f(EYE_X)} {EY})" fill="#cbb8ec">{eye['svg']}</g>
<path d="{h1['d']}" fill="url(#ft-h1)"/>
<path d="{h2['d']}" fill="#a855f7" opacity=".55" filter="url(#ft-blur)"/>
<path d="{h2['d']}" fill="url(#ft-h2)"/>
<rect x="{LX}" y="{BY}" width="{BW}" height="{BH}" rx="12" fill="#0d0819" stroke="#3b2566"/>
<rect class="ft-rim" x="{LX + 1}" y="{BY + 1}" width="{BW - 2}" height="{BH - 2}" rx="11" fill="none" stroke="#c084fc"/>
<g transform="translate({f(LX + BPAD)} {f(TBASE)})" fill="#e879f9">{pr['svg']}</g>
<g transform="translate({f(MX)} {f(TBASE)})" fill="#f3e8ff">{typed}</g>
<g class="ft-cur"><rect x="{f(MX - 8)}" y="{f(TBASE - 24)}" width="{CUR_W + 16}" height="38" fill="url(#ft-cglow)"/>
<rect x="{f(MX + 1)}" y="{f(TBASE - 15)}" width="{CUR_W}" height="19" rx="1.5" fill="#c084fc"/></g>'''

aria = f'{LINEA1} {LINEA2} {ENLACE}'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
       f'aria-label="{escape(aria)}"><title>KharlzDev · {escape(LINEA1 + " " + LINEA2)}</title><defs>{defs}</defs>'
       f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#ft-bg)"/>'
       f'<g clip-path="url(#ft-clip)"><rect width="{W}" height="{H}" fill="url(#ft-lglow)"/>{scene}</g>'
       f'{text}'
       f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="url(#ft-border)"/>'
       f'<rect x="40" y="1" width="880" height="1" fill="url(#ft-top)"/>'
       f'</svg>').replace('\n', '')
ruta = guardar('footer.svg', svg)
print(f'{ruta}: {len(svg.encode()) / 1024:.1f} KB · enlace escrito de {T0} s a {T_END:.2f} s · barra de {BW} px')
