"""Where KiCad 9 is installed. On another computer set the environment variable KICAD_DIR (the folder that holds bin and share)."""
import os
from pathlib import Path

ROOT = Path(os.environ.get('KICAD_DIR', 'D:/KiCad/9.0'))
SHARE = ROOT / 'share' / 'kicad'
CLI = str(ROOT / 'bin' / ('kicad-cli.exe' if os.name == 'nt' else 'kicad-cli'))
