"""Compare the connections KiCad exported with a table typed separately from the datasheets, pin number by pin number.

AUDIT is written by hand from PARTS-VERIFICATION.md, not generated from board.py or symbols.py, so a wrong pin number in
a symbol or a wrong net in board.py shows up here. '-' = must stay open.
"""
import sys
from pathlib import Path
import board as b
import sx

NET = Path(__file__).resolve().parents[1] / 'kicad' / 'out' / 'zan_beebot.net'
AUDIT = {
    'U1': 'PROT_OD PROT_OC U1_CS U1_VC U1_VDD BATN',
    'U2': '- - CHG_VSET CHG_NTC - CHG_LED CHG_TIME - - - CHG_ISET CHG_EN CHG_VIN CHG_BST CHG_LX CHG_LX CHG_LX GND '
          'CHG_VSYS CHG_VSYS VBAT VBAT CHG_BATM GND GND',
    'U3': 'BUCK_BOOT VBAT PWR_EN BUCK_SS BUCK_FB BUCK_COMP GND BUCK_PH',
    'U4': 'V_OR GND V_OR - 3V3',
    'U5': 'AMP_CTRL AMP_LRCK AMP_BCLK AMP_DATA SPK_N 4V1 GND SPK_P GND',
    'U6': 'M_SLEEP ML_A ML_SNS ML_B MR_B MR_SNS MR_A - M_BIN1 M_BIN2 M_VCP VBAT GND M_VINT M_AIN2 M_AIN1 GND',
    'U7': 'FL_CS FL_DO FL_IO2 GND FL_DI FL_CLK FL_IO3 3V3',
    'U8': 'GND 3V3 EN SW3V3_N CHG_STAT VBUS_DET ENC_RA ENC_RB BTN_GO BTN_RIGHT BTN_PAUSE BTN_BACK USB_DM USB_DP '
          'VBAT_ADC AMP_CTRL_IO MIC_ADC BTN_CLEAR BTN_LEFT ENC_LA ENC_LB M_AIN1 M_AIN2 M_BIN2 M_BIN1 M_SLEEP_IO '
          'FL_CS I2S_DATA I2S_BCLK I2S_LRCK FL_DO FL_CLK FL_DI EYE_G EYE_R RXD0 TXD0 BTN_FWD BATM_ADC GND GND',
    'U9': 'MIC_BIAS GND MIC_INN MIC_OUT 3V3_SW',
    'U10': 'USB_DM GND USB_DP CC2 - CC1',
    'Q1': 'Q1_G VBAT BATP', 'Q2': 'PROT_OD BATM BATM_SW', 'Q3': 'BATN PROT_D GND PROT_OC PROT_D PROT_OD',
    'Q4': 'VBUS GND M_SLEEP', 'Q5': 'CHG_Q5B GND CHG_STAT', 'Q6': 'SW3V3_N 3V3 3V3_SW',
    'D1': 'VBUS GND', 'D2': 'BUCK_PH GND', 'D3': 'V_OR 4V1', 'D4': 'V_OR VBUS', 'D5': 'U1_VC BATN', 'D6': 'CHG_BATM GND',
    'D7': 'GND CHG_LEDA', 'D8': 'EYE_RL V_OR', 'D9': 'EYE_GL V_OR', 'D10': 'EYE_GR V_OR', 'D11': 'EYE_RR V_OR',
    'J1': 'BATN BATM BATP', 'J2': 'ML_A 3V3_SW ENC_LA ENC_LB GND ML_B', 'J3': 'MR_A 3V3_SW ENC_RA ENC_RB GND MR_B',
    'J4': 'SPK_P SPK_N', 'J6': 'V_OR EYE_R EYE_G GND', 'MK1': 'GND MIC_P'}
NAMED = {'J5': {'A1': 'GND', 'B1': 'GND', 'A12': 'GND', 'B12': 'GND', 'A4': 'VBUS', 'B4': 'VBUS', 'A9': 'VBUS', 'B9': 'VBUS',
                'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM', 'A8': '-', 'B8': '-', 'S1': 'GND'},
         'SW1': {'1': 'GND', '2': 'PWR_EN', '3': '-', 'SH': 'GND'}, 'SW2': {'1': 'GND', '2': 'AMP_CTRL', '3': '-', 'SH': 'GND'}}


def exported():
    root = sx.parse(NET.read_text(encoding='utf-8'))
    comps = {str(sx.kid(c, 'ref')[1]): c for c in sx.kids(sx.kid(root, 'components'), 'comp')}
    pins = {}
    for n in sx.kids(sx.kid(root, 'nets'), 'net'):
        name = str(sx.kid(n, 'name')[1])
        for q in sx.kids(n, 'node'):
            pins[(str(sx.kid(q, 'ref')[1]), str(sx.kid(q, 'pin')[1]))] = '-' if name.startswith('unconnected-') else name.lstrip('/')
    return comps, pins


def main():
    comps, pins = exported()
    bad = []
    want = {r: {str(i + 1): n for i, n in enumerate(v.split())} for r, v in AUDIT.items()}
    want.update(NAMED)
    checked = 0
    for ref, table in want.items():
        have = {p: n for (r, p), n in pins.items() if r == ref}
        for p in sorted(set(table) | set(have)):
            checked += 1
            if table.get(p) != have.get(p):
                bad.append('%s pin %s: datasheet table says %s, schematic has %s' % (ref, p, table.get(p), have.get(p)))
    # every other part: against board.py
    for q in b.PARTS:
        if q['ref'] in want or not q['nets']:
            continue
        for p, n in q['nets'].items():
            checked += 1
            if pins.get((q['ref'], p)) != n:
                bad.append('%s pin %s: board.py says %s, schematic has %s' % (q['ref'], p, n, pins.get((q['ref'], p))))
    refs = {q['ref'] for q in b.PARTS}
    if refs != set(comps):
        bad.append('parts differ: %s' % (refs ^ set(comps)))
    for q in b.PARTS:
        fp = sx.kid(comps[q['ref']], 'footprint') if q['ref'] in comps else None
        if fp is None or str(fp[1]) != q['fp']:
            bad.append('%s footprint %s' % (q['ref'], fp))
    alone = {}
    for (r, p), n in pins.items():
        alone.setdefault(n, []).append(r)
    bad += ['net %s has one pin only' % n for n, v in alone.items() if n != '-' and len(v) < 2]
    print('checked %d pins on %d parts, %d nets' % (checked, len(comps), len(alone) - 1))
    print('\n'.join(bad) if bad else 'all agree')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
