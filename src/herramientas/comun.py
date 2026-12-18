"""Rutas y utilidades compartidas por los generadores de src/."""
import os

HERRAMIENTAS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERRAMIENTAS)
REPO = os.path.dirname(SRC)
ASSETS = os.path.join(REPO, 'assets')


def guardar(nombre, svg):
    """Escribe assets/<nombre> en UTF-8 con saltos de línea \\n (también en Windows) y devuelve la ruta
    relativa al repositorio."""
    ruta = os.path.join(ASSETS, nombre)
    with open(ruta, 'w', encoding='utf-8', newline='') as fh:
        fh.write(svg)
    return os.path.relpath(ruta, REPO)
