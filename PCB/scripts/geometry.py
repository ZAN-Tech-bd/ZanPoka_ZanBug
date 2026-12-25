"""Footprint outlines and pads read straight from the library files, for quick checks without starting KiCad.

Board millimetres: origin at the front-left corner, x to the right, y to the back. Angles as KiCad shows them.
A part on the bottom is mirrored top-to-bottom first, then turned (same as KiCad's own flip).
"""
import functools
import math
from pathlib import Path
from shapely.geometry import Point, Polygon, box
from shapely.affinity import rotate as _rot, translate
from shapely.ops import polygonize, unary_union
from shapely.geometry import LineString
import kicad_path
import sx

STOCK = kicad_path.SHARE / 'footprints'
OWN = Path(__file__).resolve().parents[1] / 'kicad' / 'lib' / 'zan_beebot.pretty'


@functools.lru_cache(None)
def path_of(fp):
    lib, name = fp.split(':')
    return (OWN if lib == 'zan_beebot' else STOCK / (lib + '.pretty')) / (name + '.kicad_mod')


def _f(node, k):
    return float(node[k])


@functools.lru_cache(None)
def load(fp):
    """-> dict(pads=[(number, type, polygon, drill polygon or None, layers)], courtyard={'F': poly, 'B': poly})"""
    s = sx.parse(path_of(fp).read_text(encoding='utf-8'))
    pads = []
    for q in sx.kids(s, 'pad'):
        at, size = sx.kid(q, 'at'), sx.kid(q, 'size')
        w, h = _f(size, 1), _f(size, 2)
        a = _f(at, 3) if len(at) > 3 else 0
        shape = Point(0, 0).buffer(w / 2, 24) if q[3] in ('circle',) else box(-w / 2, -h / 2, w / 2, h / 2)
        if q[3] == 'oval':
            r = min(w, h) / 2
            shape = LineString([(-w / 2 + r, -h / 2 + r), (w / 2 - r, h / 2 - r)]).buffer(r, 24)
        d = sx.kid(q, 'drill')
        hole = None
        if d:
            v = [float(x) for x in d[1:] if not isinstance(x, list) and x != 'oval']
            if v:
                dw, dh = v[0], v[1] if len(v) > 1 else v[0]
                r = min(dw, dh) / 2
                hole = LineString([(-dw / 2 + r, -dh / 2 + r), (dw / 2 - r, dh / 2 - r)]).buffer(r, 24) if dw != dh else Point(0, 0).buffer(r, 24)

        def put(g):
            return translate(_rot(g, -a, origin=(0, 0)), _f(at, 1), _f(at, 2))
        pads.append((str(q[1]), str(q[2]), put(shape), put(hole) if hole else None, [str(x) for x in sx.kid(q, 'layers')[1:]]))
    yard = {}
    for side in 'FB':
        lines, polys = [], []
        for q in s:
            if not isinstance(q, list) or not str(q[0]).startswith('fp_'):
                continue
            lay = sx.kid(q, 'layer')
            if not lay or lay[1] != side + '.CrtYd':
                continue
            if q[0] == 'fp_line':
                a, b = sx.kid(q, 'start'), sx.kid(q, 'end')
                lines.append(LineString([(round(_f(a, 1), 3), round(_f(a, 2), 3)), (round(_f(b, 1), 3), round(_f(b, 2), 3))]))
            elif q[0] == 'fp_rect':
                a, b = sx.kid(q, 'start'), sx.kid(q, 'end')
                polys.append(box(*sorted((_f(a, 1), _f(b, 1)))[:1], *sorted((_f(a, 2), _f(b, 2)))[:1], max(_f(a, 1), _f(b, 1)), max(_f(a, 2), _f(b, 2))))
            elif q[0] == 'fp_circle':
                a, b = sx.kid(q, 'center'), sx.kid(q, 'end')
                polys.append(Point(_f(a, 1), _f(a, 2)).buffer(math.hypot(_f(b, 1) - _f(a, 1), _f(b, 2) - _f(a, 2)), 32))
            elif q[0] == 'fp_poly':
                polys.append(Polygon([(_f(p, 1), _f(p, 2)) for p in sx.kids(sx.kid(q, 'pts'), 'xy')]))
        if lines:
            polys += list(polygonize(unary_union(lines))) or [unary_union(lines).convex_hull]
        if polys:
            yard[side] = unary_union(polys)
    return dict(pads=pads, courtyard=yard)


def place(g, x, y, angle, side='F'):
    """library geometry -> board position"""
    if side == 'B':
        from shapely.affinity import scale
        g = scale(g, 1, -1, origin=(0, 0))
    return translate(_rot(g, -angle, origin=(0, 0)), x, y)       # y points down, so KiCad's anticlockwise is -angle here
