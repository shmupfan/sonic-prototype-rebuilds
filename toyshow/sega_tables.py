"""Reads Sega's sprite layouts and animation tables from your copy of the source. None of them are stored in this repository."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from paths import SONIC1
_read = lambda f: open(os.path.join(SONIC1, 'JPN', f), 'rb').read().decode('latin1').replace('\r', '').split('\n')
ACT, ENEMY = _read('ACT.ASM'), _read('ENEMY.ASM')


def number(t):
    return sum(int(v[1:], 16) if v[0] == '$' else int(v) for v in re.sub(r'\s', '', t).split('+')) & 0xff


def layout(lines, label):
    """[(y, size, attributes, tile, x), ...] of the sprite layout with this label"""
    i = next(n for n, l in enumerate(lines) if re.match(re.escape(label)+r'\s+equ\s+\$', l))+1; v = []
    while not v or len(v) < 1+5*v[0]:
        m = re.match(r'\s+dc\.b\s+([^*;]+)', lines[i]); i += 1
        if m: v += [number(t) for t in m[1].split(',')]
    return [tuple(v[1+5*k:6+5*k]) for k in range(v[0])]


def animation(lines, label):
    """[frame time, frame, frame, ..., -1]"""
    i = next(n for n, l in enumerate(lines) if l.startswith(label+':'))
    return [int(t) for l in lines[i+1:i+3] for t in re.match(r'\s+dc\.b\s+([\d,-]+)', l)[1].split(',')]


SCENERY = {n: layout(ACT, s) for n, s in dict(cloud='kumosp', bush='treesp', post1='boo1', post2='boo2', post2b='boo22', post4='boo4',
                                              palm='yashi', trunk='yashi2', rock='iwa').items()}
LETTERING = [layout(ACT, 'td1991sp'), layout(ACT, 'td1991sp2')]
ENEMY_FRAMES = [layout(ENEMY, f'ewalk0{k}') for k in range(5)]
ENEMY_ANIMATION = [animation(ENEMY, f'emychg0{k}') for k in range(3)]
