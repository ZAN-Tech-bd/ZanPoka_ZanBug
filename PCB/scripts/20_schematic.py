"""Draw kicad/zan_beebot.kicad_sch from board.py. Re-running gives the same file (fixed IDs)."""
import json
import uuid
from pathlib import Path
import board as b
import sx
import symbols as S
from sx import Q

OUT = Path(__file__).resolve().parents[1] / 'kicad'
NAME = 'zan_beebot'
G = 2.54
NS = uuid.UUID('6f0b1f7e-2d8c-4a53-9d0e-5a4e42454554')


def uid(*a):
    return Q(uuid.uuid5(NS, '/'.join(map(str, a))))


ROOT = uid('root')
items, used, placed = [], {}, set()
parts = b.by_ref()
count = {'PWR': 0, 'FLG': 0}


def f(v):
    return f'{round(v, 4):g}'


def fx(size=1.27, just=None, hide=False, bold=False):
    font = ['font', ['size', str(size), str(size)]] + ([['bold', 'yes']] if bold else [])
    return ['effects', font] + ([['justify'] + just.split()] if just else []) + ([['hide', 'yes']] if hide else [])


def rot(x, y, a):
    """library point (y up) -> sheet offset (y down) for a symbol turned a degrees"""
    y = -y
    return {0: (x, y), 90: (y, -x), 180: (-x, -y), 270: (-y, x)}[a % 360]


def wire(x1, y1, x2, y2):
    items.append(['wire', ['pts', ['xy', f(x1), f(y1)], ['xy', f(x2), f(y2)]], ['stroke', ['width', '0'], ['type', 'default']],
                  ['uuid', uid('w', f(x1), f(y1), f(x2), f(y2))]])


def label(net, x, y, a):
    items.append(['global_label', Q(net), ['shape', 'passive'], ['at', f(x), f(y), str(a)], ['fields_autoplaced', 'yes'],
                  fx(just='right' if a in (180, 270) else 'left'), ['uuid', uid('l', net, f(x), f(y))],
                  ['property', Q('Intersheetrefs'), Q('${INTERSHEET_REFS}'), ['at', f(x), f(y), '0'], fx(hide=True)]])


def symbol(kind, ref, value, x, y, a=0, fields=(), ref_at=None, val_at=None, fp='', flags=()):
    lib_id, sym = S.get(kind)
    used[lib_id] = sym
    ta = '90' if a in (90, 270) else '0'
    rx, ry, rj = ref_at or (x, y - 2.794, None)
    vx, vy, vj = val_at or (x, y + 2.794, None)
    hide_ref = ref.startswith('#')
    node = ['symbol', ['lib_id', Q(lib_id)], ['at', f(x), f(y), str(a)], ['unit', '1'], ['exclude_from_sim', 'no'],
            ['in_bom', 'no' if 'nobom' in flags else 'yes'], ['on_board', 'yes'], ['dnp', 'yes' if 'dnp' in flags else 'no'],
            ['uuid', uid('s', ref)],
            ['property', Q('Reference'), Q(ref), ['at', f(rx), f(ry), ta], fx(just=rj, hide=hide_ref)],
            ['property', Q('Value'), Q(value), ['at', f(vx), f(vy), ta], fx(just=vj, hide=kind == 'HOLE')],
            ['property', Q('Footprint'), Q(fp), ['at', f(x), f(y), '0'], fx(hide=True)],
            ['property', Q('Datasheet'), Q('~' if not hide_ref else ''), ['at', f(x), f(y), '0'], fx(hide=True)],
            ['property', Q('Description'), Q(''), ['at', f(x), f(y), '0'], fx(hide=True)]]
    node += [['property', Q(k), Q(v), ['at', f(x), f(y), '0'], fx(hide=True)] for k, v in fields if v]
    node += [['pin', Q(q[0]), ['uuid', uid('p', ref, q[0])]] for q in S.pins(kind)]
    node.append(['instances', ['project', Q(NAME), ['path', Q('/' + ROOT), ['reference', Q(ref)], ['unit', '1']]]])
    items.append(node)


def power(kind, value, x, y):
    k = 'FLG' if kind == 'FLAG' else 'PWR'
    count[k] += 1
    symbol(kind, '#%s%02d' % (k, count[k]), value, x, y, val_at=(x, y + 3.81 if kind == 'GND' else y - 3.81, None), flags=())


def put(ref, gx, gy, a=0, **kw):
    """place a part at grid position and connect every pin to a named label"""
    q = parts[ref]
    placed.add(ref)
    x, y, kind = gx * G, gy * G, q['sym']
    buy = {'JLC': 'JLCPCB', 'FEE': 'JLCPCB (fee)', 'LCSC': 'hand, LCSC', 'BD': 'hand, Bangladesh'}.get(q['buy'], '')
    flags = {'OPT': ('dnp', 'nobom'), 'NONE': ('nobom',)}.get(q['buy'], ())
    symbol(kind, ref, q['value'], x, y, a, (('LCSC', q['code']), ('Buy', buy), ('Note', q['note'])), fp=q['fp'], flags=flags, **kw)
    nets, seen = S.resolve(q), {}
    for num, _, px, py, pa, _ in S.pins(kind):
        dx, dy = rot(px, py, a)
        ex, ey = x + dx, y + dy
        key = (f(ex), f(ey))
        if key in seen:
            assert seen[key] == nets[num], (ref, num)
            continue
        seen[key] = nets[num]
        out = (pa + 180 + a) % 360                     # direction pointing away from the body, sheet view
        ux, uy = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[out]
        if nets[num] is None:
            items.append(['no_connect', ['at', f(ex), f(ey)], ['uuid', uid('nc', ref, num)]])
            continue
        ox, oy = ex + ux * G, ey + uy * G
        wire(ex, ey, ox, oy)
        two = len(S.pins(kind)) == 2
        if nets[num] == 'GND' and (two or uy == 1):
            power('GND', 'GND', ox, oy)
        else:
            label(nets[num], ox, oy, 180 if ux < 0 else 0)


def rows(gx, gy, refs, pitch=3):
    for k, ref in enumerate(refs.split()):
        kind = parts[ref]['sym']
        put(ref, gx, gy + k * pitch, 90 if kind in ('R', 'C', 'L', 'NTC', 'MIC') else 0)


def frame(gx, gy, gw, gh, title, note=''):
    items.append(['rectangle', ['start', f(gx * G), f(gy * G)], ['end', f((gx + gw) * G), f((gy + gh) * G)],
                  ['stroke', ['width', '0.3'], ['type', 'default']], ['fill', ['type', 'none']], ['uuid', uid('fr', title)]])
    text(title, gx + .6, gy + 1.5, 2.54, True)
    if note:
        text(note, gx + .6, gy + gh - .5, 1.524)


def text(t, gx, gy, size=1.524, bold=False):
    items.append(['text', Q(t), ['exclude_from_sim', 'no'], ['at', f(gx * G), f(gy * G), '0'], fx(size, 'left bottom', bold=bold), ['uuid', uid('t', t)]])


def ic(ref, gx, gy, up, down):
    put(ref, gx, gy, ref_at=(gx * G, (gy - up) * G, None), val_at=(gx * G, (gy + down) * G, None))


# ---- sheet A2, positions in 2.54 mm steps --------------------------------------------------------
frame(5, 4, 72, 40, 'A  Pack input and protection', 'BATN is the pack minus. It is NOT board ground: Q3 sits between them.')
ic('J1', 12, 12, 2.5, 2.5)
put('Q1', 28, 12, ref_at=(25 * G, 10 * G, None), val_at=(24.5 * G, 14.5 * G, None))
put('Q2', 28, 23, ref_at=(25 * G, 21 * G, None), val_at=(24.5 * G, 25.5 * G, None))
ic('U1', 17, 34, 3.5, 3.5)
ic('Q3', 41, 34, 3.5, 3.5)
rows(48, 9, 'R1 R2 C1 R3 C2')
rows(66, 9, 'D5 R4')

frame(79, 4, 66, 40, 'B  USB-C', 'U10 pin 5 stays open. On VBUS the data line would lock the motors; on 3V3 a dead robot would hold the CC pins down.')
ic('J5', 89, 17, 11, 12.5)
ic('U10', 113, 32, 6, 7)
rows(120, 8, 'R17 R18 D1 R16 R19 R20')
rows(137, 8, 'C12')

frame(147, 4, 83, 40, 'C  Charger, 8.3 V 0.5 A', 'VBAT_GND goes to board ground, not to pack minus. DM and DP stay open on purpose.')
ic('U2', 163, 15, 9, 9)
put('Q5', 160, 34, ref_at=(157 * G, 32 * G, None), val_at=(156 * G, 36.5 * G, None))
rows(187, 9, 'C3 L1 C4 R5 R6 C5 R7 C6 C7 C8')
rows(204, 9, 'C9 R8 C10 C11 D6 R9 R10 R11 R12 RT1')
rows(221, 9, 'R13 D7 R14 R61 R15')

frame(5, 46, 88, 42, 'D  Supplies: 4.1 V and 3.3 V', 'The power switch only pulls EN to ground. USB alone keeps 3.3 V alive through D4.')
ic('U3', 18, 55, 4, 4.5)
ic('SW1', 18, 65, 3, 3.5)
ic('U4', 17, 76, 2.5, 4)
put('Q6', 35, 77, ref_at=(32 * G, 75 * G, None), val_at=(31.5 * G, 79.5 * G, None))
rows(45, 51, 'C13 C14 C15 D2 L2 C16 C17 C18')
rows(63, 51, 'R21 R22 R23 C19 C20 C21 C22 R38')
rows(81, 51, 'D3 D4 C23 C24 C31')

frame(95, 46, 86, 42, 'E  Motors and encoders', 'Q4 locks both motors while USB is plugged in. Black wire is encoder plus, blue is encoder ground.')
ic('U6', 109, 58, 6.5, 6.5)
put('Q4', 107, 74, ref_at=(104 * G, 72 * G, None), val_at=(103.5 * G, 76.5 * G, None))
ic('J2', 127, 55, 3.5, 4)
ic('J3', 127, 70, 3.5, 4)
rows(151, 51, 'C25 C26 C27 C28 C29 C30 R32 R33 R34 R35 R36 R37')
rows(169, 51, 'R24 R25 R26 R27 R28 R29 R30 R31')

frame(183, 46, 47, 42, 'F  Speaker')
ic('U5', 196, 55, 4, 4.5)
ic('SW2', 196, 65, 3, 3.5)
ic('J4', 192, 76, 2, 2.5)
rows(219, 51, 'C32 C33 R39 R40 R41 R42 R43')

frame(5, 90, 96, 43, 'H  Microcontroller and audio memory', 'All 36 pins are used. IO35-37 are free only on the N8R2 version.')
put('U8', 21, 110, ref_at=(28 * G, 98 * G, None), val_at=(21 * G, 124.5 * G, None))
put('U7', 52, 101, ref_at=(56 * G, 95.5 * G, None), val_at=(58 * G, 107 * G, None))
rows(72, 95, 'C40 C41 R51 C42 C43 R52 R62 R63')
rows(90, 95, 'R53 R54 C44 R55 R56 C45')

frame(103, 90, 57, 43, 'G  Microphone')
put('U9', 114, 99, ref_at=(118 * G, 96.5 * G, None), val_at=(119 * G, 102 * G, None))
rows(132, 95, 'R44 C34 R45 MK1 C35 R46 R47')
rows(150, 95, 'C36 R48 R49 C37 C38 R50 C39')

frame(162, 90, 68, 43, 'I  Buttons and eyes', 'Buttons pull to ground; the module supplies the pull-ups.')
rows(173, 95, 'S1 S2 S3 S4 S5 S6 S7')
rows(192, 95, 'D8 D9 D10 D11')
rows(210, 95, 'R57 R59 R60 R58')
ic('J6', 194, 113, 2.5, 3.5)

frame(5, 135, 155, 26, 'J  Test pads, holes, and nets marked as supplied')
for k in range(1, 10):
    put('TP%d' % k, 9 + (k - 1) * 9, 141, ref_at=((9 + (k - 1) * 9) * G, 139 * G, None), val_at=((9 + (k - 1) * 9) * G, 138 * G, None))
for k in range(1, 5):
    put('H%d' % k, 93 + (k - 1) * 7, 141, ref_at=((93 + (k - 1) * 7) * G, 139 * G, None))
for k, net in enumerate(b.FLAGS):
    gx = 9 + k * 14
    power('FLAG', 'PWR_FLAG', gx * G, 152 * G)
    wire(gx * G, 152 * G, gx * G, 153 * G)
    power('GND', 'GND', gx * G, 153 * G) if net == 'GND' else label(net, gx * G, 153 * G, 0)

missing = set(parts) - placed
assert not missing, missing

sheet = ['kicad_sch', ['version', '20250114'], ['generator', Q('eeschema')], ['generator_version', Q('9.0')], ['uuid', ROOT], ['paper', Q('A2')],
         ['title_block', ['title', Q('Zan BeeBOT')], ['date', Q('2026-12-25')], ['rev', Q('A')], ['comment', '1', Q('Built from PCB/scripts/board.py; plan in PCB/WIRING-PLAN.md')]],
         ['lib_symbols'] + [used[k] for k in sorted(used)]] + items + [['sheet_instances', ['path', Q('/'), ['page', Q('1')]]], ['embedded_fonts', 'no']]
OUT.mkdir(exist_ok=True)
(OUT / (NAME + '.kicad_sch')).write_text(sx.dump(sheet) + '\n', encoding='utf-8', newline='\n')

uri = '${KIPRJMOD}/lib/zan_beebot.%s'
(OUT / 'sym-lib-table').write_text('(sym_lib_table\n  (version 7)\n  (lib (name "zan_beebot")(type "KiCad")(uri "%s")(options "")(descr ""))\n)\n' % (uri % 'kicad_sym'), encoding='utf-8')
(OUT / 'fp-lib-table').write_text('(fp_lib_table\n  (version 7)\n  (lib (name "zan_beebot")(type "KiCad")(uri "%s")(options "")(descr ""))\n)\n' % (uri % 'pretty'), encoding='utf-8')
pro = OUT / (NAME + '.kicad_pro')
if not pro.exists():
    pro.write_text(json.dumps({'meta': {'filename': NAME + '.kicad_pro', 'version': 3}, 'sheets': [[str(ROOT), 'Root']]}, indent=2), encoding='utf-8')
print('drawn:', len(placed), 'parts,', sum(1 for q in items if q[0] == 'global_label'), 'labels,', count)
