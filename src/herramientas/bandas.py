"""Motivo de tres bandas diagonales (///) del perfil, en morado.

Lo usan el emblema de los títulos de sección (assets/bandas.svg, generado por src/bandas/generar.py) y los
adornos que flanquean el título profesional en la cabecera, para que todos tengan exactamente la misma forma.
"""
COLORES = ('#7c3aed', '#a855f7', '#e879f9')   # violeta, morado y fucsia, de izquierda a derecha
ANCHO = 4.5          # anchura horizontal de cada banda (a escala 1)
PASO = 8.5           # distancia entre el arranque de una banda y el de la siguiente
INCLINACION = 8.0    # desplazamiento horizontal entre la base y la parte de arriba de una banda
ALTO = 16.0          # altura de las bandas a escala 1
ANCHO_GRUPO = 2 * PASO + INCLINACION + ANCHO   # 29.5: anchura total de las tres bandas


def _n(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def bandas(x, y, escala=1.0, espejo=False):
    """Las tres bandas con su esquina superior izquierda en (x, y). Devuelve [(d, color), ...] de izquierda a
    derecha. Con espejo=True se inclinan al revés (\\\\\\) y los colores se invierten, para usarlas a la derecha
    de un texto centrado y que el fucsia quede siempre junto al texto."""
    w, p, k, h = ANCHO * escala, PASO * escala, INCLINACION * escala, ALTO * escala
    out = []
    for i in range(3):
        bx = x + i * p
        if espejo:   # arriba a la izquierda, abajo a la derecha
            pts = [(bx, y), (bx + w, y), (bx + w + k, y + h), (bx + k, y + h)]
        else:        # abajo a la izquierda, arriba a la derecha
            pts = [(bx, y + h), (bx + k, y), (bx + k + w, y), (bx + w, y + h)]
        d = 'M' + 'L'.join(f'{_n(px)} {_n(py)}' for px, py in pts) + 'Z'
        out.append((d, COLORES[2 - i] if espejo else COLORES[i]))
    return out
