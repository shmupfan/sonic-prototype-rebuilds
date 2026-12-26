#!/usr/bin/env python3
"""Builds the contest version from Sega's source with Sega's DOS tools, then compares it with Sega's own compiled copy.

Three source files in SONIC1/USA are partly overwritten by other files. Clean copies are in the Compilation's folder.
Nothing in inputs/ is changed: the work is done on copies. Needs dosbox-x (set DOSBOX to use another path)."""
import filecmp, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import SONIC1, SONIC3IN1, WORK, OUT
from s28 import join, report, CONTEST
USA, CLEAN = os.path.join(SONIC1, 'USA'), os.path.join(SONIC3IN1, '3IN1_SON', 'SONIC')
DAMAGED = (('ZONE.ASM',), ('BOSS6.ASM',), ('DATA', 'ZONE4MAP.ASM'))
DOSBOX = os.environ.get('DOSBOX') or shutil.which('dosbox-x') or sys.exit('dosbox-x is needed for this step')
work = os.path.join(WORK, 'contest'); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
tools = os.path.join(work, 'TOOLS'); shutil.copytree(os.path.join(SONIC3IN1, 'MC68K'), tools)
os.remove(os.path.join(tools, 'L68.BAT')); shutil.copy(os.path.join(tools, 'L68K.EXE'), os.path.join(tools, 'L68.EXE'))

# the game files, in the order of Sega's own build script
script = open(os.path.join(USA, 'AL.BAT'), 'rb').read().replace(b'\r', b'').split(b'\n')
start = script.index(b':allasm')
game = [l.decode('ascii') for l in script[start:script.index(b'goto data', start)] if l.startswith(b'x68k')]
LOG = ' >> c:\\z.log'
JOBS = {'CODE': game + ['x68k -q data\\data h:data', 'l68 -q al'],
        'DATA': ['cd data'] + [f'x68k -q data{n} obj\\data{n}' for n in range(7)] + ['l68 data'],
        'TABLES': ['x68k -q tbl', 'l68 -c tbl -s', 'x68k -q acttbl', 'l68 -c acttbl -s']}
running = []
for job, lines in JOBS.items():
    d = os.path.join(work, job); shutil.copytree(USA, d); os.makedirs(os.path.join(d, 'DATA', 'OBJ'), exist_ok=True)
    for f in DAMAGED: shutil.copy(os.path.join(CLEAN, *f), os.path.join(d, *f))
    for root, _, files in os.walk(d):            # remove everything Sega compiled, so nothing old can be picked up
        for f in files:
            if f.upper().endswith(('.OBJ', '.S28', '.EVT')): os.remove(os.path.join(root, f))
    with open(os.path.join(d, 'ZB.BAT'), 'wb') as f:
        f.write('\r\n'.join(['@echo off'] + [l if l.startswith('cd ') else l + LOG for l in lines] + ['echo done > c:\\z.ok', '']).encode('ascii'))
    cmd = [DOSBOX, '-silent', '-exit', '-fastlaunch', '-set', 'cpu cycles=max', '-set', 'sdl output=surface']
    for c in (f'mount c "{d}"', f'mount h "{os.path.join(d, "OBJ")}"', f'mount v "{tools}"', 'SET PATH=%PATH%;V:\\', 'c:', 'zb.bat', 'exit'): cmd += ['-c', c]
    env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    running.append((job, d, subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, stdout=open(os.path.join(work, job + '.log'), 'wb'), stderr=subprocess.STDOUT)))
print(f'building {len(game)} game files, the data and the tables', flush=True)
for job, d, p in running:
    try: p.wait(timeout=300)
    except subprocess.TimeoutExpired: p.kill(); sys.exit(f'{job} took too long, see {work}')
    if not os.path.exists(os.path.join(d, 'Z.OK')): sys.exit(f'{job} did not finish, see {work}')

made = {'code': (('CODE', 'OBJ', 'AC.S28'), ('OBJ', 'AC.S28')), 'data': (('DATA', 'DATA', 'DATA.S28'), ('DATA', 'DATA.S28')),
        'object tables': (('TABLES', 'TBL.S28'), ('TBL.S28',)), 'level tables': (('TABLES', 'ACTTBL.S28'), ('ACTTBL.S28',))}
ok = True; parts = []
for name, (mine, segas) in made.items():
    mine, segas = os.path.join(work, *mine), os.path.join(USA, *segas); parts.append(mine)
    same = os.path.exists(mine) and filecmp.cmp(mine, segas, shallow=False); ok &= same
    print(f"{'ok' if same else 'DIFFERENT':10} {name} against Sega's compiled file")
if not ok: sys.exit(f'see {work}')
rom = join(parts + [os.path.join(USA, 'SOUND', 'HEGBNK.S28')])     # the sound bank is used as supplied
ok = report('Sonic1-contest-from-source.bin', rom, CONTEST)
out = os.path.join(OUT, 'contest'); os.makedirs(out, exist_ok=True); open(os.path.join(out, 'Sonic1-contest-from-source.bin'), 'wb').write(rom)
sys.exit(not ok)
