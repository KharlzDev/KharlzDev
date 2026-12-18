#!/usr/bin/env python3
"""Genera assets/sobre-mi.svg: la tarjeta «Sobre mí» como una terminal (prefijo de ids: ab-).

Uso:  python3 src/sobre-mi/generar.py      (o python3 src/generar_todo.py para regenerarlo todo)

Textos: SENT (las tres frases de «cat sobre-mi.txt») y LEMA (salida de «echo $LEMA»); los comandos están en
`spec`. Si cambias algo, actualiza también el texto alternativo (alt) de la imagen en el README.md.

Animación en bucle de C = 22 s (solo CSS; con «reducir movimiento» se ve la sesión completa, quieta):
se escriben los comandos letra a letra, aparecen sus salidas, se mantiene ~15 s para leerla, se escribe
«clear», la pantalla se vacía y vuelve a empezar.
"""
import os, re, sys
from html import escape

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas'))
from comun import guardar  # noqa: E402
from textblock import layout  # noqa: E402

# ---------------------------------------------------------------- layout
W = 960
TB = 46            # title-bar height
X0 = 40            # left edge of terminal text
FS = 15            # mono size -> 9 px per cell
CW = 9.0
LEAD = 27          # line pitch inside a group
GAP = 13           # extra space between command groups
Y1 = 88            # first baseline

ys = {}
y = Y1
ys['c1'] = y; y += LEAD
ys['o1'] = y; y += LEAD + GAP
ys['c2'] = y; y += LEAD
ys['s1'] = y; y += LEAD
ys['s2'] = y; y += LEAD
ys['s3'] = y; y += LEAD + GAP
ys['c3'] = y; y += LEAD
ys['o3'] = y; y += LEAD + GAP
ys['c4'] = y
H = ys['c4'] + 4 + 31  # cursor bottom + padding (matches the top gap)

SENT = ['Aprendo desarrollo de software creando proyectos y probando distintas tecnologías.',
        'Me interesan el backend, las aplicaciones web y las herramientas que resuelven problemas reales.',
        'Disfruto mejorar paso a paso: entender el problema, construir una solución y seguir aprendiendo.']
LEMA = 'Enjoy the process'

# palette
VOID, INK, INK2, LINE, LINE2 = '#05030a', '#0b0714', '#120a20', '#2a1a45', '#3b2566'
V700, V600, P500, P400, P300 = '#6d28d9', '#7c3aed', '#a855f7', '#c084fc', '#d8b4fe'
LILAC, MUTED, FUCH = '#f3e8ff', '#a99bc4', '#e879f9'

LEMA_C = ('#f3e8ff', '#c084fc', '#e879f9')
PX = X0 + 4 * CW   # command column (after "~ ❯ ")

# ---------------------------------------------------------------- glyphs
spec = {
    'prefix': 'ab',
    'fonts': {'m': {'font': 'mono', 'weight': 400, 'size': FS},
              'b': {'font': 'mono', 'weight': 700, 'size': FS}},
    'lines': [
        {'id': 'tilde', 'text': '~', 'style': 'm', 'x': X0, 'y': 0},
        {'id': 'chev', 'text': '❯', 'style': 'b', 'x': X0 + 2 * CW, 'y': 0},
        {'id': 'c1', 'text': 'whoami', 'style': 'b', 'x': PX, 'y': 0},
        {'id': 'c2', 'text': 'cat sobre-mi.txt', 'style': 'b', 'x': PX, 'y': 0},
        {'id': 'c3', 'text': 'echo $LEMA', 'style': 'b', 'x': PX, 'y': 0},
        {'id': 'o1', 'text': 'KharlzDev', 'style': 'b', 'x': X0, 'y': 0},
        {'id': 'bul', 'text': '▸', 'style': 'b', 'x': X0, 'y': 0},
        {'id': 's1', 'text': SENT[0], 'style': 'm', 'x': X0 + 2 * CW, 'y': 0},
        {'id': 's2', 'text': SENT[1], 'style': 'm', 'x': X0 + 2 * CW, 'y': 0},
        {'id': 's3', 'text': SENT[2], 'style': 'm', 'x': X0 + 2 * CW, 'y': 0},
        {'id': 'o3', 'text': LEMA, 'style': 'b', 'x': X0, 'y': 0},
        {'id': 'c4', 'text': 'clear', 'style': 'b', 'x': PX, 'y': 0},
        {'id': 'title', 'text': 'kharlz@dev: ~', 'style': 'm', 'x': 0, 'y': 0},
        {'id': 'spark', 'text': '✦', 'style': 'b', 'x': 0, 'y': 0},
    ]}
tb = layout(spec)
if tb['missing']:
    sys.exit(f'La fuente no tiene estos caracteres: {" ".join(tb["missing"])}. Cámbialos en el texto.')
L = {k: v[0] for k, v in tb['lines'].items()}
for k in ('s1', 's2', 's3'):
    right = L[k]['x'] + L[k]['width']
    if right > W - 28:
        sys.exit(f'La frase {k} es demasiado larga para la terminal (acaba en x={right:.0f}; máximo {W - 28}): acórtala.')
    print(f'{k}: acaba en x={right:.1f} (margen derecho {W - right:.1f})')


def _fmt(v):
    t = f'{v:.2f}'.rstrip('0').rstrip('.')
    if t in ('', '-0'):
        return '0'
    if t.startswith('0.'):
        return t[1:]
    if t.startswith('-0.'):
        return '-' + t[2:]
    return t


def minify_d(d):
    """Absolute M/L/H/V/Q/C/Z path data -> relative commands with compact numbers (exact, no drift)."""
    toks = re.findall(r'[MLHVQCZ]|-?(?:\d+\.?\d*|\.\d+)', d)
    assert ''.join(re.findall(r'[A-Za-z]', d)).upper() == ''.join(re.findall(r'[A-Za-z]', d)), d[:60]
    nargs = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'Q': 4, 'C': 6}
    i, cmd, cx, cy, sx, sy, segs = 0, None, 0.0, 0.0, 0.0, 0.0, []
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd == 'Z':
                segs.append(('z', [])); cx, cy = sx, sy
                continue
        elif cmd == 'M':
            cmd = 'L'
        v = [float(x) for x in toks[i:i + nargs[cmd]]]; i += nargs[cmd]
        if cmd == 'M':
            segs.append(('m', [v[0] - cx, v[1] - cy]) if segs else ('M', v)); cx, cy = sx, sy = v[0], v[1]
        elif cmd == 'L':
            segs.append(('l', [v[0] - cx, v[1] - cy])); cx, cy = v
        elif cmd == 'H':
            segs.append(('h', [v[0] - cx])); cx = v[0]
        elif cmd == 'V':
            segs.append(('v', [v[0] - cy])); cy = v[0]
        elif cmd == 'Q':
            segs.append(('q', [v[0] - cx, v[1] - cy, v[2] - cx, v[3] - cy])); cx, cy = v[2], v[3]
        elif cmd == 'C':
            segs.append(('c', [v[0] - cx, v[1] - cy, v[2] - cx, v[3] - cy, v[4] - cx, v[5] - cy])); cx, cy = v[4], v[5]
    out, last, prev = '', None, None
    for letter, nums in segs:
        if letter != last or letter in 'Mmz':
            out += letter; prev = None; last = letter
        for x in nums:
            f = _fmt(round(x, 2))
            if prev is not None and not f.startswith('-') and not (f.startswith('.') and '.' in prev):
                out += ' '
            out += f; prev = f
    return out


def n(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def glyph_uses(key, dx=0.0, cls=None, names=None):
    """<use> per visible char, y omitted (baseline set by the parent group).
    names: optional per-character animation-name (per-cycle visibility keyframes)."""
    out = []
    for i, c in enumerate(L[key]['chars']):
        if not c['use']:
            continue
        href = re.search(r'href="#([^"]+)"', c['use']).group(1)
        attrs = f'href="#{href}" x="{n(c["x"] + dx)}"'
        if cls:
            attrs += f' class="{cls}"'
        if names is not None:
            attrs += f' style="animation-name:{names[i]}"'
        out.append(f'<use {attrs}/>')
    return ''.join(out)


# ---------------------------------------------------------------- timeline (seconds)
BASE = 1 / 18
JIT = [1.0, .8, 1.25, .9, 1.1, .75, 1.3, .95, 1.05, .85, 1.2, .9, 1.0, 1.15, .8, 1.1]


def type_times(text, t0):
    ts, t = [], t0
    for i, ch in enumerate(text):
        if i:
            t += BASE * JIT[i % len(JIT)] * (1.35 if text[i - 1] == ' ' else 1.0)
        ts.append(t)
    return ts


ENTER = 0.34      # pause after the last typed char before output
WAIT = 0.36       # prompt shown -> first keystroke
NEXT = 0.30       # last output line -> next prompt
STAG = 0.12       # output stagger

# The whole session loops, so visitors who scroll down later still see it type:
# type everything (~5.5 s) -> hold for reading -> type "clear" -> screen clears -> start again.
C = 22.0          # cycle length (s)

T = {}
T['p1'] = 0.30
T['k1'] = type_times('whoami', T['p1'] + WAIT)
T['o1'] = T['k1'][-1] + ENTER
T['p2'] = T['o1'] + NEXT
T['k2'] = type_times('cat sobre-mi.txt', T['p2'] + WAIT)
T['o2'] = [T['k2'][-1] + ENTER + i * STAG for i in range(3)]
T['p3'] = T['o2'][-1] + NEXT
T['k3'] = type_times('echo $LEMA', T['p3'] + WAIT)
T['o3'] = T['k3'][-1] + ENTER
T['p4'] = T['o3'] + 0.42
T['k4'] = type_times('clear', C - 1.12)          # starts typing "clear" after the reading hold
T['e4'] = T['k4'][-1] + 0.30                     # Enter
T['clr'] = T['e4'] + 0.04                        # the screen clears
print('tiempos (s):', {k: (round(v, 2) if isinstance(v, float) else [round(x, 2) for x in v]) for k, v in T.items()})
print(f'tiempo de lectura: {T["k4"][0] - T["p4"]:.1f} s; pantalla vacía antes de volver a escribir: {C - T["clr"] + T["p1"]:.2f} s')


def pct(t):
    s = f'{max(0.0, min(100.0, t / C * 100)):.3f}'.rstrip('0').rstrip('.')
    return s or '0'


KF = []


def vis(t_on, t_off, fade_in=0.03, fade_out=0.12, move=False):
    """Per-cycle visibility keyframes: hidden until t_on, shown t_on+fade_in .. t_off, hidden after t_off+fade_out."""
    name = f'ab-v{len(KF)}'
    # CSS merges keyframes that share an offset (it does not make a jump), so a 0 s fade would turn into
    # a slow ramp across the whole neighbouring interval. Keep every edge at least 10 ms long.
    fade_in, fade_out = max(fade_in, 0.01), max(fade_out, 0.01)
    hid = 'opacity:0' + (';transform:translateY(6px)' if move else '')
    on = 'opacity:1' + (';transform:translateY(0)' if move else '')
    off = 'opacity:0' + (';transform:translateY(0)' if move else '')
    KF.append(f'@keyframes {name}{{0%,{pct(t_on)}%{{{hid}}}{pct(t_on + fade_in)}%,{pct(t_off)}%{{{on}}}'
              f'{pct(t_off + fade_out)}%,100%{{{off}}}}}')
    return name

# ---------------------------------------------------------------- pieces
CUR_W, CUR_TOP, CUR_H = 4.5, -14.5, 18.8   # ▌ geometry of Adwaita Mono at 15 px


CLR = T['clr']


def prompt(key, t):
    return (f'<g class="ab-a" style="animation-name:{vis(t, CLR, fade_in=0.14)}">'
            f'<g fill="{MUTED}">{glyph_uses("tilde")}</g>'
            f'<g fill="{P400}">{glyph_uses("chev")}</g></g>')


def typed(key, times, cls='ab-a'):
    """Per-character visibility: each glyph appears at its keystroke and stays until the screen clears."""
    names = [vis(t, CLR, fade_in=0.03) for t in times]
    return glyph_uses(key, cls=cls, names=names)


def cursor_moving(idx, p_t, key_times, enter_t):
    """Cursor visible from prompt time to Enter; jumps one cell per keystroke (per-cycle keyframes)."""
    name = f'ab-mv{idx}'
    end_x = n(len(key_times) * CW)
    frames = [f'0%{{opacity:0;transform:translateX(0)}}', f'{pct(p_t)}%{{opacity:1;transform:translateX(0)}}']
    for i, t in enumerate(key_times):
        frames.append(f'{pct(t)}%{{opacity:1;transform:translateX({n((i + 1) * CW)}px)}}')
    frames.append(f'{pct(enter_t)}%,100%{{opacity:0;transform:translateX({end_x}px)}}')
    KF.append(f'@keyframes {name}{{{"".join(frames)}}}')
    return (f'<rect class="ab-a ab-ac ab-mc" style="animation-name:{name}" x="{n(PX)}" y="{CUR_TOP}" '
            f'width="{CUR_W}" height="{CUR_H}" rx="1" fill="{P400}"/>')


def line(key_y, inner):
    return f'<g transform="translate(0 {key_y})">{inner}</g>'


def output(t_on, inner):
    return f'<g class="ab-a ab-ao" style="animation-name:{vis(t_on, CLR, fade_in=0.36, move=True)}">{inner}</g>'


body = []

# group 1 ---------------------------------------------------------------
cur = cursor_moving(1, T['p1'], T['k1'], T['o1'])
body.append(line(ys['c1'], prompt('c1', T['p1']) + f'<g fill="{P300}">{typed("c1", T["k1"])}</g>' + cur))
body.append(output(T['o1'], line(ys['o1'], f'<g fill="{LILAC}">{glyph_uses("o1")}</g>')))

# group 2 ---------------------------------------------------------------
cur = cursor_moving(2, T['p2'], T['k2'], T['o2'][0])
k2 = T['k2']
uses = re.findall(r'<use [^>]+/>', typed('c2', k2))
# split colours: "cat" purple-300, path lilac
c2_html = f'<g fill="{P300}">{"".join(uses[:3])}</g><g fill="{LILAC}">{"".join(uses[3:])}</g>'
path_x0 = PX + 4 * CW
path_x1 = PX + 16 * CW
underline = (f'<rect class="ab-a" style="animation-name:{vis(k2[-1] + 0.12, CLR, fade_in=0.3)}" x="{n(path_x0)}" y="3" '
             f'width="{n(path_x1 - path_x0)}" height="1" fill="{P300}" opacity=".55"/>')
body.append(line(ys['c2'], prompt('c2', T['p2']) + c2_html + underline + cur))
for i, k in enumerate(('s1', 's2', 's3')):
    body.append(output(T['o2'][i], line(ys[k],
        f'<g fill="{P500}" transform="translate(44.5 -5.05) scale(1.4) translate(-44.5 5.05)">{glyph_uses("bul")}</g>'
        f'<g fill="#e7dcf7">{glyph_uses(k)}</g>')))

# group 3 ---------------------------------------------------------------
cur = cursor_moving(3, T['p3'], T['k3'], T['o3'])
c3 = re.findall(r'<use [^>]+/>', typed('c3', T['k3']))
c3_html = f'<g fill="{P300}">{"".join(c3[:4])}</g><g fill="{FUCH}">{"".join(c3[4:])}</g>'
body.append(line(ys['c3'], prompt('c3', T['p3']) + c3_html + cur))
lema_w = L['o3']['width']
spx = X0 + lema_w + CW
lema_spark = (f'<g class="ab-sp" fill="{FUCH}"><use href="#ab-g-b-uni2726" x="{n(spx)}" '
              f'transform="translate({n(spx + 4.5)} -5) scale(1.25) translate({n(-spx - 4.5)} 5)"/></g>')
body.append(output(T['o3'], line(ys['o3'], lema_spark +
                 f'<g class="ab-gl" filter="url(#ab-blur)"><rect x="{n(X0 - 1)}" y="-16" width="{n(lema_w + 2)}" '
                 f'height="22" fill="url(#ab-lemg)" clip-path="url(#ab-lc)"/></g>'
                 f'<rect x="{n(X0 - 1)}" y="-16" width="{n(lema_w + 2)}" height="22" fill="url(#ab-lema)" '
                 f'clip-path="url(#ab-lc)"/>')))

# group 4: final prompt, blinking cursor during the reading hold, then "clear" is typed -----
cur4 = cursor_moving(4, T['k4'][0] - 0.012, T['k4'], T['e4'])
blink = (f'<g class="ab-a" style="animation-name:{vis(T["p4"] + 0.1, T["k4"][0] - 0.022, fade_in=0.01, fade_out=0.01)}">'
         f'<g class="ab-bl" fill="{P400}">'
         f'<rect x="{n(PX)}" y="{CUR_TOP}" width="{CUR_W}" height="{CUR_H}" rx="1" filter="url(#ab-blur2)" opacity=".9"/>'
         f'<rect x="{n(PX)}" y="{CUR_TOP}" width="{CUR_W}" height="{CUR_H}" rx="1"/></g></g>')
clear_cmd = f'<g fill="{P300}">{typed("c4", T["k4"], cls="ab-a ab-x")}</g>'
body.append(line(ys['c4'], prompt('c4', T['p4']) + blink + clear_cmd + cur4))

# ---------------------------------------------------------------- chrome
title_s = 14 / 15
title_w = L['title']['width'] * title_s
title = (f'<g transform="translate({n(W / 2 - title_w / 2)} 28) scale({n(title_s)})" fill="{MUTED}">'
         f'{glyph_uses("title")}</g>')
label = ''   # no 'SOBRE MÍ' tag: the README heading right above already says it
dots = ''.join(f'<circle cx="{cx}" cy="23" r="6" fill="{c}"/>'
               for cx, c in ((X0 + 6, V600), (X0 + 26, P500), (X0 + 46, P300)))

css = (
    # every per-cycle element: same duration, starts together, loops forever -> stays in sync
    f'.ab-a{{animation-duration:{C:g}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both}}'
    '.ab-ao{animation-timing-function:cubic-bezier(.2,.8,.2,1)}'
    '.ab-ac{animation-timing-function:steps(1,end)}'
    '.ab-mc,.ab-x{opacity:0}'
    '.ab-bl{animation:ab-blink 1.1s ease-in-out infinite}'
    '@keyframes ab-blink{0%,42%{opacity:1}55%,92%{opacity:0}100%{opacity:1}}'
    '.ab-gl{opacity:.55;animation:ab-breathe 4.4s ease-in-out infinite}'
    '@keyframes ab-breathe{0%,100%{opacity:.45}50%{opacity:1}}'
    '.ab-sp{transform-box:fill-box;transform-origin:center;animation:ab-tw 3.6s ease-in-out infinite}'
    '@keyframes ab-tw{0%,100%{opacity:.55;transform:scale(.72)}50%{opacity:1;transform:scale(1.08)}}'
    '.ab-rim{animation:ab-rim 6s ease-in-out infinite}'
    '@keyframes ab-rim{0%,100%{opacity:.25}50%{opacity:.7}}'
    + ''.join(KF) +
    # reduced motion: the finished session, static (moving cursors and the "clear" command stay hidden)
    '@media (prefers-reduced-motion:reduce){'
    '.ab-a,.ab-bl,.ab-gl,.ab-sp,.ab-rim{animation:none!important}'
    '.ab-gl{opacity:.6}.ab-rim{opacity:.45}}'
)

lx0, lx1 = X0, X0 + lema_w
defs = (
    f'<style>{css}</style>'
    f'<clipPath id="ab-clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
    f'<linearGradient id="ab-bg" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="#0d0818"/><stop offset="1" stop-color="{VOID}"/></linearGradient>'
    f'<linearGradient id="ab-bar" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="#170d29"/><stop offset="1" stop-color="#110a1f"/></linearGradient>'
    f'<radialGradient id="ab-glow" cx="1" cy="1" r="1" gradientTransform="translate(0 0)">'
    f'<stop offset="0" stop-color="{V600}" stop-opacity=".24"/><stop offset=".45" stop-color="{V600}" stop-opacity=".09"/>'
    f'<stop offset="1" stop-color="{V600}" stop-opacity="0"/></radialGradient>'
    f'<linearGradient id="ab-top" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{P400}" stop-opacity="0"/>'
    f'<stop offset=".3" stop-color="{V600}"/><stop offset=".55" stop-color="{P400}"/>'
    f'<stop offset=".75" stop-color="{FUCH}"/>'
    f'<stop offset="1" stop-color="{FUCH}" stop-opacity="0"/></linearGradient>'
    f'<linearGradient id="ab-lema" gradientUnits="userSpaceOnUse" x1="{n(lx0)}" y1="0" x2="{n(lx1)}" y2="0">'
    f'<stop offset="0" stop-color="{LEMA_C[0]}"/><stop offset=".5" stop-color="{LEMA_C[1]}"/>'
    f'<stop offset="1" stop-color="{LEMA_C[2]}"/></linearGradient>'
    f'<linearGradient id="ab-lemg" gradientUnits="userSpaceOnUse" x1="{n(lx0)}" y1="0" x2="{n(lx1)}" y2="0">'
    f'<stop offset="0" stop-color="{V600}"/><stop offset="1" stop-color="{FUCH}"/></linearGradient>'
    f'<filter id="ab-blur" x="-15%" y="-80%" width="130%" height="260%"><feGaussianBlur stdDeviation="5"/></filter>'
    f'<filter id="ab-blur2" x="-200%" y="-50%" width="500%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>'
    f'<linearGradient id="ab-sep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{LINE}"/>'
    f'<stop offset=".5" stop-color="#4a2a80"/><stop offset="1" stop-color="{LINE}"/></linearGradient>'
    f'<linearGradient id="ab-rimg" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="{P400}" stop-opacity=".6"/><stop offset=".45" stop-color="{P400}" stop-opacity="0"/></linearGradient>'
    + f'<clipPath id="ab-lc">{glyph_uses("o3")}</clipPath>'
    + re.sub(r'(<path id="ab-g-[^"]+" d=")([^"]+)"', lambda m: m.group(1) + minify_d(m.group(2)) + '"', tb['defs'])
)

ARIA = f'Sobre mí, en una terminal. whoami: KharlzDev. cat sobre-mi.txt: {SENT[0]} {SENT[1]} {SENT[2]} echo $LEMA: {LEMA}.'
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    f'aria-label="{escape(ARIA)}">'
    f'<title>KharlzDev · Sobre mí</title>'
    f'<defs>{defs}</defs>'
    f'<g clip-path="url(#ab-clip)">'
    f'<rect width="{W}" height="{H}" fill="url(#ab-bg)"/>'
    f'<rect x="{W - 640}" y="{H - 300}" width="640" height="300" fill="url(#ab-glow)"/>'
    f'<rect width="{W}" height="{TB}" fill="url(#ab-bar)"/>'
    f'<rect y="{TB}" width="{W}" height="1" fill="url(#ab-sep)"/>'
    f'</g>'
    f'{dots}{title}{label}'
    + ''.join(body) +
    f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{LINE}"/>'
    f'<g class="ab-rim"><rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="16.5" fill="none" stroke="url(#ab-rimg)"/>'
    f'<rect x="18" y="0" width="{W - 36}" height="1" fill="url(#ab-top)"/></g>'
    f'</svg>'
)
ruta = guardar('sobre-mi.svg', svg)
print(f'{ruta}: {len(svg.encode()) / 1024:.1f} KB')
