#!/usr/bin/env python3
"""Builds Sonic 2 REV02 from the public s2disasm so that it is identical to the ROM in Sega's source release.

s2disasm's own gameRevision = 2 setting has the right code changes but the wrong build settings. This applies the
differences to a private copy, taking the one leftover fragment Sega's ROM needs from your copy of that ROM."""
import hashlib, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from paths import *
W, FINAL = WORK+'/s2rev02', b''.join(open(f'{SONIC2}/FINAL.BIN/S2FINAL{n}.BIN', 'rb').read() for n in (0, 1))
JUNK = slice(0x42d34, 0x42d50)          # leftover bytes that no source file produces
if os.path.exists(W): shutil.rmtree(W)  # a generated copy
shutil.copytree(S2DISASM, W, ignore=shutil.ignore_patterns('.git'))


def edit(name, *changes):
    p = f'{W}/{name}'; s = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
    for what, pattern, new, count in changes:
        s, n = re.subn(pattern, lambda m: new, s, flags=re.M | re.S)
        if n != count: sys.exit(f'{name}: {what}: expected {count} place(s), found {n}. This was written for the s2disasm commit in the README.')
    open(p, 'w', encoding='utf-8', newline='').write(s.replace('\n', nl))


s = open(W+'/s2.asm', encoding='utf-8').read()
a = s.index('ArtTile_ArtUnc_HPZPulseOrb_3+$7,0,0,2,0)'); blocks = s[a:].count('    if gameRevision<2\n	dc.w make_block_tile')+s[a:].count('    if gameRevision<2\n	; In REV02, for some reason these blank tiles')
edit('s2.asm',
     ('revision', r'^gameRevision = 1$', 'gameRevision = 2', 1),
     ('keep the linker jumps', r'^removeJmpTos = [^\n]*$', 'removeJmpTos = 0', 1),
     ('no addq/subq shortening', r'^addsubOptimize = [^\n]*$', 'addsubOptimize = 0', 1),
     ('pc-relative lea', r'^relativeLea = [^\n]*$', 'relativeLea = 1', 1),
     ('one missing jump', r'^\tjmpTos0 JmpTo_KillCharacter$', '\tjmpTos JmpTo_KillCharacter', 1),
     ('animated blocks keep their REV01 palette lines (1)', r'^    if gameRevision<2(?=\n\t; In REV02, for some reason these blank tiles)', '    if 1', 1),
     ('animated blocks keep their REV01 palette lines (2)', r'^    if gameRevision<2(?=\n\tdc\.w make_block_tile\()', '    if 1', blocks-1),
     ('leftover bytes', r'(?<=\n    elseif gameRevision=2\n)\t; half of the EHZ boss PLR list\n.*?(?=    endif\n; In an accurate ROM, this junk data ends at \$42D50)',
      '\tdc.b '+','.join(f'${b:02X}' for b in FINAL[JUNK])+'\n', 1))
edit('s2.macrosetup.asm', ('no automatic even', r'(?<=^rev02even macro\n)\tif gameRevision=2$', '\tif 0', 1))
r = subprocess.run(['lua', 'build.lua'], cwd=W, capture_output=True, text=True); print((r.stdout+r.stderr)[-600:])
if not os.path.exists(W+'/s2built.bin'): sys.exit('build failed')
b = open(W+'/s2built.bin', 'rb').read(); os.makedirs(OUT+'/rev02', exist_ok=True); open(OUT+'/rev02/Sonic2-REV02.bin', 'wb').write(b)
print('built    ', hashlib.sha1(b).hexdigest(), len(b), 'bytes'); print("Sega's   ", hashlib.sha1(FINAL).hexdigest(), len(FINAL), 'bytes')
d = sum(x != y for x, y in zip(b, FINAL))+abs(len(b)-len(FINAL)); print('identical' if not d else f'{d:,} bytes differ'); sys.exit(bool(d))
