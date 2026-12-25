"""Rebuild from board.py and run the checks. Usage: python 90_check.py [sch] [pcb]   (default: sch)

sch: tables, symbols, schematic, KiCad electrical check, connection audit
pcb: KiCad layout check with schematic comparison
Exit code 0 only if everything passes.
"""
import json
import shutil
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import kicad_path

HERE = Path(__file__).resolve().parent
KICAD = HERE.parent / 'kicad'
OUT = KICAD / 'out'
CLI = kicad_path.CLI
NAME = 'zan_beebot'


def run(*cmd, cwd=HERE, limit=110):
    r = sp.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=limit)
    return r.returncode, (r.stdout + r.stderr).strip()


def show(title, code, text, lines=3):
    print('%-28s %s' % (title, 'ok' if code == 0 else 'FAILED (%d)' % code))
    if text:
        print('   ' + '\n   '.join(text.splitlines()[-lines:]))
    return code != 0


def erc():
    code, text = run(CLI, 'sch', 'erc', '--severity-all', '--exit-code-violations', '--format', 'json', '-o', OUT / 'erc.json', KICAD / (NAME + '.kicad_sch'))
    found = [v for s in json.loads((OUT / 'erc.json').read_text(encoding='utf-8'))['sheets'] for v in s['violations']]
    return code, '\n'.join('%s %s: %s' % (v['severity'], v['type'], ' + '.join(i['description'] for i in v['items'])) for v in found) or 'no errors, no warnings'


def netlist():
    d = OUT / 'net'                       # a copy, so the two KiCad runs do not fight over one lock file
    d.mkdir(parents=True, exist_ok=True)
    for ext in ('.kicad_sch', '.kicad_pro'):
        shutil.copy(KICAD / (NAME + ext), d)
    return run(CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', OUT / (NAME + '.net'), d / (NAME + '.kicad_sch'))


def drc():
    code, _ = run(CLI, 'pcb', 'drc', '--schematic-parity', '--severity-all', '--exit-code-violations', '--format', 'json', '-o', OUT / 'drc.json', KICAD / (NAME + '.kicad_pcb'))
    j = json.loads((OUT / 'drc.json').read_text(encoding='utf-8'))
    found = j['violations'] + j['unconnected_items'] + j['schematic_parity']
    kinds = {}
    for v in found:
        kinds[(v['severity'], v['type'])] = kinds.get((v['severity'], v['type']), 0) + 1
    return code, '\n'.join('%4d %s %s' % (n, *k) for k, n in sorted(kinds.items())) or 'no errors, no warnings, all connected, matches the schematic'


if __name__ == '__main__':
    what = sys.argv[1:] or ['sch']
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    if 'sch' in what:
        for s in ('05_plan_tables.py', 'symbols.py', '20_schematic.py'):
            bad += show(s, *run(sys.executable, s))
        with ThreadPoolExecutor() as pool:
            a, b = pool.submit(erc), pool.submit(netlist)
            bad += show('KiCad electrical check', *a.result(), lines=30)
            bad += show('connection export', *b.result())
        bad += show('pin audit', *run(sys.executable, '25_net_audit.py'), lines=30)
    if 'pcb' in what:
        bad += show('KiCad layout check', *drc(), lines=60)
    sys.exit(1 if bad else 0)
