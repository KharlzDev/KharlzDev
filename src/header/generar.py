#!/usr/bin/env python3
"""Genera assets/header.svg: la cabecera animada del perfil (prefijo de ids: hd-).

Uso:  python3 src/header/generar.py        (o python3 src/generar_todo.py para regenerarlo todo)

Textos: NAME (nombre), TAGLINE (título profesional; se muestra en mayúsculas entre dos grupos de bandas
moradas) y MOTTO (lema que se escribe en la barra, en negrita con el degradado LEMA_C y un brillo suave). La descripción accesible (aria-label) se deriva de ellos; si los cambias,
actualiza también el texto alternativo (alt) de la imagen en el README.md.

Escena: cielo nocturno synthwave, sol con rendijas sobre el horizonte y rejilla en perspectiva.
Animación (solo CSS; con «reducir movimiento» se ve directamente el estado final):
  0,05 s  se enciende el horizonte desde el centro          0,15 s  sale el sol por detrás del horizonte
  0,20 s  los rayos del suelo se dibujan desde el punto de fuga; 0,5 s aparecen las líneas y empiezan a avanzar
  0,30 s  dos copias del nombre (fucsia y violeta) convergen mientras las letras suben una a una
  0,75 s  el título profesional entra desde el centro y aparecen sus bandas; 1,0 s se dibujan las constelaciones
  1,25 s  sube la barra del lema;  1,85 s  se escribe el lema con ritmo humano y después parpadea el cursor
  en bucle: el suelo avanza (5,6 s), el halo del sol respira (7 s), las estrellas titilan con fases
  aleatorias, un brillo recorre el nombre cada 11 s y cada 9 s cruza una estrella fugaz.
"""
import math, os, random, sys
from html import escape

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas'))
from comun import guardar  # noqa: E402
from text2path import outline  # noqa: E402
from textblock import layout  # noqa: E402
from bandas import ALTO as BANDA_ALTO, ANCHO_GRUPO, bandas  # noqa: E402

W, H = 960, 370
HY = 226                     # horizon
CX = 480

NAME = 'KharlzDev'
TAGLINE = 'AI & Full-Stack Engineer'    # título profesional (se muestra en mayúsculas)
MOTTO = 'Enjoy the process'
LEMA_C = ('#f3e8ff', '#c084fc', '#e879f9')   # degradado del lema (el mismo que el lema de «Sobre mí»)


def f(v, d=2):
    s = f'{v:.{d}f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


# ---------------------------------------------------------------- name (outlined, one path per letter)
NAME_SIZE, NAME_Y = 108, 166
name = outline(NAME, weight=860, size=NAME_SIZE, x=CX, y=NAME_Y, anchor='middle', tracking=-2.5, decimals=1,
               per_glyph=True)
nx0, nw = name['x_start'], name['width']
if nw > W - 80:
    sys.exit(f'El nombre «{NAME}» es demasiado largo para la cabecera ({nw:.0f} px): acórtalo o reduce NAME_SIZE.')
ntop = NAME_Y - name['cap_height']
LETTERS = [g for g in name['glyphs'] if g['d']]

# ---------------------------------------------------------------- motto tile + tagline
MS = 20                       # motto size (mono 0.6em advance)
ADV = MS * 0.6
line_chars = 2 + len(MOTTO)   # "❯ " + motto
CUR_W = 10.5
text_w = line_chars * ADV + 4 + CUR_W
BAR_PAD = 24
BW = round(text_w + 2 * BAR_PAD)
BH = 50
BX = CX - BW / 2
BY = 292
TX = BX + BAR_PAD            # prompt x
TBASE = BY + BH / 2 + 7       # baseline (cap height ~14 at 20px)
MX = TX + 2 * ADV            # motto x

ES = 18                       # tagline size: big enough to stay legible on phones
ETR = 4.2                     # tagline tracking
EY = 58
ECAP = ES * 0.735             # cap height of Adwaita Mono
BANDAS_H = 13                 # height of the band groups that flank the tagline
BANDAS_GAP = 16               # space between the bands and the text
BANDAS_ESPEJO = True          # right-hand group leans the other way (\\\), fuchsia next to the text
REGLAS = False                # fading rules outside the bands (the previous design had them)
spec = {
    'prefix': 'hd',
    'fonts': {'m': {'font': 'mono', 'weight': 400, 'size': MS},
              'p': {'font': 'mono', 'weight': 700, 'size': MS},
              'e': {'font': 'mono', 'weight': 400, 'size': ES}},
    'lines': [
        {'id': 'eyebrow', 'text': TAGLINE.upper(), 'style': 'e', 'x': CX, 'y': EY, 'anchor': 'middle', 'tracking': ETR},
        {'id': 'prompt', 'text': '❯', 'style': 'p', 'x': TX, 'y': TBASE},
        {'id': 'motto', 'text': MOTTO, 'style': 'p', 'x': MX, 'y': TBASE},
    ]}
tb = layout(spec)
if tb['missing']:
    sys.exit(f'La fuente no tiene estos caracteres: {" ".join(tb["missing"])}. Cámbialos en el texto.')
eye = tb['lines']['eyebrow'][0]
motto = tb['lines']['motto'][0]
prompt = tb['lines']['prompt'][0]

# ---------------------------------------------------------------- typing (human rhythm, frame-exact)
T0 = 1.85
rt = random.Random(11)
key_t, t = [], T0
for i, ch in enumerate(MOTTO):
    if i:
        gap = 0.046 * rt.uniform(0.7, 1.35)
        if MOTTO[i - 1] == ' ':
            gap += rt.uniform(0.05, 0.11)          # small pause between words
        t += gap
    key_t.append(t)
T_END = key_t[-1]
D_MOVE = T_END + 0.01
char_svg = []
for i, c in enumerate(motto['chars']):
    if not c['use']:
        continue
    # each glyph appears 20 ms before the cursor steps off its cell (hidden under the opaque block): no gaps
    u = c['use'].replace('<use ', f'<use class="hd-ch" style="animation-delay:{f(key_t[i] - .02)}s" ')
    char_svg.append(u)
cur_frames = ['0%{transform:translateX(0)}'] + [
    f'{f(tk / D_MOVE * 100, 3)}%{{transform:translateX({f((i + 1) * ADV)}px)}}' for i, tk in enumerate(key_t)] + [
    f'100%{{transform:translateX({f(len(MOTTO) * ADV)}px)}}']   # explicit end frame: fill-forwards holds it

# ---------------------------------------------------------------- stars (open sky only, random phases)
rnd = random.Random(7)
SUN_R = 136
stars = []
BND_S = BANDAS_H / BANDA_ALTO                       # scale of the band groups
BND_W = ANCHO_GRUPO * BND_S                         # width of one group
BND_Y = EY - ECAP / 2 - BANDAS_H / 2                # top of the bands (centred on the caps)
BND_XL = eye['x'] - BANDAS_GAP - BND_W              # left group
BND_XR = eye['x'] + eye['width'] + BANDAS_GAP       # right group
RULE_W, RULE_GAP = 56, 12
eye_l = (BND_XL - RULE_GAP - RULE_W) if REGLAS else BND_XL
eye_r = (BND_XR + BND_W + RULE_GAP + RULE_W) if REGLAS else BND_XR + BND_W


def blocked(x, y):
    if y > HY - 10 or y < 12 or x < 16 or x > W - 16:
        return True
    if nx0 - 18 < x < nx0 + nw + 18 and ntop - 16 < y < NAME_Y + 14:
        return True
    if eye_l - 14 < x < eye_r + 14 and EY - 22 < y < EY + 10:
        return True
    if math.hypot(x - CX, y - HY) < SUN_R + 30:
        return True
    return False


tries = 0
while len(stars) < 60 and tries < 6000:
    tries += 1
    x, y = rnd.uniform(0, W), rnd.uniform(0, HY)
    if rnd.random() < y / HY * 0.55:
        continue
    if blocked(x, y) or any(math.hypot(x - a, y - b) < 34 for a, b, *_ in stars):
        continue
    r = rnd.choice([0.55, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.3])
    col = rnd.choice(['#f3e8ff'] * 5 + ['#d8b4fe'] * 3 + ['#e879f9'])
    stars.append((x, y, r, col, rnd.choice((1, 2, 3)), -rnd.uniform(0, 8)))
star_svg = ''.join(
    f'<circle class="hd-st hd-t{k}" style="animation-delay:{f(dl)}s" cx="{f(x, 1)}" cy="{f(y, 1)}" r="{f(r)}" fill="{c}"/>'
    for x, y, r, c, k, dl in stars)

SPARK = 'M0-1Q.13-.13 1 0Q.13 .13 0 1Q-.13 .13-1 0Q-.13-.13 0-1Z'
sparks = [(118, 92, 7.5, '#e9d5ff', -1.3), (836, 70, 6.5, '#f0abfc', -4.1), (770, 186, 5, '#d8b4fe', -2.2), (196, 196, 4.5, '#d8b4fe', -5.6)]
spark_svg = ''.join(
    f'<g class="hd-st hd-t2" style="animation-delay:{dl}s"><path transform="translate({x} {y}) scale({s})" d="{SPARK}" fill="{c}"/></g>'
    for x, y, s, c, dl in sparks)

# faint constellations in the upper corners (they rhyme with the footer's night sky); drawn in at the intro
CONST = [
    [(44, 132), (78, 112), (112, 124), (146, 98), (178, 116)],
    [(792, 136), (826, 118), (866, 128), (900, 106), (884, 152)],
]
const_svg = ''
for ci, pts in enumerate(CONST):
    d = 'M' + 'L'.join(f'{x} {y}' for x, y in pts)
    const_svg += (f'<path class="hd-ray" pathLength="1" style="--d:{1.0 + ci * .25}s;--dur:1.1s" d="{d}" '
                  f'fill="none" stroke="#c4b5fd" stroke-width=".8" stroke-opacity=".24"/>')
    const_svg += ''.join(f'<circle class="hd-st hd-t{1 + (j % 3)}" style="animation-delay:{-j * 1.37 - ci:.2f}s" '
                         f'cx="{x}" cy="{y}" r="1.25" fill="#ede4ff"/>' for j, (x, y) in enumerate(pts))

# ---------------------------------------------------------------- sun with slits
SUN_TOP = HY - SUN_R
bands = []
y = HY + 2
for i in range(4):              # from the horizon up: band b_i then gap g_i
    b = 3 + 2.2 * i
    g = 7.6 - 1.75 * i
    bands.append((y - b - (2 if i == 0 else 0), y))
    y = y - b - (2 if i == 0 else 0) - g
bands.append((SUN_TOP - 2, y))
sun_clip = ''.join(f'<rect x="{CX - SUN_R - 2}" y="{f(a)}" width="{2 * SUN_R + 4}" height="{f(b - a)}"/>' for a, b in bands)

# ---------------------------------------------------------------- floor grid (calmer: fewer, thinner lines)
FLOOR = H - HY
R_GEO = 1.34
hl = []
u = FLOOR * 1.0
while u > 1.2:
    hl.append(u)
    u /= R_GEO
W_K = 0.0135
h_glow = ''.join(f'<path d="M0 {f(u)}H960" stroke-width="{f(min(u * W_K * 4.5, 4), 3)}"/>' for u in hl)
h_core = ''.join(f'<path d="M0 {f(u)}H960" stroke-width="{f(min(u * W_K, 1.2), 3)}"/>' for u in hl)
steps = 6
kf_floor = ''.join(f'{f(100 * i / steps)}%{{transform:scale(1,{f(R_GEO ** (i / steps), 4)})}}' for i in range(steps + 1))
VSP = 116
rays_glow, rays_core = '', ''
for j in range(-7, 8):
    xb = CX + j * VSP
    d = f'M{CX} {HY}L{f(xb)} {H + 30}'
    dl = f'--d:{f(.2 + abs(j) * .035)}s'
    rays_glow += f'<path class="hd-ray" pathLength="1" style="{dl}" d="{d}"/>'
    rays_core += f'<path class="hd-ray" pathLength="1" style="{dl}" d="{d}"/>'

# ---------------------------------------------------------------- name glow filter region / sheen
GX, GY, GW, GH = nx0 - 40, ntop - 40, nw + 80, name['cap_height'] + 80
SH_W = 96
SH_TRAVEL = nw + 2 * SH_W + 140

# tagline chars: tracking-in from the centre (each glyph starts 16 % closer to the middle)
eye_main, eye_dot = [], []
for c in eye['chars']:
    if not c['use']:
        continue
    dx = (CX - (c['x'] + c['adv'] / 2)) * 0.16
    u = c['use'].replace('<use ', f'<use class="hd-E" style="--x:{f(dx, 1)}px" ')
    (eye_dot if c['ch'] in '·&' else eye_main).append(u)
# the purple bands (///) on both sides: they slide in one by one, left to right
band_svg, glint_svg = '', ''
SHEEN_T0 = 2.3                # first pass of the sheen over the name (then every 11 s)
for k, (d, col) in enumerate(bandas(BND_XL, BND_Y, BND_S) + bandas(BND_XR, BND_Y, BND_S, espejo=BANDAS_ESPEJO)):
    dl = .78 + k * .06 + (.12 if k >= 3 else 0)
    band_svg += f'<path class="hd-B" style="--d:{f(dl)}s" d="{d}" fill="{col}"/>'
    glint_svg += (f'<path class="hd-Bg" style="animation-delay:{f(SHEEN_T0 + (1.15 if k >= 3 else 0) + (k % 3) * .07)}s" '
                  f'd="{d}" fill="#fff"/>')

# letters rise one by one
L_DEL = [0.40 + i * 0.055 for i in range(len(LETTERS))]
letter_defs = ''.join(f'<path id="hd-l{i}" d="{g["d"]}"/>' for i, g in enumerate(LETTERS))
under = ''.join(f'<use href="#hd-l{i}" class="hd-L" style="--d:{f(dl)}s"/>' for i, dl in enumerate(L_DEL))
fills = ''.join(f'<use href="#hd-l{i}" class="hd-L" style="--d:{f(dl)}s"/>' for i, dl in enumerate(L_DEL))

# shooting stars: (x, y) of the head at the start, travel vector, rotation of the streak
METEORS = [((930, 16), (-150, 64), 'hd-m1'), ((205, 12), (-150, 30), 'hd-m2')]
met_svg = ''
for (x, y), (dx, dy), cls in METEORS:
    ang = math.degrees(math.atan2(dy, dx))
    met_svg += (f'<g class="hd-met {cls}" style="--mx:{dx}px;--my:{dy}px">'
                f'<g transform="translate({x} {y}) rotate({f(ang, 1)})">'
                f'<rect x="-2" y="-.9" width="118" height="1.8" rx=".9" fill="url(#hd-tail)" transform="scale(-1 1)"/>'
                f'<circle r="1.9" fill="#fdf4ff"/><circle r="5" fill="#e879f9" fill-opacity=".22"/></g></g>')

css = f'''
.hd-ch{{animation:hd-in 1s step-start both}}
.hd-cur{{animation:hd-move {f(D_MOVE)}s steps(1,end) both,hd-blink 1.05s ease-in-out {f(T_END + .3)}s infinite}}
.hd-hl{{transform-box:fill-box;transform-origin:0 0;animation:hd-floor 5.6s linear infinite}}
.hd-rim{{animation:hd-rim 4.6s ease-in-out infinite}}
.hd-glow{{animation:hd-breathe 5.6s ease-in-out infinite}}
.hd-halo{{animation:hd-halo 7s ease-in-out infinite}}
.hd-t1{{animation:hd-tw 3.6s ease-in-out infinite}}.hd-t2{{animation:hd-tw 5.4s ease-in-out infinite}}.hd-t3{{animation:hd-tw 7.8s ease-in-out infinite}}
.hd-ray{{stroke-dasharray:1;stroke-dashoffset:1;animation:hd-draw var(--dur,.85s) cubic-bezier(.3,.7,.3,1) var(--d) both}}
.hd-hz{{transform-box:fill-box;transform-origin:50% 50%;animation:hd-ignite .9s cubic-bezier(.2,.8,.2,1) .05s both}}
.hd-sun{{animation:hd-sunrise 1.15s cubic-bezier(.16,.84,.24,1) .15s both}}
.hd-fin1{{animation:hd-fade .9s ease-out .35s both}}.hd-fin2{{animation:hd-fade .8s ease-out .5s both}}
.hd-fin3{{animation:hd-fade 1.2s ease-out .1s both}}.hd-fin4{{animation:hd-fade 1s ease-out 1s both}}
.hd-L{{transform-box:fill-box;transform-origin:50% 100%;animation:hd-rise .62s cubic-bezier(.2,.9,.25,1.12) var(--d) both}}
.hd-gA{{animation:hd-ghostA 1.2s cubic-bezier(.25,.7,.25,1) .3s both}}.hd-gB{{animation:hd-ghostB 1.2s cubic-bezier(.25,.7,.25,1) .3s both}}
.hd-E{{animation:hd-track .75s cubic-bezier(.2,.8,.2,1) .75s both}}
.hd-B{{animation:hd-band .5s cubic-bezier(.2,.8,.2,1) var(--d) both}}
.hd-rl{{transform-box:fill-box;transform-origin:100% 50%;animation:hd-grow .7s cubic-bezier(.2,.8,.2,1) .9s both}}
.hd-rr{{transform-box:fill-box;transform-origin:0 50%;animation:hd-grow .7s cubic-bezier(.2,.8,.2,1) .9s both}}
.hd-lg{{animation:hd-lbreathe 4.4s ease-in-out {f(T_END)}s infinite both}}
@keyframes hd-lbreathe{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
.hd-tile{{animation:hd-up .55s cubic-bezier(.2,.8,.2,1) 1.25s both}}
.hd-sheen{{animation:hd-sheen 11s cubic-bezier(.45,0,.55,1) {SHEEN_T0}s infinite}}
.hd-Bg{{opacity:0;animation:hd-bglint 11s ease-in-out infinite}}
.hd-met{{opacity:0;animation:hd-met 18s linear infinite}}.hd-m1{{animation-delay:5.2s}}.hd-m2{{animation-delay:14.2s}}
@keyframes hd-in{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes hd-fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes hd-move{{{''.join(cur_frames)}}}
@keyframes hd-blink{{0%,38%{{opacity:1}}50%,88%{{opacity:0}}100%{{opacity:1}}}}
@keyframes hd-floor{{{kf_floor}}}
@keyframes hd-rim{{0%,100%{{opacity:.25}}50%{{opacity:.6}}}}
@keyframes hd-breathe{{0%,100%{{opacity:.5}}50%{{opacity:.85}}}}
@keyframes hd-halo{{0%,100%{{opacity:.75}}50%{{opacity:1}}}}
@keyframes hd-tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
@keyframes hd-draw{{to{{stroke-dashoffset:0}}}}
@keyframes hd-ignite{{from{{opacity:0;transform:scaleX(0)}}45%{{opacity:1}}to{{opacity:1;transform:scaleX(1)}}}}
@keyframes hd-sunrise{{from{{transform:translateY({SUN_R * .9:.0f}px)}}to{{transform:translateY(0)}}}}
@keyframes hd-rise{{from{{opacity:0;transform:translateY(26px) scale(.94)}}to{{opacity:1;transform:translateY(0) scale(1)}}}}
@keyframes hd-ghostA{{from{{opacity:0;transform:translateX(-24px)}}28%{{opacity:.7}}70%{{opacity:.4}}to{{opacity:0;transform:translateX(0)}}}}
@keyframes hd-ghostB{{from{{opacity:0;transform:translateX(24px)}}28%{{opacity:.7}}70%{{opacity:.4}}to{{opacity:0;transform:translateX(0)}}}}
@keyframes hd-bglint{{0%{{opacity:0}}2.5%{{opacity:.55}}7%,100%{{opacity:0}}}}
@keyframes hd-band{{from{{opacity:0;transform:translateX(-7px)}}to{{opacity:1;transform:translateX(0)}}}}
@keyframes hd-track{{from{{opacity:0;transform:translateX(var(--x))}}to{{opacity:1;transform:translateX(0)}}}}
@keyframes hd-grow{{from{{opacity:0;transform:scaleX(0)}}to{{opacity:1;transform:scaleX(1)}}}}
@keyframes hd-up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
@keyframes hd-sheen{{0%{{transform:translateX(0)}}16%,100%{{transform:translateX({f(SH_TRAVEL)}px)}}}}
@keyframes hd-met{{0%{{opacity:0;transform:translate(0,0)}}.6%{{opacity:1}}4.6%{{opacity:0;transform:translate(var(--mx),var(--my))}}100%{{opacity:0;transform:translate(var(--mx),var(--my))}}}}
@media (prefers-reduced-motion:reduce){{
.hd-ch,.hd-cur,.hd-hl,.hd-rim,.hd-glow,.hd-halo,.hd-t1,.hd-t2,.hd-t3,.hd-ray,.hd-hz,.hd-sun,.hd-fin1,.hd-fin2,.hd-fin3,.hd-fin4,
.hd-L,.hd-gA,.hd-gB,.hd-E,.hd-B,.hd-Bg,.hd-rl,.hd-rr,.hd-tile,.hd-sheen,.hd-met,.hd-lg{{animation:none}}.hd-lg{{opacity:.6}}
.hd-ray{{stroke-dashoffset:0}}.hd-cur{{transform:translateX({f(len(MOTTO) * ADV)}px)}}.hd-st{{opacity:.6}}.hd-rim{{opacity:.45}}.hd-glow{{opacity:.75}}.hd-gA,.hd-gB,.hd-met{{opacity:0}}
}}
'''.strip().replace('\n', '')

aria = f'{NAME}. {TAGLINE}. «{MOTTO}»'
rules_svg = (f'<rect class="hd-rl" x="{f(BND_XL - RULE_GAP - RULE_W)}" y="{f(EY - ECAP / 2 - .5)}" width="{RULE_W}" height="1" fill="url(#hd-rule-l)"/>'
             f'<rect class="hd-rr" x="{f(BND_XR + BND_W + RULE_GAP)}" y="{f(EY - ECAP / 2 - .5)}" width="{RULE_W}" height="1" fill="url(#hd-rule-r)"/>'
             if REGLAS else '')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(aria)}">
<title>{escape(NAME + " · " + TAGLINE)}</title>
<defs>
<style>{css}</style>
<clipPath id="hd-panel"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<clipPath id="hd-above"><rect width="{W}" height="{HY + .5}"/></clipPath>
<linearGradient id="hd-sky" x1="0" y1="0" x2="0" y2="{HY}" gradientUnits="userSpaceOnUse">
<stop stop-color="#05030a"/><stop offset=".5" stop-color="#0a0614"/><stop offset=".82" stop-color="#160a2c"/><stop offset="1" stop-color="#2a0f4f"/></linearGradient>
<radialGradient id="hd-halo-g" cx="{CX}" cy="{HY - 30}" r="330" gradientUnits="userSpaceOnUse">
<stop stop-color="#7c3aed" stop-opacity=".42"/><stop offset=".45" stop-color="#6d28d9" stop-opacity=".16"/><stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient>
<linearGradient id="hd-sun-g" x1="0" y1="{SUN_TOP}" x2="0" y2="{HY}" gradientUnits="userSpaceOnUse">
<stop stop-color="#3b1a78"/><stop offset=".4" stop-color="#5b21b6"/><stop offset=".66" stop-color="#8b3cf0"/><stop offset=".86" stop-color="#c06cf6"/><stop offset="1" stop-color="#f0abfc"/></linearGradient>
<radialGradient id="hd-ring" cx="{CX}" cy="{HY}" r="{SUN_R + 46}" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#7c3aed" stop-opacity=".22"/><stop offset="{f(SUN_R / (SUN_R + 46), 3)}" stop-color="#a855f7" stop-opacity=".34"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<clipPath id="hd-slits">{sun_clip}</clipPath>
<linearGradient id="hd-floor-g" x1="0" y1="{HY}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
<stop stop-color="#1a0b35"/><stop offset=".55" stop-color="#0b0618"/><stop offset="1" stop-color="#05030a"/></linearGradient>
<linearGradient id="hd-fade" x1="0" y1="{HY}" x2="0" y2="{HY + 64}" gradientUnits="userSpaceOnUse">
<stop stop-color="#1a0b35"/><stop offset=".35" stop-color="#170a30" stop-opacity=".75"/><stop offset="1" stop-color="#120826" stop-opacity="0"/></linearGradient>
<linearGradient id="hd-bot" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#05030a" stop-opacity="0"/><stop offset="1" stop-color="#05030a" stop-opacity=".55"/></linearGradient>
<linearGradient id="hd-hzl" x1="0" x2="{W}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#e879f9" stop-opacity="0"/><stop offset=".3" stop-color="#c084fc" stop-opacity=".55"/><stop offset=".5" stop-color="#f5d0fe"/><stop offset=".7" stop-color="#c084fc" stop-opacity=".55"/><stop offset="1" stop-color="#e879f9" stop-opacity="0"/></linearGradient>
<radialGradient id="hd-hzglow" cx="{CX}" cy="{HY}" r="1" gradientTransform="translate({CX} {HY}) scale(420 20) translate(-{CX} -{HY})" gradientUnits="userSpaceOnUse">
<stop stop-color="#c084fc" stop-opacity=".5"/><stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>
<radialGradient id="hd-refl" cx="{CX}" cy="{HY}" r="1" gradientTransform="translate({CX} {HY}) scale(190 46) translate(-{CX} -{HY})" gradientUnits="userSpaceOnUse">
<stop stop-color="#c026d3" stop-opacity=".32"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<radialGradient id="hd-scrim" cx="{CX}" cy="{BY + BH / 2}" r="1" gradientTransform="translate({CX} {BY + BH / 2}) scale({f(BW / 2 + 70)} {BH / 2 + 34}) translate(-{CX} -{BY + BH / 2})" gradientUnits="userSpaceOnUse">
<stop offset=".55" stop-color="#05030a" stop-opacity=".78"/><stop offset="1" stop-color="#05030a" stop-opacity="0"/></radialGradient>
<linearGradient id="hd-name-g" x1="{f(nx0)}" y1="{f(ntop - 30)}" x2="{f(nx0 + nw)}" y2="{f(NAME_Y + 40)}" gradientUnits="userSpaceOnUse">
<stop stop-color="#f6eeff"/><stop offset=".35" stop-color="#e2c8ff"/><stop offset=".7" stop-color="#c58cfd"/><stop offset="1" stop-color="#a855f7"/></linearGradient>
<linearGradient id="hd-sheen-g" x1="0" x2="1" y1="0" y2="0">
<stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".62"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="hd-tail" x1="0" x2="1" y1="0" y2="0"><stop stop-color="#f5d0fe"/><stop offset=".25" stop-color="#e879f9" stop-opacity=".6"/><stop offset="1" stop-color="#a855f7" stop-opacity="0"/></linearGradient>
<radialGradient id="hd-cglow" cx=".5" cy=".5" r=".5"><stop stop-color="#c084fc" stop-opacity=".55"/><stop offset="1" stop-color="#c084fc" stop-opacity="0"/></radialGradient>
<filter id="hd-blur" x="{f(GX)}" y="{f(GY)}" width="{f(GW)}" height="{f(GH)}" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="7"/></filter>
<linearGradient id="hd-eye-g" x1="{f(eye['x'])}" x2="{f(eye['x'] + eye['width'])}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#f6eeff"/><stop offset=".55" stop-color="#e2cdff"/><stop offset="1" stop-color="#cfa8fd"/></linearGradient>
<linearGradient id="hd-rule-l" x1="0" x2="1"><stop stop-color="#a855f7" stop-opacity="0"/><stop offset="1" stop-color="#c084fc"/></linearGradient>
<linearGradient id="hd-rule-r" x1="0" x2="1"><stop stop-color="#c084fc"/><stop offset="1" stop-color="#a855f7" stop-opacity="0"/></linearGradient>
<linearGradient id="hd-border" x1="0" y1="0" x2="{W}" y2="{H}" gradientUnits="userSpaceOnUse"><stop stop-color="#4a2f7a"/><stop offset=".5" stop-color="#2a1a45"/><stop offset="1" stop-color="#45277a"/></linearGradient>
<linearGradient id="hd-top" x1="40" x2="920" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="#c084fc" stop-opacity="0"/><stop offset=".5" stop-color="#d8b4fe" stop-opacity=".45"/><stop offset="1" stop-color="#c084fc" stop-opacity="0"/></linearGradient>
<linearGradient id="hd-lema-g" x1="{f(MX)}" x2="{f(MX + motto['width'])}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="{LEMA_C[0]}"/><stop offset=".5" stop-color="{LEMA_C[1]}"/><stop offset="1" stop-color="{LEMA_C[2]}"/></linearGradient>
<linearGradient id="hd-lema-gw" x1="{f(MX)}" x2="{f(MX + motto['width'])}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
<stop stop-color="#7c3aed"/><stop offset="1" stop-color="#e879f9"/></linearGradient>
<mask id="hd-lmask" maskUnits="userSpaceOnUse" x="{f(MX - 2)}" y="{f(TBASE - 20)}" width="{f(motto['width'] + 4)}" height="26"><g fill="#fff">{''.join(char_svg)}</g></mask>
<filter id="hd-lblur" x="{f(MX - 20)}" y="{f(TBASE - 36)}" width="{f(motto['width'] + 40)}" height="56" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="5"/></filter>
<path id="hd-name" d="{name['d']}"/>
<clipPath id="hd-nclip"><use href="#hd-name"/></clipPath>
{letter_defs}
{tb['defs']}
</defs>
<g clip-path="url(#hd-panel)">
<rect width="{W}" height="{HY + 1}" fill="url(#hd-sky)"/>
<g class="hd-fin1"><rect class="hd-halo" width="{W}" height="{HY}" fill="url(#hd-halo-g)"/></g>
<g class="hd-fin3">{star_svg}{spark_svg}{const_svg}</g>
<g>{met_svg}</g>
<g class="hd-fin1"><circle class="hd-halo" cx="{CX}" cy="{HY}" r="{SUN_R + 46}" fill="url(#hd-ring)"/></g>
<g clip-path="url(#hd-above)"><g class="hd-sun"><circle cx="{CX}" cy="{HY}" r="{SUN_R}" fill="url(#hd-sun-g)" clip-path="url(#hd-slits)"/></g></g>
<rect y="{HY}" width="{W}" height="{FLOOR}" fill="url(#hd-floor-g)"/>
<g fill="none" stroke="#a855f7">
<g stroke-width="3" stroke-opacity=".14">{rays_glow}</g>
<g stroke-width="1" stroke-opacity=".55">{rays_core}</g>
<g class="hd-fin2"><g transform="translate(0 {HY})"><g class="hd-hl"><rect width="{W}" height="1" fill="none" stroke="none"/><g stroke-opacity=".14">{h_glow}</g><g stroke-opacity=".5">{h_core}</g></g></g></g>
</g>
<rect y="{HY}" width="{W}" height="66" fill="url(#hd-fade)"/>
<rect x="{CX - 190}" y="{HY}" width="380" height="50" fill="url(#hd-refl)"/>
<rect y="{H - 44}" width="{W}" height="44" fill="url(#hd-bot)"/>
<g class="hd-hz"><rect x="60" y="{HY - 20}" width="{W - 120}" height="40" fill="url(#hd-hzglow)"/><rect y="{HY - .6}" width="{W}" height="1.2" fill="url(#hd-hzl)"/></g>
<g>
{rules_svg}{band_svg}{glint_svg}
<g fill="url(#hd-eye-g)">{''.join(eye_main)}</g>
<g fill="#e879f9">{''.join(eye_dot)}</g>
</g>
<use href="#hd-name" class="hd-gB" fill="#7c3aed"/>
<use href="#hd-name" class="hd-gA" fill="#e879f9"/>
<g class="hd-fin4"><use href="#hd-name" class="hd-glow" fill="#9b4dff" filter="url(#hd-blur)"/></g>
<g fill="none" stroke="#05030a" stroke-width="7" stroke-linejoin="round" stroke-opacity=".5">{under}</g>
<g fill="url(#hd-name-g)">{fills}</g>
<g clip-path="url(#hd-nclip)"><g transform="translate({f(nx0 - SH_W - 70)} 0) skewX(-18)"><rect class="hd-sheen" x="0" y="{f(ntop - 20)}" width="{SH_W}" height="{f(name['cap_height'] + 44)}" fill="url(#hd-sheen-g)"/></g></g>
<g class="hd-tile">
<rect x="{f(BX - 70)}" y="{BY - 34}" width="{f(BW + 140)}" height="{BH + 68}" fill="url(#hd-scrim)"/>
<rect x="{f(BX)}" y="{BY}" width="{BW}" height="{BH}" rx="12" fill="#0d0819" fill-opacity=".96" stroke="#3b2566"/>
<rect class="hd-rim" x="{f(BX + 1)}" y="{BY + 1}" width="{BW - 2}" height="{BH - 2}" rx="11" fill="none" stroke="#c084fc"/>
<g fill="#e879f9">{prompt['svg']}</g>
<g class="hd-lg" filter="url(#hd-lblur)"><rect x="{f(MX - 2)}" y="{f(TBASE - 20)}" width="{f(motto['width'] + 4)}" height="26" fill="url(#hd-lema-gw)" mask="url(#hd-lmask)"/></g>
<rect x="{f(MX - 2)}" y="{f(TBASE - 20)}" width="{f(motto['width'] + 4)}" height="26" fill="url(#hd-lema-g)" mask="url(#hd-lmask)"/>
<g class="hd-cur"><rect x="{f(MX - 8)}" y="{f(TBASE - 26)}" width="{f(CUR_W + 18)}" height="41" fill="url(#hd-cglow)"/><rect x="{f(MX + 1)}" y="{f(TBASE - 16)}" width="{CUR_W}" height="21" rx="1.5" fill="#c084fc"/></g>
</g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="url(#hd-border)"/>
<rect x="40" y="1" width="880" height="1" fill="url(#hd-top)"/>
</svg>
'''

ruta = guardar('header.svg', svg)
print(f'{ruta}: {len(svg.encode()) / 1024:.1f} KB · lema escrito de {T0} s a {T_END:.2f} s · barra de {BW} px')
if BX < 20:
    print('AVISO: el lema es demasiado largo y la barra se sale de la cabecera; acórtalo o reduce MS.')
