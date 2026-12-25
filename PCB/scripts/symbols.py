"""Symbols used on the board: stock KiCad ones read from the library, and our own for chips KiCad lacks.

Pin tables of our own symbols are typed from the datasheet pages named in each entry.
Run directly to write kicad/lib/zan_beebot.kicad_sym.
"""
import copy
import functools
from pathlib import Path
import kicad_path
import sx
from sx import Q

STOCK = kicad_path.SHARE / 'symbols'
OWN_LIB = Path(__file__).resolve().parents[1] / 'kicad' / 'lib' / 'zan_beebot.kicad_sym'

STOCK_ID = {
    'R': 'Device:R', 'C': 'Device:C', 'L': 'Device:L', 'LED': 'Device:LED', 'SCH': 'Device:D_Schottky', 'ZEN': 'Device:D_Zener',
    'MIC': 'Device:Microphone', 'NTC': 'Device:Thermistor_NTC', 'BTN': 'Switch:SW_Push',
    'CONN2': 'Connector_Generic:Conn_01x02', 'CONN3': 'Connector_Generic:Conn_01x03',
    'CONN4': 'Connector_Generic:Conn_01x04', 'CONN6': 'Connector_Generic:Conn_01x06',
    'NFET': 'Transistor_FET:2N7002', 'PFET': 'Transistor_FET:AO3401A', 'NPN': 'Transistor_BJT:MMBT3904',
    'SRV05': 'Power_Protection:SRV05-4', 'W25Q': 'Memory_Flash:W25Q128JVS', 'LMV321': 'Amplifier_Operational:LMV321',
    'ME6211': 'Regulator_Linear:ME6211C33M5', 'TP': 'Connector:TestPoint', 'HOLE': 'Mechanical:MountingHole',
    'USBC': 'Connector:USB_C_Receptacle_USB2.0_16P', 'S3': 'RF_Module:ESP32-S3-WROOM-1',
    'GND': 'power:GND', 'FLAG': 'power:PWR_FLAG'}

pi, i, o, p, b, oc = 'power_in', 'input', 'output', 'passive', 'bidirectional', 'open_collector'
OWN = {  # name: (ref letter, description, left pins, right pins); a pin is (number, name, type)
    # HY2120 DS V15 p.7
    'HY2120': ('U', '2-cell Li-ion protection', [('5', 'VDD', pi), ('4', 'VC', i), ('6', 'VSS', pi)],
               [('1', 'OD', o), ('2', 'OC', o), ('3', 'CS', i)]),
    # HJ8205 rev 12 p.1
    'HJ8205': ('Q', 'Two N-MOSFETs with joined drains', [('1', 'S1', p), ('6', 'G1', i), ('2', 'D', p)],
               [('3', 'S2', p), ('4', 'G2', i), ('5', 'D', p)]),
    # IP2326 V1.11 p.2
    'IP2326': ('U', '2-cell charger from 5 V with balancing',
               [('13', 'VIN', pi), ('12', 'EN', i), ('11', 'ISET', p), ('7', 'TIME_SET', p), ('3', 'VSET', p), ('4', 'NTC', p),
                ('8', 'VIN_UVSET', p), ('9', 'VIN_OVSET', p), ('10', 'CON_SEL', p), ('1', 'DM', p), ('2', 'DP', p),
                ('5', 'BAT_STAT', o), ('6', 'LED', o)],
               [('14', 'BST', p), ('15', 'LX', p), ('16', 'LX', p), ('17', 'LX', p), ('19', 'VSYS', p), ('20', 'VSYS', p),
                ('21', 'VOUT', p), ('22', 'VOUT', p), ('23', 'VBATM', p), ('24', 'VBAT_GND', p), ('18', 'PGND', pi), ('25', 'EP', p)]),
    # TPS54331 SLVS839B p.4
    'TPS54331': ('U', '3 A step-down supply', [('2', 'VIN', pi), ('3', 'EN', i), ('4', 'SS', p), ('6', 'COMP', p)],
                 [('1', 'BOOT', p), ('8', 'PH', o), ('5', 'VSENSE', i), ('7', 'GND', pi)]),
    # NS4168 V1.2 p.2
    'NS4168': ('U', 'Digital-input speaker amplifier', [('1', 'CTRL', i), ('2', 'LRCLK', i), ('3', 'BCLK', i), ('4', 'SDATA', i)],
               [('6', 'VDD', pi), ('8', 'VoP', o), ('5', 'VoN', o), ('7', 'GND', pi), ('9', 'EP', p)]),
    # HR8833 V1.2 p.15
    'HR8833': ('U', 'Two motor drivers', [('1', 'nSLEEP', i), ('16', 'AIN1', i), ('15', 'AIN2', i), ('9', 'BIN1', i), ('10', 'BIN2', i),
                                         ('8', 'nFAULT', oc), ('14', 'VINT', p), ('11', 'VCP', p), ('12', 'VM', pi)],
               [('2', 'AOUT1', o), ('4', 'AOUT2', o), ('3', 'AISEN', p), ('7', 'BOUT1', o), ('5', 'BOUT2', o), ('6', 'BISEN', p),
                ('13', 'GND', pi), ('17', 'EP', p)]),
    # MSK12C02 drawing: middle leg is common; SH = metal shell
    'SPDT': ('SW', 'Slide switch', [('2', 'B', p)], [('1', 'A', p), ('3', 'C', p), ('SH', 'SH', p)]),
}


def _fx(hide=False, just=None, size=1.27):
    e = ['effects', ['font', ['size', str(size), str(size)]]]
    if just:
        e.append(['justify'] + just.split())
    if hide:
        e.append(['hide', 'yes'])
    return e


def _prop(k, v, x, y, **kw):
    return ['property', Q(k), Q(v), ['at', f'{x:g}', f'{y:g}', '0'], _fx(**kw)]


def _own(name):
    ref, desc, left, right = OWN[name]
    half = 12.7 if name not in ('SPDT', 'HJ8205') else 7.62
    n = max(len(left), len(right))
    top = 2.54 * (n // 2)
    y0, y1 = top + 2.54, top - 2.54 * n
    pins = []
    for side, x, ang in ((left, -half - 2.54, 0), (right, half + 2.54, 180)):
        for k, (num, pname, typ) in enumerate(side):
            pins.append(['pin', typ, 'line', ['at', f'{x:g}', f'{top - 2.54 * k:g}', str(ang)], ['length', '2.54'],
                         ['name', Q(pname), _fx()], ['number', Q(num), _fx()]])
    box = ['rectangle', ['start', f'{-half:g}', f'{y0:g}'], ['end', f'{half:g}', f'{y1:g}'],
           ['stroke', ['width', '0.254'], ['type', 'default']], ['fill', ['type', 'background']]]
    return ['symbol', Q(name), ['pin_names', ['offset', '1.016']], ['exclude_from_sim', 'no'], ['in_bom', 'yes'], ['on_board', 'yes'],
            _prop('Reference', ref, -half, y0 + 1.27, just='left bottom'), _prop('Value', name, -half, y1 - 1.27, just='left top'),
            _prop('Footprint', '', 0, 0, hide=True), _prop('Datasheet', '~', 0, 0, hide=True), _prop('Description', desc, 0, 0, hide=True),
            ['symbol', Q(name + '_0_1'), box], ['symbol', Q(name + '_1_1')] + pins, ['embedded_fonts', 'no']]


@functools.lru_cache(None)
def _text(lib):
    return (STOCK / (lib + '.kicad_sym')).read_text(encoding='utf-8')


def _stock(lib, name):
    t = _text(lib)
    k = t.index('\n\t(symbol "%s"\n' % name) + 2
    depth, quoted, j = 0, False, k
    while True:
        c = t[j]
        if quoted:
            if c == '\\':
                j += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if not depth:
                break
        j += 1
    s = sx.parse(t[k:j + 1])
    ext = sx.kid(s, 'extends')
    if not ext:
        return s
    base = copy.deepcopy(_stock(lib, ext[1]))          # flatten: parent's drawing, child's fields
    own = {q[1]: q for q in sx.kids(s, 'property')}
    out = []
    for x in base:
        if isinstance(x, list) and x[0] == 'property':
            x = own.pop(x[1], x)
        elif isinstance(x, list) and x[0] == 'symbol':
            x[1] = Q(name + x[1][len(ext[1]):])
        elif isinstance(x, list) and x[0] == 'embedded_fonts':
            out += own.values()
            own = {}
        out.append(x)
    out[1] = Q(name)
    return out


@functools.lru_cache(None)
def get(kind):
    """-> (library id, symbol definition named with that id)"""
    if kind in OWN:
        lib_id, s = 'zan_beebot:' + kind, _own(kind)
    else:
        lib_id = STOCK_ID[kind]
        s = copy.deepcopy(_stock(*lib_id.split(':')))
    s[1] = Q(lib_id)
    return lib_id, s


@functools.lru_cache(None)
def pins(kind):
    """[(number, name, x, y, angle, type)] in library coordinates (y up)"""
    out = []
    for u in sx.kids(get(kind)[1], 'symbol'):
        for q in sx.kids(u, 'pin'):
            at = sx.kid(q, 'at')
            out.append((str(sx.kid(q, 'number')[1]), str(sx.kid(q, 'name')[1]), float(at[1]), float(at[2]), int(float(at[3])), q[1]))
    return out


def resolve(part):
    """part from board.py -> {pin number: net or None}; every pin must be named or the build stops"""
    ps = pins(part['sym'])
    names, nums = {q[1] for q in ps}, {q[0] for q in ps}
    out = {}
    for key, net in part['nets'].items():
        hit = [q[0] for q in ps if q[1] == key] if key in names and key not in ('~',) or key == '~' and part['sym'] == 'LMV321' else [key]
        assert hit and all(h in nums for h in hit), (part['ref'], key)
        for h in hit:
            assert h not in out, (part['ref'], key, h)
            out[h] = net
    missing = nums - set(out)
    assert not missing, (part['ref'], 'pins without a decision', missing)
    return out


if __name__ == '__main__':
    lib = ['kicad_symbol_lib', ['version', '20241209'], ['generator', Q('kicad_symbol_editor')], ['generator_version', Q('9.0')]]
    lib += [_own(n) for n in OWN]
    OWN_LIB.parent.mkdir(parents=True, exist_ok=True)
    OWN_LIB.write_text(sx.dump(lib) + '\n', encoding='utf-8', newline='\n')
    import board
    total = sum(len(resolve(q)) for q in board.PARTS)
    print('own symbols:', len(OWN), '| parts resolved:', len(board.PARTS), '| pins decided:', total)
