#!/usr/bin/env python3
"""Checks that your files are in the right place and are the versions these scripts were written for."""
import hashlib, os, shutil, subprocess, sys
from paths import IN, S1DISASM, S2DISASM
FILES = [
    ('toyshow', 'release/SONIC1/TOOL/MAPEDIT/BLOCK.S28', '8ef0004fb5f2d198fc3f6ab3bcf09051ebf52f69'),
    ('toyshow', 'release/SONIC1/JPN/ACT.ASM', 'fda92af36fd553d1e484d728df208d3d84fb764b'),
    ('toyshow', 'release/SONIC1/JPN/ENEMY.ASM', '48ea537e6d2f24c6e4afcd3522a835b43dba81be'),
    ('contest', 'release/SONIC1/USA/OBJ/AC.S28', 'ce9ce1a119726adbfa70e88e2a0a5cb198a7ec37'),
    ('contest', 'release/SONIC1/USA/AC.S28', '85138e3e73d3c3759cffd85ed300fb84da19cf9c'),
    ('contest', 'release/SONIC1/USA/TBL.S28', '8d1dc5ed85da9409a470c94e86f22213f91b4ce7'),
    ('contest', 'release/SONIC1/USA/ACTTBL.S28', '0ae22227a2151b260b600c6afc2324f01e6950e3'),
    ('contest', 'release/SONIC1/USA/DATA/DATA.S28', 'fa805edfea6fc091736881480749d6fe1fd0a5d9'),
    ('contest', 'release/SONIC1/USA/SOUND/HEGBNK.S28', '16be6a0b8fad1a40c593d3f7be0661757eb3fcc4'),
    ('contest', 'release/SONIC1/USA/AL.BAT', 'f79b1ea38a5f276405b1b60e926cd18097d8011a'),
    ('contest', 'release/SONIC3in1/3IN1_SON/SONIC/ZONE.ASM', '3dc04bd54fd930d08ec3892a7a4e6ead54a2633b'),
    ('contest', 'release/SONIC3in1/3IN1_SON/SONIC/BOSS6.ASM', '6edd3e65f4448024d97a98f7b7969a9a4be027cb'),
    ('contest', 'release/SONIC3in1/3IN1_SON/SONIC/DATA/ZONE4MAP.ASM', 'c707cf3bcd4b6117ce58555919563fa4578d1f80'),
    ('contest', 'release/SONIC3in1/MC68K/X68K.EXE', '25e5522a03f3c0bb00b628b3cad5ee2e901f5b80'),
    ('contest', 'release/SONIC3in1/MC68K/L68K.EXE', '943f2a81b6407002be2e175915af379c84d36cfc'),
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
if not (os.environ.get('DOSBOX') or shutil.which('dosbox-x')): print('note       dosbox-x not found: only contest/2_rebuild.py needs it')
sys.exit(bool(bad))
