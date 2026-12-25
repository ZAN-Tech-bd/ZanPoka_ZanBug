"""Write the five board-specific footprints into kicad/lib/zan_beebot.pretty. Sizes come from PARTS-VERIFICATION.md.

U5 and U6 are soldered by hand, so their centre pad gets one large plated hole: solder and heat go in from below.
"""
import uuid
from pathlib import Path
import kicad_path
import sx
from sx import Q

STOCK = kicad_path.SHARE / 'footprints'
OUT = Path(__file__).resolve().parents[1] / 'kicad' / 'lib' / 'zan_beebot.pretty'
NS = uuid.UUID('5b1f0f52-6f0e-4d0b-9d5c-5a4e42454546')


def uid(*a):
    return ['uuid', Q(uuid.uuid5(NS, '/'.join(map(str, a))))]


def n(v):
    return f'{round(v, 4):g}'


def line(name, layer, w, x1, y1, x2, y2):
    return ['fp_line', ['start', n(x1), n(y1)], ['end', n(x2), n(y2)], ['stroke', ['width', n(w)], ['type', 'solid']],
            ['layer', Q(layer)], uid(name, layer, x1, y1, x2, y2)]


def box(name, layer, w, x1, y1, x2, y2):
    return [line(name, layer, w, *c) for c in ((x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1))]


def circle(name, layer, w, r):
    return ['fp_circle', ['center', '0', '0'], ['end', n(r), '0'], ['stroke', ['width', n(w)], ['type', 'solid']], ['fill', 'no'],
            ['layer', Q(layer)], uid(name, layer, r)]


def text(name, t, x, y, layer='F.SilkS', size=1.0):
    return ['fp_text', 'user', Q(t), ['at', n(x), n(y), '0'], ['layer', Q(layer)], uid(name, 't', t, x, y),
            ['effects', ['font', ['size', n(size), n(size)], ['thickness', '0.15']]]]


def hole(name, num, x, y, size, drill, shape='circle', layers=('*.Cu', '*.Mask'), extra=()):
    return ['pad', Q(num), 'thru_hole', shape, ['at', n(x), n(y)], ['size', n(size), n(size)], ['drill', n(drill)],
            ['layers'] + [Q(q) for q in layers], ['remove_unused_layers', 'no'], *extra, uid(name, 'h', num, x, y)]


def base(lib, stock, name, descr):
    s = sx.parse((STOCK / (lib + '.pretty') / (stock + '.kicad_mod')).read_text(encoding='utf-8'))
    s[1] = Q(name)
    sx.kid(s, 'descr')[1] = Q(descr)
    for q in sx.kids(s, 'property'):
        if q[1] == 'Value':
            q[2] = Q(name)
    return s


def fresh(name, descr, attr, ref_y, items):
    def prop(k, v, y, layer):
        return ['property', Q(k), Q(v), ['at', '0', n(y), '0'], ['layer', Q(layer)], uid(name, k),
                ['effects', ['font', ['size', '1', '1'], ['thickness', '0.15']]]]
    return ['footprint', Q(name), ['version', '20241229'], ['generator', Q('pcbnew')], ['generator_version', Q('9.0')], ['layer', Q('F.Cu')],
            ['descr', Q(descr)], prop('Reference', 'REF**', -ref_y, 'F.SilkS'), prop('Value', name, ref_y, 'F.Fab'), ['attr', attr]] + items + [['embedded_fonts', 'no']]


def drop(s, test):
    s[:] = [q for q in s if not (isinstance(q, list) and test(q))]


def on(q, layer):
    lay = sx.kid(q, 'layer')
    return bool(lay) and lay[1] == layer


def is_paste_only(q):
    return q[0] == 'pad' and q[1] == ''


def before_tail(s, new):
    k = next(i for i, q in enumerate(s) if isinstance(q, list) and q[0] == 'embedded_fonts')
    s[k:k] = new


def centre_pad(s, name, num, w, h, drill, ring):
    drop(s, is_paste_only)
    for q in sx.kids(s, 'pad'):
        if q[1] == num:
            sx.kid(q, 'size')[1:] = [n(w), n(h)]
            sx.kid(q, 'layers')[1:] = [Q('F.Cu'), Q('F.Mask')]
    before_tail(s, [hole(name, num, 0, 0, drill + 2 * ring, drill, layers=('*.Cu', '*.Mask'))])


def tssop():
    name = 'eTSSOP-16_4.4x5mm_P0.65mm_EP3.0x2.3mm_HandHole'
    s = base('Package_SO', 'HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm', name, 'HR8833 eTSSOP-16, V1.2 p.15; long pads and a 1.3 mm solder hole for hand soldering')
    centre_pad(s, name, '17', 2.3, 3.0, 1.3, .35)
    for q in sx.kids(s, 'pad'):
        if q[1] != '17':
            at = sx.kid(q, 'at')
            at[1] = n(2.875 if float(at[1]) > 0 else -2.875)
            sx.kid(q, 'size')[1:] = ['1.55', '0.4']
            sx.kid(q, 'layers')[1:] = [Q('F.Cu'), Q('F.Mask')]
    drop(s, lambda q: q[0] == 'fp_line' and on(q, 'F.CrtYd'))
    before_tail(s, box(name, 'F.CrtYd', .05, -3.9, -2.95, 3.9, 2.95))
    return name, s


def esop():
    name = 'eSOP-8_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_HandHole'
    s = base('Package_SO', 'SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm', name, 'NS4168 eSOP-8, V1.2 p.10; 1.5 mm solder hole for hand soldering')
    centre_pad(s, name, '9', 2.41, 3.3, 1.5, .35)
    for q in sx.kids(s, 'pad'):
        if q[1] != '9':
            sx.kid(q, 'layers')[1:] = [Q('F.Cu'), Q('F.Mask')]
    return name, s


def module():
    name = 'ESP32-S3-WROOM-1_5mm'
    s = base('RF_Module', 'ESP32-S3-WROOM-1', name, 'ESP32-S3-WROOM-1 with the antenna keep-out cut from 15 mm to 5 mm; thermal holes 0.3 mm')
    x, far, near = 14, -17.75, -6.75
    drop(s, lambda q: q[0] == 'fp_line' and on(q, 'F.CrtYd'))
    pts = [(-x, far), (x, far), (x, near), (9.75, near), (9.75, 13.45), (-9.75, 13.45), (-9.75, near), (-x, near), (-x, far)]
    before_tail(s, [line(name, 'F.CrtYd', .05, *a, *b) for a, b in zip(pts, pts[1:])])
    z = sx.kid(s, 'zone')
    sx.kid(z, 'layers')[1:] = [Q('F.Cu'), Q('B.Cu')]
    sx.kid(sx.kid(z, 'polygon'), 'pts')[1:] = [['xy', n(a), n(b)] for a, b in ((-x, near), (x, near), (x, far), (-x, far))]
    for q in sx.kids(s, 'pad'):
        if q[2] == 'thru_hole':
            sx.kid(q, 'drill')[1:] = ['0.3']
            sx.kid(q, 'size')[1:] = ['0.7', '0.7']
    return name, s


def mic():
    name = 'MIC_Electret_D9.7mm'
    items = [circle(name, 'F.SilkS', .15, 4.98), circle(name, 'F.Fab', .1, 4.85), circle(name, 'F.CrtYd', .05, 5.25),
             text(name, '+', 3.1, 0), text(name, '-', -3.1, 0),
             hole(name, '1', -1.27, 0, 1.8, .9, 'rect'), hole(name, '2', 1.27, 0, 1.8, .9)]
    return name, fresh(name, 'Electret capsule 9.7 mm on two pins 2.54 mm apart; pad 1 is minus (case), pad 2 is plus', 'through_hole', 6, items)


def wire():
    name = 'WIRE_2x2.54mm'
    items = box(name, 'F.SilkS', .15, -2.6, -1.3, 2.6, 1.3) + box(name, 'F.CrtYd', .05, -2.85, -1.55, 2.85, 1.55) + \
        [hole(name, '1', -1.27, 0, 1.9, 1.0), hole(name, '2', 1.27, 0, 1.9, 1.0)]
    return name, fresh(name, 'Two wire holes 2.54 mm apart', 'through_hole', 2.4, items)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for make in (tssop, esop, module, mic, wire):
        name, s = make()
        (OUT / (name + '.kicad_mod')).write_text(sx.dump(s) + '\n', encoding='utf-8', newline='\n')
        print(name, len(sx.kids(s, 'pad')), 'pads')
