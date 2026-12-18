#!/usr/bin/env python3
"""Regenera las imágenes animadas del perfil (assets/*.svg) y comprueba que GitHub pueda mostrarlas.

Uso, desde cualquier carpeta:
    python3 src/generar_todo.py                    # regenera todo y lo comprueba
    python3 src/generar_todo.py --solo-comprobar   # solo comprueba (p. ej. tras editar tecnologias.svg a mano)

Requisitos: Python 3.8 o posterior, fontTools (pip install fonttools) y las fuentes Adwaita; ver src/README.md.
"""
import os, subprocess, sys

SRC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SRC, 'herramientas'))
from check_svg import revisar  # noqa: E402
from comun import ASSETS  # noqa: E402

# (carpeta del generador en src/, imagen que produce en assets/, prefijo de sus ids)
GENERADORES = [('header', 'header.svg', 'hd'), ('bandas', 'bandas.svg', 'bd'), ('sobre-mi', 'sobre-mi.svg', 'ab'),
               ('trabajando', 'trabajando.svg', 'nw'), ('footer', 'footer.svg', 'ft')]
# imágenes que se editan a mano (sin generador)
A_MANO = [('tecnologias.svg', None)]


def main():
    fallos = []
    if '--solo-comprobar' not in sys.argv:
        for carpeta, _svg, _prefijo in GENERADORES:
            print(f'\n== {carpeta}', flush=True)
            if subprocess.run([sys.executable, os.path.join(SRC, carpeta, 'generar.py')]).returncode:
                fallos.append(f'no se pudo generar {carpeta}')
    print('\n== comprobaciones', flush=True)
    for svg, prefijo in [(s, p) for _c, s, p in GENERADORES] + A_MANO:
        resumen, avisos, errores = revisar(os.path.join(ASSETS, svg), prefijo, max_kb=80)
        print(('  OK     ' if not errores else '  FALLA  ') + resumen)
        for a in avisos:
            print('         aviso:', a)
        for e in errores:
            print('         error:', e)
        if errores:
            fallos.append(f'{svg} no pasa las comprobaciones')
    if fallos:
        print('\nHay problemas:\n  - ' + '\n  - '.join(fallos))
        sys.exit(1)
    print('\nTodo listo. Revisa los cambios con «git diff --stat» y mira el resultado en src/vista_previa.html.')


if __name__ == '__main__':
    main()
