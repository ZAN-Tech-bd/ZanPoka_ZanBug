"""Fill the generated tables in WIRING-PLAN.md from board.py."""
import re
from pathlib import Path
import board as b

PLAN = Path(__file__).resolve().parents[1] / 'WIRING-PLAN.md'
MODULE_PIN = {4: 4, 5: 5, 6: 6, 7: 7, 15: 8, 16: 9, 17: 10, 18: 11, 8: 12, 19: 13, 20: 14, 3: 15, 46: 16, 9: 17, 10: 18, 11: 19,
              12: 20, 13: 21, 14: 22, 21: 23, 47: 24, 48: 25, 45: 26, 0: 27, 35: 28, 36: 29, 37: 30, 38: 31, 39: 32, 40: 33,
              41: 34, 42: 35, 44: 36, 43: 37, 2: 38, 1: 39}
WHY = {'FL_CS': 'memory select; must be high at start, R52', 'BATM_ADC': 'middle of the pack, analog', 'VBAT_ADC': 'pack voltage, analog',
       'MIC_ADC': 'microphone, analog', 'SW3V3_N': 'encoder and mic supply, low = on', 'CHG_STAT': 'charge light, low = on',
       'VBUS_DET': 'USB present; wakes the chip', 'M_SLEEP_IO': 'motor driver on; must be low at start, R33',
       'AMP_CTRL_IO': 'amplifier on; must be low at start, R43', 'EYE_R': 'red eyes, low = on', 'EYE_G': 'green eyes, low = on'}


def why(net):
    if net in WHY:
        return WHY[net]
    for pre, text in (('BTN_', 'button; wakes the chip'), ('ENC_', 'encoder'), ('M_', 'motor'), ('I2S_', 'sound to the amplifier'),
                      ('FL_', 'audio memory'), ('USB_', 'USB'), ('TXD', 'serial test pad'), ('RXD', 'serial test pad')):
        if net.startswith(pre):
            return text
    return ''


COMMON = {'C318884': 'TS-1187A button', 'C144397': 'XH-6 plug', 'C22435661': 'MSK12C02 slide switch', 'C144394': 'XH-3 plug',
          'C158012': 'XH-2 plug', 'C128692': 'coil 10 uH', 'C128686': 'coil 2.2 uH', 'C165948': 'USB-C socket TYPE-C-31-M-12'}


def nat(s):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]


def pins():
    rows = dict(b.GPIO)
    rows.update({19: 'USB_DM', 20: 'USB_DP', 43: 'TXD0', 44: 'RXD0'})
    out = ['| GPIO | Module pin | Net | Use |', '|---|---|---|---|']
    return out + ['| IO%d | %d | %s | %s |' % (g, MODULE_PIN[g], rows[g], why(rows[g])) for g in sorted(rows)]


def nets():
    out = ['| Net | A | Connects |', '|---|---|---|']
    for net, use in sorted(b.nets().items(), key=lambda kv: (-b.AMPS.get(kv[0], 0), kv[0])):
        refs = ', '.join('%s.%s' % (r, re.sub(r'[~{}_]|(?<=\w)/.*', '', p) if len(p) > 1 else p) for r, p in sorted(use, key=lambda x: nat(x[0])))
        out.append('| %s | %s | %s |' % (net, b.AMPS.get(net, ''), refs))
    return out


def opened():
    rows = ['%s %s' % (p['ref'], ', '.join(k.replace('_{', '').replace('}', '') for k, v in p['nets'].items() if v is None)) for p in b.PARTS
            if None in p['nets'].values()]
    return ['- ' + r for r in rows]


def lines():
    g = {}
    for p in b.PARTS:
        if p['buy'] != 'NONE':
            name = COMMON.get(p['code'], p['value'])
            g.setdefault((p['buy'], name, p['code'], p['fp'].split(':')[1], p['usd'], p['bdt']), []).append(p['ref'])
    return g


def bom():
    names = {'JLC': 'JLCPCB, no fee', 'FEE': 'JLCPCB, **fee**', 'LCSC': 'LCSC, by hand', 'BD': 'Bangladesh, by hand', 'OPT': 'not fitted'}
    out = ['| Refs | Qty | Part | LCSC code | Bought |', '|---|---|---|---|---|']
    for (buy, val, code, fp, usd, bdt), refs in sorted(lines().items(), key=lambda kv: (list(names).index(kv[0][0]), nat(kv[1][0]))):
        out.append('| %s | %d | %s | %s | %s |' % (', '.join(sorted(refs, key=nat)), len(refs), val, code or '—', names[buy]))
    return out


if __name__ == '__main__':
    t = PLAN.read_text(encoding='utf-8')
    for tag, rows in (('PINS', pins()), ('NETS', nets()), ('OPEN', opened()), ('BOM', bom())):
        t, n = re.subn(r'(<!-- %s -->\n).*?(<!-- /%s -->)' % (tag, tag), lambda m: m.group(1) + '\n'.join(rows) + '\n' + m.group(2), t, flags=re.S)
        assert n == 1, tag
    PLAN.write_text(t, encoding='utf-8', newline='\n')
    print('tables written:', len(pins()) - 2, 'pins,', len(nets()) - 2, 'nets,', len(bom()) - 2, 'part lines')
