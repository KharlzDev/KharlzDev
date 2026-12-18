#!/usr/bin/env python3
"""Genera assets/footer.svg: el pie del perfil (prefijo de ids: ft-).

Uso:  python3 src/footer/generar.py        (o python3 src/generar_todo.py para regenerarlo todo)

Textos: TITULO (frase grande) y LEMA (línea en mayúsculas). Si los cambias, actualiza también el texto
alternativo (alt) de la imagen en el README.md.

Escena: noche sobre el mar; un sol pequeño con rendijas se pone en el horizonte (cierra el amanecer de la
cabecera), su luz se refleja en el agua y las olas se mecen. Todo en bucle y solo con CSS; con «reducir
movimiento» queda quieto.
"""
import math, os, random, sys
from html import escape

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas'))
from comun import guardar  # noqa: E402
from text2path import outline  # noqa: E402
from textblock import layout  # noqa: E402

TITULO = 'Gracias por pasar por aquí'
LEMA = 'ENJOY THE PROCESS'

W, H = 960, 200
HZ = 140          # horizon line y
HL_Y, HL_SIZE = 79, 38
ML_Y, ML_SIZE, ML_TRACK = 111, 15, 5


def f1(v):
    s = f'{v:.1f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


# ---------------------------------------------------------------- text
spec = {
    'prefix': 'ft',
    'fonts': {'h': {'font': 'sans', 'weight': 600, 'opsz': 32, 'size': HL_SIZE},
              'm': {'font': 'mono', 'weight': 400, 'size': ML_SIZE}},
    'lines': [
        {'id': 'ml', 'text': LEMA, 'style': 'm', 'x': 480, 'y': ML_Y, 'anchor': 'middle',
         'tracking': ML_TRACK},
    ]}
tb = layout(spec)
if tb['missing']:
    sys.exit(f'La fuente no tiene estos caracteres: {" ".join(tb["missing"])}. Cámbialos en el texto.')
# headline: one absolute-coordinate path, so a userSpaceOnUse gradient spans the whole line
hl = outline(TITULO, weight=600, opsz=32, size=HL_SIZE, x=480, y=HL_Y, anchor='middle', decimals=1)
ml = tb['lines']['ml'][0]
hx0, hx1 = hl['x_start'], hl['x_start'] + hl['width']
if hl['width'] > W - 120:
    sys.exit(f'TITULO es demasiado largo para el pie ({hl["width"]:.0f} px): acórtalo.')
mx0, mx1 = ml['x'], ml['x'] + ml['width']


# ---------------------------------------------------------------- waves
def crest_pts(y0, comps, x0=-90, x1=1050, step=30):
    pts, x = [], x0
    while x <= x1 + 1e-6:
        y = y0 + sum(a * math.sin(2 * math.pi * x / l + p) for a, l, p in comps)
        pts.append((x, y)); x += step
    return pts


def catmull(pts):
    d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{f1(c1[0])} {f1(c1[1])} {f1(c2[0])} {f1(c2[1])} {f1(p2[0])} {f1(p2[1])}'
    return d


WAVES = [  # id, mean y, components (amp, wavelength, phase), lit-top colour, crest peak opacity, width, anim
    ('w1', HZ + 8, [(1.8, 150, 0.3), (0.8, 67, 1.1)], '#25134a', .55, 1, 'ft-wa'),
    ('w2', HZ + 22, [(3.4, 230, 2.0), (1.2, 97, 0.4)], '#21113f', .75, 1.2, 'ft-wb'),
    ('w3', HZ + 38, [(5.0, 330, 4.1), (1.6, 140, 2.6)], '#1c0e36', 1, 1.6, 'ft-wc'),
]

# ---------------------------------------------------------------- stars
rnd = random.Random(7)
SPARKLES = [  # x, y, R, colour, anim class
    (118, 44, 9, '#d8b4fe', 'ft-sa'),
    (846, 60, 11, '#e879f9', 'ft-sb'),
    (184, 122, 6, '#c084fc', 'ft-sc'),
    (752, 26, 6, '#d8b4fe', 'ft-sc ft-dl3'),
    (904, 116, 5, '#c084fc', 'ft-sa ft-dl2'),
]
text_box = (hx0 - 26, 38, hx1 + 26, ML_Y + 10)


def ok(x, y, pts, mind):
    if text_box[0] < x < text_box[2] and text_box[1] < y < text_box[3]:
        return False
    if abs(x - 480) < 330 and y > HZ - 22:   # keep the glow above the horizon clean
        return False
    for (sx, sy, *_r) in SPARKLES:
        if math.hypot(x - sx, y - sy) < 26:
            return False
    return all(math.hypot(x - p[0], y - p[1]) >= mind for p in pts)


stars, tries = [], 0
while len(stars) < 34 and tries < 20000:
    tries += 1
    x, y = rnd.uniform(22, 938), rnd.uniform(14, HZ - 8)
    if ok(x, y, stars, 46):
        stars.append((x, y))
dust, tries = [], 0
while len(dust) < 16 and tries < 20000:
    tries += 1
    x, y = rnd.uniform(16, 944), rnd.uniform(10, HZ - 6)
    if ok(x, y, stars + dust, 22):
        dust.append((x, y))

# ---------------------------------------------------------------- svg
o = []
A = o.append
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
  f'aria-label="{escape(TITULO)}. {escape(LEMA.capitalize())}.">')
A(f'<title>KharlzDev · {escape(TITULO)}</title>')
A('<defs>')
A(tb['defs'])
A(f'<clipPath id="ft-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17"/></clipPath>')
A('<linearGradient id="ft-bg" x1="0" y1="0" x2="0" y2="1">'
  '<stop offset="0" stop-color="#0b0714"/><stop offset=".7" stop-color="#0e081b"/>'
  '<stop offset="1" stop-color="#05030a"/></linearGradient>')
A('<radialGradient id="ft-sky">'
  '<stop offset="0" stop-color="#a855f7" stop-opacity=".36"/>'
  '<stop offset=".4" stop-color="#7c3aed" stop-opacity=".14"/>'
  '<stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient>')
A('<linearGradient id="ft-haze" x1="0" y1="0" x2="0" y2="1">'
  '<stop offset="0" stop-color="#1a0d33" stop-opacity="0"/><stop offset="1" stop-color="#1f1040" stop-opacity=".75"/>'
  '</linearGradient>')
A('<radialGradient id="ft-bloom">'
  '<stop offset="0" stop-color="#f5d0fe"/>'
  '<stop offset=".35" stop-color="#e879f9" stop-opacity=".45"/>'
  '<stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>')
A(f'<radialGradient id="ft-refl" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
  f'gradientTransform="matrix(290 0 0 54 480 {HZ})">'
  '<stop offset="0" stop-color="#c084fc" stop-opacity=".42"/>'
  '<stop offset=".45" stop-color="#7c3aed" stop-opacity=".16"/>'
  '<stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient>')
A('<linearGradient id="ft-hz" gradientUnits="userSpaceOnUse" x1="30" y1="0" x2="930" y2="0">'
  '<stop offset="0" stop-color="#a855f7" stop-opacity="0"/>'
  '<stop offset=".26" stop-color="#a855f7" stop-opacity=".5"/>'
  '<stop offset=".5" stop-color="#f3e8ff"/>'
  '<stop offset=".74" stop-color="#a855f7" stop-opacity=".5"/>'
  '<stop offset="1" stop-color="#a855f7" stop-opacity="0"/></linearGradient>')
A(f'<linearGradient id="ft-tx" gradientUnits="userSpaceOnUse" x1="{f1(hx0)}" y1="{HL_Y - 34}" '
  f'x2="{f1(hx1)}" y2="{HL_Y + 8}">'
  '<stop offset="0" stop-color="#f3e8ff"/><stop offset=".38" stop-color="#e2c8fd"/>'
  '<stop offset=".72" stop-color="#c084fc"/><stop offset="1" stop-color="#a855f7"/></linearGradient>')
for (wid, y0, comps, lit, peak, sw, cls) in WAVES:
    top = y0 - sum(a for a, _l, _p in comps)
    A(f'<linearGradient id="ft-f{wid[1]}" gradientUnits="userSpaceOnUse" x1="0" y1="{f1(top)}" x2="0" y2="{f1(top + 20)}">'
      f'<stop offset="0" stop-color="{lit}"/><stop offset=".55" stop-color="#0e0820"/>'
      f'<stop offset="1" stop-color="#07040e"/></linearGradient>')
    A(f'<linearGradient id="ft-c{wid[1]}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="960" y2="0">'
      f'<stop offset="0" stop-color="#7c3aed" stop-opacity="0"/>'
      f'<stop offset=".22" stop-color="#a855f7" stop-opacity="{peak * .45:.2f}"/>'
      f'<stop offset=".5" stop-color="#e9d5ff" stop-opacity="{peak}"/>'
      f'<stop offset=".78" stop-color="#a855f7" stop-opacity="{peak * .45:.2f}"/>'
      f'<stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></linearGradient>')
A('<radialGradient id="ft-glint"><stop offset="0" stop-color="#fbf7ff"/>'
  '<stop offset=".4" stop-color="#e9d5ff" stop-opacity=".75"/>'
  '<stop offset="1" stop-color="#c084fc" stop-opacity="0"/></radialGradient>')
A('<linearGradient id="ft-div" x1="0" y1="0" x2="1" y2="0">'
  '<stop offset="0" stop-color="#a855f7" stop-opacity="0"/><stop offset="1" stop-color="#c084fc" stop-opacity=".8"/></linearGradient>')
A('<linearGradient id="ft-div2" x1="1" y1="0" x2="0" y2="0">'
  '<stop offset="0" stop-color="#a855f7" stop-opacity="0"/><stop offset="1" stop-color="#c084fc" stop-opacity=".8"/></linearGradient>')
A('<linearGradient id="ft-rimg" x1="0" y1="0" x2="1" y2="0">'
  '<stop offset="0" stop-color="#7c3aed" stop-opacity=".1"/><stop offset=".5" stop-color="#c084fc"/>'
  '<stop offset="1" stop-color="#7c3aed" stop-opacity=".1"/></linearGradient>')
A('<radialGradient id="ft-halo"><stop offset="0" stop-color="#e879f9" stop-opacity=".55"/>'
  '<stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>')
SUN_R, SUN_CY = 25, HZ + 3
SUN_TOP = SUN_CY - SUN_R
cuts = [(HZ - 4.6, HZ - 2.7), (HZ - 10.2, HZ - 8.8), (HZ - 15.2, HZ - 14.3)]   # slits, thinner upwards
bands, y = [], HZ + .5
for a, b in cuts:
    bands.append((b, y)); y = a
bands.append((SUN_TOP - 1, y))
A('<clipPath id="ft-slits">' + ''.join(f'<rect x="{480 - SUN_R - 1}" y="{f1(a)}" width="{2 * SUN_R + 2}" height="{f1(b - a)}"/>'
                                      for a, b in bands) + '</clipPath>')
A(f'<linearGradient id="ft-sun" gradientUnits="userSpaceOnUse" x1="0" y1="{SUN_TOP}" x2="0" y2="{HZ}">'
  '<stop stop-color="#5b21b6"/><stop offset=".45" stop-color="#8b3cf0"/><stop offset=".8" stop-color="#c06cf6"/>'
  '<stop offset="1" stop-color="#f0abfc"/></linearGradient>')
A(f'<radialGradient id="ft-sunhalo" gradientUnits="userSpaceOnUse" cx="480" cy="{HZ}" r="{SUN_R + 26}">'
  f'<stop offset="{SUN_R / (SUN_R + 26):.3f}" stop-color="#a855f7" stop-opacity=".3"/>'
  '<stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>')
A(f'<linearGradient id="ft-border" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}">'
  '<stop stop-color="#4a2f7a"/><stop offset=".5" stop-color="#2a1a45"/><stop offset="1" stop-color="#45277a"/></linearGradient>')
A('<linearGradient id="ft-top" gradientUnits="userSpaceOnUse" x1="40" x2="920" y1="0" y2="0">'
  '<stop stop-color="#c084fc" stop-opacity="0"/><stop offset=".5" stop-color="#d8b4fe" stop-opacity=".45"/>'
  '<stop offset="1" stop-color="#c084fc" stop-opacity="0"/></linearGradient>')
A('<path id="ft-spk" d="M0-10Q1.3-1.3 10 0Q1.3 1.3 0 10Q-1.3 1.3-10 0Q-1.3-1.3 0-10Z"/>')
A('<style>'
  '.ft-tw{animation:ft-tw 4.6s ease-in-out infinite}'
  '.ft-tw2{animation:ft-tw 6.2s ease-in-out infinite}'
  '@keyframes ft-tw{0%,100%{opacity:.2}50%{opacity:1}}'
  '.ft-sa,.ft-sb,.ft-sc,.ft-bl,.ft-gl{transform-box:fill-box;transform-origin:center}'
  '.ft-sa{animation:ft-sp 5.4s ease-in-out infinite}'
  '.ft-sb{animation:ft-sp 7s ease-in-out infinite;animation-delay:-2.1s}'
  '.ft-sc{animation:ft-sp 4.4s ease-in-out infinite;animation-delay:-1.3s}'
  '@keyframes ft-sp{0%,100%{transform:scale(.62);opacity:.5}50%{transform:scale(1);opacity:1}}'
  '.ft-hz{animation:ft-br 6s ease-in-out infinite}'
  '@keyframes ft-br{0%,100%{opacity:.72}50%{opacity:1}}'
  '.ft-bl{animation:ft-bl 8s ease-in-out infinite}'
  '@keyframes ft-bl{0%,100%{opacity:.6;transform:scaleX(.9)}50%{opacity:1;transform:scaleX(1.05)}}'
  '.ft-wa{animation:ft-wa 11s ease-in-out infinite}'
  '.ft-wb{animation:ft-wb 9s ease-in-out infinite}'
  '.ft-wc{animation:ft-wc 12s ease-in-out infinite}'
  '@keyframes ft-wa{0%,100%{transform:translate(0,0)}50%{transform:translate(-20px,.6px)}}'
  '@keyframes ft-wb{0%,100%{transform:translate(0,0)}50%{transform:translate(16px,-.8px)}}'
  '@keyframes ft-wc{0%,100%{transform:translate(0,0)}50%{transform:translate(-26px,1.2px)}}'
  '.ft-gl{animation:ft-gl 4.8s ease-in-out infinite}'
  '@keyframes ft-gl{0%,100%{opacity:.35;transform:scaleX(.8)}50%{opacity:1;transform:scaleX(1.08)}}'
  '.ft-rim{animation:ft-rim 8s ease-in-out infinite}'
  '@keyframes ft-rim{0%,100%{opacity:.18}50%{opacity:.6}}'
  # stagger classes last, so no later `animation` shorthand resets their delay
  '.ft-dl1{animation-delay:-.8s}.ft-dl2{animation-delay:-1.9s}.ft-dl3{animation-delay:-3.1s}'
  '.ft-dl4{animation-delay:-4.2s}.ft-dl5{animation-delay:-5.3s}'
  '@media (prefers-reduced-motion:reduce){'
  '.ft-tw,.ft-tw2,.ft-sa,.ft-sb,.ft-sc,.ft-hz,.ft-bl,.ft-wa,.ft-wb,.ft-wc,.ft-gl,.ft-rim{animation:none}'
  '.ft-tw,.ft-tw2{opacity:.75}.ft-gl{opacity:.7}.ft-rim{opacity:.35}}'
  '</style>')
A('</defs>')

# panel
A(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#ft-bg)"/>')
A('<g clip-path="url(#ft-clip)">')
A(f'<rect x="0" y="{HZ - 36}" width="{W}" height="36" fill="url(#ft-haze)"/>')
A(f'<ellipse cx="480" cy="{HZ}" rx="470" ry="118" fill="url(#ft-sky)"/>')
# stars
for (x, y) in dust:
    A(f'<circle cx="{f1(x)}" cy="{f1(y)}" r=".6" fill="#d8b4fe" opacity="{rnd.choice([.3, .4, .5])}"/>')
for i, (x, y) in enumerate(stars):
    r = rnd.choice([.7, .8, .9, 1, 1.1, 1.3, 1.5])
    col = rnd.choice(['#f3e8ff', '#f3e8ff', '#d8b4fe', '#e9d5ff', '#e879f9'])
    base = rnd.choice([.45, .6, .75, .9])
    if i % 3 == 0:
        cls = f' class="ft-tw ft-dl{i % 5 + 1}"'
    elif i % 3 == 1:
        cls = f' class="ft-tw2 ft-dl{(i * 2) % 5 + 1}"'
    else:
        cls = ''
    A(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" fill="{col}" opacity="{base}"{cls}/>')
for (x, y, R, col, cls) in SPARKLES:
    A(f'<g transform="translate({x} {y})"><g class="{cls}">'
      f'<circle r="{f1(R * 1.6)}" fill="url(#ft-halo)" opacity=".7"/>'
      f'<use href="#ft-spk" fill="{col}" transform="scale({R / 10:g})"/></g></g>')
A(f'<g class="ft-bl"><circle cx="480" cy="{HZ}" r="{SUN_R + 26}" fill="url(#ft-sunhalo)"/></g>')
A(f'<circle cx="480" cy="{SUN_CY}" r="{SUN_R}" fill="url(#ft-sun)" clip-path="url(#ft-slits)"/>')
# sea: dark layered waves, each with a lit top and a crest line that is brightest under the glow
for (wid, y0, comps, lit, peak, sw, cls) in WAVES:
    d = catmull(crest_pts(y0, comps)) + f'V{H + 6}H-90Z'
    glow = '' if wid == 'w1' else (f'<path d="{catmull(crest_pts(y0, comps))}" fill="none" stroke="url(#ft-c{wid[1]})" '
                                  f'stroke-width="{sw * 4:g}" opacity=".16"/>')
    A(f'<g class="{cls}"><path d="{d}" fill="url(#ft-f{wid[1]})" stroke="url(#ft-c{wid[1]})" stroke-width="{sw}"/>{glow}</g>')
# light of the horizon reflected on the water
A(f'<rect x="0" y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#ft-refl)"/>')
glints = [(4, 52, -3), (8, 22, 12), (12, 30, -14), (16, 70, -5), (21, 34, 12), (28, 96, -2), (35, 46, -16),
          (43, 128, 4), (52, 68, 14)]
for i, (dy, w, dx) in enumerate(glints):
    A(f'<ellipse class="ft-gl ft-dl{i % 5 + 1}" cx="{480 + dx}" cy="{HZ + dy}" rx="{w / 2:g}" ry="1.4" '
      f'fill="url(#ft-glint)" opacity=".9"/>')
# horizon glow + line
A(f'<ellipse class="ft-bl" cx="480" cy="{HZ}" rx="240" ry="7" fill="url(#ft-bloom)"/>')
A(f'<path class="ft-hz" d="M30 {HZ}H930" stroke="url(#ft-hz)" stroke-width="1.2"/>')
A(f'<ellipse class="ft-hz" cx="480" cy="{HZ}" rx="70" ry="1.8" fill="url(#ft-glint)"/>')
A('</g>')

# headline
A(f'<path d="{hl["d"]}" fill="url(#ft-tx)"/>')
# mono line + flanking sparkles and hairlines
gap = 20
A(f'<g fill="#cbb8ec">{ml["svg"]}</g>')
cy = ML_Y - 5.5
for sx, sgn in ((mx0 - gap, -1), (mx1 + gap, 1)):
    A(f'<g transform="translate({f1(sx)} {f1(cy)})"><g class="ft-sc"><use href="#ft-spk" fill="#e879f9" transform="scale(.55)"/></g></g>')
    x_a = sx + sgn * 14
    x_b = x_a + sgn * 70
    grad = 'url(#ft-div)' if sgn < 0 else 'url(#ft-div2)'
    A(f'<rect x="{f1(min(x_a, x_b))}" y="{f1(cy - .5)}" width="70" height="1" fill="{grad}"/>')

# border
A(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="url(#ft-border)"/>')
A('<rect x="40" y="1" width="880" height="1" fill="url(#ft-top)"/>')
A(f'<rect class="ft-rim" x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="17" fill="none" stroke="url(#ft-rimg)"/>')
A('</svg>')

svg = ''.join(o)
ruta = guardar('footer.svg', svg)
print(f'{ruta}: {len(svg.encode()) / 1024:.1f} KB')
