#!/usr/bin/env python3
"""Revisa que un SVG funcione en el README de un perfil de GitHub (que lo muestra dentro de <img>).

Uso:  python3 check_svg.py ARCHIVO.svg [--prefix hd] [--max-kb 60]     (sale con código 1 si hay errores)
Desde Python:  resumen, avisos, errores = revisar('assets/header.svg', prefijo='hd', max_kb=80)

Comprueba:
  - XML bien formado; raíz <svg> con xmlns, viewBox, width, height, role="img", aria-label y <title>
  - nada de <script>, <foreignObject>, atributos on...=, <a>/<image>, URLs http(s) externas, @import ni
    fuentes web: GitHub las bloquea dentro de <img>
  - nada de SMIL (<animate>, <animateTransform>, <animateMotion>, <set>): ignora «reducir movimiento»
  - si hay animaciones CSS (@keyframes), tiene que haber un bloque @media (prefers-reduced-motion: reduce)
  - con --prefix, todos los id empiezan por «<prefijo>-»; toda referencia #id apunta a un id que existe
  - tamaño máximo del archivo
"""
import argparse, os, re, sys
import xml.etree.ElementTree as ET

SVGNS = '{http://www.w3.org/2000/svg}'


def revisar(ruta, prefijo=None, max_kb=60):
    """Devuelve (resumen, avisos, errores) del SVG en `ruta`."""
    raw = open(ruta, 'rb').read(); txt = raw.decode('utf-8')
    errs, warns = [], []
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        return f'{os.path.basename(ruta)}: XML no válido', [], [f'XML mal formado: {e}']
    if root.tag != SVGNS + 'svg':
        errs.append('la raíz no es <svg> en el espacio de nombres SVG (¿falta xmlns?)')
    for att in ('viewBox', 'width', 'height'):
        if att not in root.attrib:
            errs.append(f'a la raíz <svg> le falta {att}')
    if root.attrib.get('role') != 'img':
        warns.append('la raíz <svg> debería tener role="img"')
    if not root.attrib.get('aria-label'):
        errs.append('a la raíz <svg> le falta aria-label (la descripción accesible)')
    if root.find(SVGNS + 'title') is None:
        errs.append('falta <title> como hijo directo de <svg>')
    tags = [el.tag.replace(SVGNS, '') for el in root.iter()]
    for bad in ('script', 'foreignObject', 'image', 'a', 'iframe', 'video', 'audio'):
        if bad in tags:
            errs.append(f'elemento no permitido <{bad}>')
    for smil in ('animate', 'animateTransform', 'animateMotion', 'set', 'animateColor'):
        if smil in tags:
            errs.append(f'elemento SMIL <{smil}>: usa @keyframes de CSS (SMIL ignora «reducir movimiento»)')
    if re.search(r'\son[a-z]+\s*=', txt):
        errs.append('atributo de evento (on...=) encontrado')
    urls = [u for u in re.findall(r'https?://[^\s"\')<]+', txt) if not u.startswith('http://www.w3.org/')]
    if urls:
        errs.append(f'URL externa(s): {urls[:3]}')
    if re.search(r'@import|@font-face', txt):
        errs.append('@import/@font-face: solo se permiten fuentes del sistema o texto convertido en trazos')
    if '@keyframes' in txt and not re.search(r'prefers-reduced-motion\s*:\s*reduce', txt):
        errs.append('hay animaciones sin bloque @media (prefers-reduced-motion: reduce)')
    ids = [el.attrib['id'] for el in root.iter() if 'id' in el.attrib]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errs.append(f'ids repetidos: {sorted(dup)[:5]}')
    if prefijo:
        badids = [i for i in ids if not i.startswith(prefijo + '-')]
        if badids:
            errs.append(f'ids sin el prefijo "{prefijo}-": {badids[:5]}')
        classes = set(c for el in root.iter() for c in el.attrib.get('class', '').split())
        badc = [c for c in classes if not c.startswith(prefijo + '-')]
        if badc:
            warns.append(f'clases sin el prefijo "{prefijo}-": {sorted(badc)[:6]}')
    idset = set(ids)
    refs = set(re.findall(r'href="#([^"]+)"', txt)) | set(re.findall(r'url\(#([^)]+)\)', txt))
    dangling = [r for r in refs if r not in idset]
    if dangling:
        errs.append(f'referencias a ids que no existen: {dangling[:5]}')
    kb = len(raw) / 1024
    if kb > max_kb:
        errs.append(f'pesa {kb:.1f} KB, más que el máximo de {max_kb} KB')
    n_anim = len(re.findall(r'animation\s*:', txt))
    resumen = (f'{os.path.basename(ruta)}: {kb:.1f} KB, {len(tags)} elementos, {n_anim} reglas de animación, '
               f'viewBox={root.attrib.get("viewBox")}')
    return resumen, warns, errs


def main():
    ap = argparse.ArgumentParser(description='Revisa un SVG para el README de un perfil de GitHub.')
    ap.add_argument('file'); ap.add_argument('--prefix'); ap.add_argument('--max-kb', type=float, default=60)
    a = ap.parse_args()
    resumen, warns, errs = revisar(a.file, a.prefix, a.max_kb)
    print(resumen)
    for w in warns: print('AVISO', w)
    for e in errs: print('ERROR', e)
    print('OK' if not errs else 'FALLA')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
