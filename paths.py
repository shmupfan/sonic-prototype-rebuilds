"""Where everything is. Put your own files in inputs/ (see inputs/README.md); nothing in there is ever changed."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get('SONIC_INPUTS', os.path.join(ROOT, 'inputs'))
SONIC1 = os.path.join(IN, 'release', 'SONIC1')
SONIC2 = os.path.join(IN, 'release', 'SONIC2')
SONIC3IN1 = os.path.join(IN, 'release', 'SONIC3in1')
S1DISASM = os.path.join(IN, 's1disasm')
S2DISASM = os.path.join(IN, 's2disasm')
PICTURES = os.path.join(IN, 'pictures')
WORK = os.path.join(ROOT, 'work')
OUT = os.path.join(ROOT, 'output')
for d in (WORK, OUT): os.makedirs(d, exist_ok=True)
