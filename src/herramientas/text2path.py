#!/usr/bin/env python3
"""Convierte texto en trazos SVG (contornos de las letras).

GitHub muestra los SVG del perfil dentro de <img>, donde no se pueden cargar fuentes web: si el SVG usara
<text>, cada sistema lo dibujaría con una fuente distinta. Con los contornos se ve igual en todas partes.

Uso como módulo (lo que hacen los generadores):
    from text2path import outline
    r = outline('KharlzDev', weight=860, size=108, x=480, y=166, anchor='middle')
    r['d']          # trazo de todo el texto, en coordenadas absolutas (línea base en y)
    r['width']      # anchura del texto en px;  r['glyphs'] con per_glyph=True: un trazo por letra

Uso desde la terminal (imprime JSON):
    python3 text2path.py "KharlzDev" --weight 860 --size 108 --x 480 --y 166 --anchor middle

Fuentes: sans = Adwaita Sans (basada en Inter, variable: peso 100-900, tamaño óptico 14-32);
         mono = Adwaita Mono (basada en Iosevka). Ambas con licencia SIL OFL 1.1.
Se buscan en /usr/share/fonts/Adwaita o en la carpeta que indique la variable de entorno PERFIL_FUENTES.
Se aplica el interletraje (kerning) de la fuente; tracking añade espacio extra entre letras, en px.
"""
import argparse, json, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = os.environ.get('PERFIL_FUENTES', '/usr/share/fonts/Adwaita')
FONTS = {'sans': os.path.join(FONT_DIR, 'AdwaitaSans-Regular.ttf'),
         'mono': os.path.join(FONT_DIR, 'AdwaitaMono-Regular.ttf')}
MONO_BOLD = os.path.join(FONT_DIR, 'AdwaitaMono-Bold.ttf')
# instancias de la fuente variable ya calculadas (no se suben al repo: ver src/.gitignore)
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.fontcache')


def load(path, weight, opsz):
    if not os.path.exists(path):
        sys.exit(f'No encuentro la fuente {path}.\n'
                 'Instala las fuentes Adwaita (Arch/CachyOS: sudo pacman -S adwaita-fonts) o indica su carpeta '
                 'con la variable de entorno PERFIL_FUENTES=/ruta/a/las/fuentes')
    f = TTFont(path)
    if 'fvar' not in f:
        return f
    axes = {a.axisTag: a for a in f['fvar'].axes}
    loc = {}
    if 'wght' in axes: loc['wght'] = max(axes['wght'].minValue, min(axes['wght'].maxValue, weight))
    if 'opsz' in axes: loc['opsz'] = max(axes['opsz'].minValue, min(axes['opsz'].maxValue, opsz))
    os.makedirs(CACHE, exist_ok=True)
    key = os.path.join(CACHE, f"{os.path.basename(path)}-{'-'.join(f'{k}{v:g}' for k, v in sorted(loc.items()))}.ttf")
    if os.path.exists(key):
        return TTFont(key)
    from fontTools.varLib.instancer import instantiateVariableFont
    inst = instantiateVariableFont(f, loc)
    inst.save(key)
    return TTFont(key)


def kern_table(font):
    """Return function (g1, g2) -> x-advance adjustment in font units, from GPOS 'kern' PairPos."""
    lookups = []
    if 'GPOS' in font:
        gpos = font['GPOS'].table
        idx = set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag == 'kern':
                idx.update(fr.Feature.LookupListIndex)
        for i in sorted(idx):
            lk = gpos.LookupList.Lookup[i]
            for st in lk.SubTable:
                if lk.LookupType == 9:
                    st = st.ExtSubTable
                if getattr(st, 'LookupType', 2) == 2 or lk.LookupType in (2, 9):
                    if hasattr(st, 'Format') and hasattr(st, 'Coverage'):
                        lookups.append(st)

    def val(v):
        return getattr(v, 'XAdvance', 0) or 0 if v is not None else 0

    def kern(g1, g2):
        for st in lookups:
            cov = st.Coverage.glyphs
            if g1 not in cov:
                continue
            if st.Format == 1:
                ps = st.PairSet[cov.index(g1)]
                for r in ps.PairValueRecord:
                    if r.SecondGlyph == g2:
                        return val(r.Value1)
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs.get(g1, 0)
                c2 = st.ClassDef2.classDefs.get(g2, 0)
                v = val(st.Class1Record[c1].Class2Record[c2].Value1)
                if v:
                    return v
        return 0
    return kern


def outline(text, font='sans', weight=700, opsz=32, size=48, tracking=0, x=0, y=0, anchor='start',
            per_glyph=False, decimals=2):
    """Contorno de `text`. Devuelve {'d', 'width', 'x_start', 'ascender', 'descender', 'cap_height',
    'x_height'} y, con per_glyph=True, 'glyphs': [{'ch', 'd', 'x', 'adv'}, ...]."""
    weight, opsz, size, tracking, x, y = (float(v) for v in (weight, opsz, size, tracking, x, y))
    fnt = load(FONTS.get(font, font), weight, opsz)
    cmap = fnt.getBestCmap(); gs = fnt.getGlyphSet(); upm = fnt['head'].unitsPerEm
    s = size / upm
    kern = kern_table(fnt)
    names = []
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            sys.exit(f'La fuente no tiene el carácter {ch!r}')
        names.append((ch, g))
    # layout
    xs, cx = [], 0.0
    for i, (ch, g) in enumerate(names):
        xs.append(cx)
        cx += fnt['hmtx'][g][0] * s
        if i + 1 < len(names):
            cx += kern(g, names[i + 1][1]) * s + tracking
    width = cx
    x0 = x - (width / 2 if anchor == 'middle' else width if anchor == 'end' else 0)
    fmt = lambda v: (f'{v:.{decimals}f}'.rstrip('0').rstrip('.') if '.' in f'{v:.{decimals}f}' else f'{v:.{decimals}f}') or '0'
    all_d, glyphs = [], []
    for (ch, g), gx in zip(names, xs):
        pen = SVGPathPen(gs, ntos=fmt)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x0 + gx, y)))
        d = pen.getCommands()
        if d:
            all_d.append(d)
        glyphs.append({'ch': ch, 'd': d, 'x': round(x0 + gx, 2), 'adv': round(fnt['hmtx'][g][0] * s, 2)})
    os2 = fnt['OS/2']
    out = {'d': ' '.join(all_d), 'width': round(width, 2), 'x_start': round(x0, 2),
           'ascender': round(fnt['hhea'].ascent * s, 2), 'descender': round(fnt['hhea'].descent * s, 2),
           'cap_height': round(getattr(os2, 'sCapHeight', 0) * s, 2), 'x_height': round(getattr(os2, 'sxHeight', 0) * s, 2)}
    if per_glyph:
        out['glyphs'] = glyphs
    return out


def main():
    ap = argparse.ArgumentParser(description='Convierte texto en trazos SVG (imprime JSON).')
    ap.add_argument('text')
    ap.add_argument('--font', default='sans', help='sans, mono o la ruta de un .ttf')
    ap.add_argument('--weight', type=float, default=700)
    ap.add_argument('--opsz', type=float, default=32)
    ap.add_argument('--size', type=float, default=48)
    ap.add_argument('--tracking', type=float, default=0)
    ap.add_argument('--x', type=float, default=0)
    ap.add_argument('--y', type=float, default=0)
    ap.add_argument('--anchor', default='start', choices=['start', 'middle', 'end'])
    ap.add_argument('--per-glyph', action='store_true')
    ap.add_argument('--decimals', type=int, default=2)
    a = ap.parse_args()
    print(json.dumps(outline(a.text, a.font, a.weight, a.opsz, a.size, a.tracking, a.x, a.y, a.anchor,
                             a.per_glyph, a.decimals)))


if __name__ == '__main__':
    main()
