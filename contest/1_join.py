#!/usr/bin/env python3
"""Joins Sega's own compiled files into the June 1991 score contest version of Sonic 1. As a check it also joins the ordinary first release."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import SONIC1, OUT
from s28 import join, report, CONTEST, RETAIL
USA = os.path.join(SONIC1, 'USA')
SAME = [os.path.join(USA, *f) for f in (('TBL.S28',), ('ACTTBL.S28',), ('DATA', 'DATA.S28'), ('SOUND', 'HEGBNK.S28'))]
out = os.path.join(OUT, 'contest'); os.makedirs(out, exist_ok=True)
ok = True
for name, code, want in (('Sonic1-first-release-check.bin', ('AC.S28',), RETAIL), ('Sonic1-contest.bin', ('OBJ', 'AC.S28'), CONTEST)):
    rom = join([os.path.join(USA, *code)] + SAME)
    ok &= report(name, rom, want)
    open(os.path.join(out, name), 'wb').write(rom)
sys.exit(not ok)
