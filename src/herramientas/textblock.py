#!/usr/bin/env python3
"""Compone líneas de texto como letras contorneadas que se reutilizan con <defs> + <use>
(archivos pequeños, medidas exactas, igual en todos los sistemas). Lo usan los generadores para el texto
de varias líneas o animado (por ejemplo, el tecleo letra a letra).

Uso como módulo:
    from textblock import layout
    r = layout(SPEC)

SPEC = {
  "prefix": "ab",                       # prefijo de ids del SVG, p. ej. "ab" -> ids "ab-g-m-37"
  "fonts": {                            # estilos que usan las líneas
    "m":  {"font": "mono", "weight": 400, "size": 16},
    "mb": {"font": "mono", "weight": 700, "size": 16},
    "t":  {"font": "sans", "weight": 650, "opsz": 20, "size": 20}
  },
  "lines": [
    {"id": "cmd1", "text": "whoami", "style": "mb", "x": 64, "y": 96},
    {"id": "d1", "text": "Una frase larga…", "style": "t", "x": 40, "y": 140,
     "wrap": 360, "leading": 24, "anchor": "start", "tracking": 0}     # wrap = ancho máximo en px
  ]
}
RESULTADO = {
  "defs": "<path id=\"ab-g-m-37\" d=\"...\"/>...",       # va una sola vez dentro de <defs>
  "lines": {
    "cmd1": [ {"svg": "<use href=\"#ab-g-m-37\" x=\"64\" y=\"96\"/>...",   # una entrada por fila
               "x": 64, "y": 96, "width": 57.6, "text": "whoami",
               "chars": [ {"ch": "w", "x": 64.0, "adv": 9.6, "use": "<use .../>"}, ... ] } ]
  },
  "missing": ["❯"]                                        # caracteres que la fuente no tiene
}
Cada fila trae solo los <use>: envuélvela tú en <g class=... fill=...>. Los <use> por carácter sirven para
animaciones de tecleo (un retardo CSS por letra). Adwaita Mono avanza exactamente 0,6 em por carácter
(9,6 px a 16 px) y solo tiene regular (400) y negrita (700).

Desde la terminal:  python3 textblock.py SPEC.json   (o "-" para leer el SPEC de la entrada estándar)
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from text2path import FONTS, MONO_BOLD, load, kern_table  # noqa: E402
from fontTools.pens.svgPathPen import SVGPathPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402


def num(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def num1(v):
    s = f'{v:.1f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def layout(spec):
    prefix = spec.get('prefix', 'tx')
    styles = {}
    for key, st in spec['fonts'].items():
        path = FONTS.get(st.get('font', 'sans'), st.get('font'))
        if st.get('font') == 'mono' and st.get('weight', 400) >= 600 and os.path.exists(MONO_BOLD):
            path = MONO_BOLD
        f = load(path, st.get('weight', 400), st.get('opsz', 14))
        styles[key] = {'font': f, 'cmap': f.getBestCmap(), 'gs': f.getGlyphSet(),
                       's': st['size'] / f['head'].unitsPerEm, 'kern': kern_table(f), 'size': st['size']}
    defs, used, missing = [], set(), set()
    out = {}

    def gid(key, g):
        return f'{prefix}-g-{key}-' + re.sub(r'[^A-Za-z0-9_-]', '_', g)

    def measure(st, text, tracking):
        names = []
        for ch in text:
            g = st['cmap'].get(ord(ch))
            if g is None:
                missing.add(ch); g = st['cmap'].get(ord('?'))
            names.append((ch, g))
        xs, x = [], 0.0
        for i, (ch, g) in enumerate(names):
            xs.append(x)
            x += st['font']['hmtx'][g][0] * st['s']
            if i + 1 < len(names):
                x += st['kern'](g, names[i + 1][1]) * st['s'] + tracking
        return names, xs, x

    for ln in spec['lines']:
        key = ln['style']; st = styles[key]; tracking = ln.get('tracking', 0)
        rows_text = [ln['text']]
        if ln.get('wrap'):
            rows_text, cur = [], ''
            for word in ln['text'].split(' '):
                trial = (cur + ' ' + word).strip()
                if cur and measure(st, trial, tracking)[2] > ln['wrap']:
                    rows_text.append(cur); cur = word
                else:
                    cur = trial
            rows_text.append(cur)
        rows = []
        for r, text in enumerate(rows_text):
            names, xs, width = measure(st, text, tracking)
            y = ln['y'] + r * ln.get('leading', st['size'] * 1.4)
            anchor = ln.get('anchor', 'start')
            x0 = ln['x'] - (width / 2 if anchor == 'middle' else width if anchor == 'end' else 0)
            chars, uses = [], []
            for (ch, g), gx in zip(names, xs):
                adv = st['font']['hmtx'][g][0] * st['s']
                use = ''
                if ch.strip():
                    i = gid(key, g)
                    if i not in used:
                        pen = SVGPathPen(st['gs'], ntos=num1)
                        st['gs'][g].draw(TransformPen(pen, (st['s'], 0, 0, -st['s'], 0, 0)))
                        defs.append(f'<path id="{i}" d="{pen.getCommands()}"/>')
                        used.add(i)
                    use = f'<use href="#{i}" x="{num(x0 + gx)}" y="{num(y)}"/>'
                    uses.append(use)
                chars.append({'ch': ch, 'x': round(x0 + gx, 2), 'adv': round(adv, 2), 'use': use})
            rows.append({'svg': ''.join(uses), 'x': round(x0, 2), 'y': round(y, 2), 'width': round(width, 2),
                         'text': text, 'chars': chars})
        out[ln['id']] = rows
    return {'defs': ''.join(defs), 'lines': out, 'missing': sorted(missing)}


def main():
    src = sys.stdin if sys.argv[1:] == ['-'] else open(sys.argv[1], encoding='utf-8')
    print(json.dumps(layout(json.load(src))))


if __name__ == '__main__':
    main()
