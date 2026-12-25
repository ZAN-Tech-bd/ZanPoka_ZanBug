"""Check placement.py without KiCad and draw it. Usage: python 35_placement.py [picture.png] [x0 y0 x1 y1]

Checks: every part placed once; bodies of one side do not overlap; pins that come through from the other side keep
clear of parts; pads keep clear of the board edge, the screws and the antenna; no two pads of different nets touch.
"""
import sys
from pathlib import Path
from shapely.geometry import box, Point
from shapely.ops import unary_union
from shapely import STRtree
import board
import geometry as g
import placement as pl
import symbols

SCREW = 3.45                                  # M3 head plus a little
AT_EDGE = {'J5', 'SW1', 'SW2', 'U8'}          # socket, switches and antenna end reach over the edge on purpose


def outline():
    r = pl.CORNER
    return box(r, r, pl.W - r, pl.H - r).buffer(r, 32)


def build():
    """-> {ref: dict(side, yard, pads=[(number, net, polygon, hole or None, type)])}"""
    out = {}
    for p in board.PARTS:
        ref = p['ref']
        x, y, a, side = pl.POS[ref]
        fp = g.load(p['fp'])
        nets = symbols.resolve(p)
        pads = []
        for num, typ, poly, hole, layers in fp['pads']:
            if not any('Cu' in q for q in layers):
                if hole is None:
                    continue
            pads.append((num, nets.get(num), g.place(poly, x, y, a, side), g.place(hole, x, y, a, side) if hole else None, typ))
        yard = fp['courtyard'].get('F') or unary_union([q[2] for q in pads]).envelope
        out[ref] = dict(side=side, yard=g.place(yard, x, y, a, side), pads=pads, fp=p['fp'], value=p['value'])
    return out


def check(parts):
    bad = []
    refs = list(parts)
    edge = outline()
    for side in 'FB':
        rs = [r for r in refs if parts[r]['side'] == side]
        polys = [parts[r]['yard'] for r in rs]
        tree = STRtree(polys)
        for i, r in enumerate(rs):
            for j in tree.query(polys[i]):
                if j > i:
                    a = polys[i].intersection(polys[j]).area
                    if a > 0.02:
                        bx = polys[i].intersection(polys[j]).bounds
                        bad.append('%s over %s: %.2f x %.2f mm' % (r, rs[j], bx[2] - bx[0], bx[3] - bx[1]))
    for r in refs:                               # solder points of the plugs come out on the other side
        for num, net, poly, hole, typ in parts[r]['pads']:
            if hole is None:
                continue
            for q in refs:
                if parts[q]['side'] != parts[r]['side'] and parts[q]['yard'].distance(poly) < 0.25:
                    bad.append('pin %s.%s comes out under %s (%.2f mm)' % (r, num, q, parts[q]['yard'].distance(poly)))
    screws = {r: Point(pl.POS[r][0], pl.POS[r][1]).buffer(SCREW) for r in refs if r.startswith('H') and r[1:].isdigit()}
    antenna = g.place(box(-14, -17.75, 14, -6.75), *pl.POS['U8'][:3])
    flat = []
    for r in refs:
        d = parts[r]
        for s, c in screws.items():
            if r != s and d['yard'].intersection(c).area > 0.02:
                bad.append('%s is under the screw head %s' % (r, s))
        if r != 'U8' and d['yard'].intersection(antenna).area > 0.02:
            bad.append('%s is in the antenna zone' % r)
        for num, net, poly, hole, typ in d['pads']:
            gap = edge.exterior.distance(poly) if edge.contains(poly) else -1
            if gap < 0.3 and r not in screws:
                bad.append('%s.%s is %.2f mm from the board edge' % (r, num, gap))
            flat.append((r, num, net, poly, 'FB' if hole is not None else d['side']))
        if r not in AT_EDGE and not edge.buffer(0.01).contains(d['yard']):
            bad.append('%s reaches over the board edge' % r)
    tree = STRtree([f[3] for f in flat])
    for i, f in enumerate(flat):
        for j in tree.query(f[3].buffer(0.2)):
            h = flat[j]
            if j > i and set(f[4]) & set(h[4]) and (f[2] != h[2] or f[2] is None) and f[0] != h[0]:
                dist = f[3].distance(h[3])
                if dist < 0.2:
                    bad.append('%s.%s to %s.%s only %.2f mm' % (f[0], f[1], h[0], h[1], dist))
    return bad


def links(parts):
    """shortest set of straight lines that joins every net except GND"""
    nets = {}
    for r, d in parts.items():
        for num, net, poly, hole, typ in d['pads']:
            if net and net != 'GND':
                nets.setdefault(net, []).append((poly.centroid.x, poly.centroid.y))
    out = []
    for net, pts in nets.items():
        left, tree = pts[1:], [pts[0]]
        while left:
            d, a, b = min(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2, a, b) for a in tree for b in left)
            left.remove(b)
            tree.append(b)
            if d > 0.01:
                out.append((net, a, b))
    return out


COLOR = {'GND': (120, 120, 120), 'VBAT': (225, 60, 40), 'BATP': (225, 60, 40), 'BATN': (150, 60, 160), 'VBUS': (235, 140, 20),
         '4V1': (200, 170, 0), 'V_OR': (170, 200, 0), '3V3': (30, 150, 60), '3V3_SW': (70, 180, 130), None: (190, 190, 190)}


def draw(parts, path, view=None, lines=True):
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = view or (-3, -3, pl.W + 3, pl.H + 5)
    s = 1560 / (x1 - x0)
    im = Image.new('RGB', (int((x1 - x0) * s), int((y1 - y0) * s)), 'white')
    dr = ImageDraw.Draw(im, 'RGBA')

    def pt(x, y):
        return ((x - x0) * s, (y - y0) * s)

    def poly(q, **k):
        for one in getattr(q, 'geoms', [q]):
            if not one.is_empty and one.geom_type == 'Polygon':
                dr.polygon([pt(*c) for c in one.exterior.coords], **k)
    font = ImageFont.truetype('arial.ttf', max(11, int(s * 0.85)))
    small = ImageFont.truetype('arial.ttf', max(8, int(s * 0.5)))
    poly(outline(), fill=(236, 244, 236), outline=(0, 0, 0))
    poly(g.place(box(-14, -17.75, 14, -6.75), *pl.POS['U8'][:3]), fill=(255, 0, 0, 25))
    for side in 'BF':
        for r, d in parts.items():
            if d['side'] == side:
                poly(d['yard'], fill=(90, 120, 255, 28) if side == 'B' else (255, 255, 255, 150), outline=(80, 100, 220) if side == 'B' else (110, 110, 110))
        for r, d in parts.items():
            if d['side'] == side:
                for num, net, q, hole, typ in d['pads']:
                    c = COLOR.get(net, (70, 130, 200))
                    poly(q, fill=c + (210,))
                    if hole is not None:
                        poly(hole, fill=(255, 255, 255, 255))
    if lines:
        for net, a, b in links(parts):
            dr.line([pt(*a), pt(*b)], fill=COLOR.get(net, (60, 90, 190)) + (150,), width=3 if net in COLOR else 1)
    for r, d in parts.items():
        c = d['yard'].centroid
        dr.text(pt(c.x, c.y), r, fill=(0, 0, 0) if d['side'] == 'F' else (30, 40, 170), font=font, anchor='mm')
        if s > 30:
            for num, net, q, hole, typ in d['pads']:
                if net:
                    dr.text(pt(q.centroid.x, q.centroid.y), net, fill=(0, 0, 0), font=small, anchor='mm')
    for mm in range(0, 81, 5):
        dr.text(pt(mm, y0 + 0.6), str(mm), fill=(120, 0, 0), font=small, anchor='mm')
        if mm <= 60:
            dr.text(pt(x0 + 0.8, mm), str(mm), fill=(120, 0, 0), font=small, anchor='mm')
    im.save(path)


if __name__ == '__main__':
    lost = [p['ref'] for p in board.PARTS if p['ref'] not in pl.POS]
    extra = [r for r in pl.POS if r not in board.by_ref()]
    if lost or extra:
        print('not placed:', lost, '| unknown:', extra)
        sys.exit(1)
    parts = build()
    bad = check(parts)
    print('\n'.join(bad) or 'no overlaps')
    ls = links(parts)
    print(len(parts), 'parts placed;', len(ls), 'links,', round(sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for _, a, b in ls)), 'mm in all')
    if len(sys.argv) > 1:
        draw(parts, Path(sys.argv[1]), tuple(map(float, sys.argv[2:6])) if len(sys.argv) > 5 else None)
    sys.exit(1 if bad else 0)
