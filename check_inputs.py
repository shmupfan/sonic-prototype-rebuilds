#!/usr/bin/env python3
"""Checks that your files are in the right place and are the versions these scripts were written for."""
import hashlib, os, shutil, subprocess, sys
from paths import IN, S1DISASM, S2DISASM
FILES = [
    ('toyshow', 'release/SONIC1/TOOL/MAPEDIT/BLOCK.S28', '8ef0004fb5f2d198fc3f6ab3bcf09051ebf52f69'),
    ('toyshow', 'release/SONIC1/JPN/ACT.ASM', 'fda92af36fd553d1e484d728df208d3d84fb764b'),
    ('toyshow', 'release/SONIC1/JPN/ENEMY.ASM', '48ea537e6d2f24c6e4afcd3522a835b43dba81be'),
    ('rev02', 'release/SONIC2/FINAL.BIN/S2FINAL0.BIN', '90ce875e05296a66f70e81c09bef775b4fa7ea81'),
    ('rev02', 'release/SONIC2/FINAL.BIN/S2FINAL1.BIN', '82e36a78c25f2ff4daf5bfa3ca7903ef1d101cdf'),
    ('toyshow', 'pictures/GHZ1_Jul90.png', '6217f2162f7175958d0e3e1ab5076e65bbe979d4'),
    ('toyshow', 'pictures/Sonic1_MD_TTS.gif', 'a83f57179a1348b93a97737d8e2e689dbbae35db'),
    ('photomode', 'pictures/marble_magazine_scan.jpg', '2ef669ebb899b306924c3159fd1f4199e3999230'),
]
COMMITS = [('toyshow and photomode', S1DISASM, 'b98f6637dd691cabcd18de1126a7b13425f32219'),
           ('rev02', S2DISASM, '30aaa810b32a15f2d1d586096e3ba92cd384df62')]
bad = 0
for use, f, want in FILES:
    p = os.path.join(IN, f); got = hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else None
    print(f"{'ok' if got == want else 'MISSING' if got is None else 'DIFFERENT':10} {use:10} {f}"); bad += got != want
for use, d, want in COMMITS:
    r = subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True) if os.path.isdir(d) else None
    got = r.stdout.strip() if r else None
    print(f"{'ok' if got == want else 'MISSING' if got is None else 'OTHER':10} {use}: {os.path.basename(d)} at commit {want[:12]}"); bad += got != want
if not shutil.which('lua'): print('MISSING    lua (both disassemblies build with it)'); bad += 1
sys.exit(bool(bad))
