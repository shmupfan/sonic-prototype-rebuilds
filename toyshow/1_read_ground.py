import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
import collections,json
from PIL import Image
from toyshow_data import *
im=Image.open(PICTURES+'/GHZ1_Jul90.png').convert('RGB'); px=im.load()
q=lambda c:tuple(min(7,round(v/255*7)) for v in c)
print('image colours',collections.Counter(q(c) for n,c in [(n,c) for n,c in im.getcolors(9999)]).most_common(3), 'sky',px[5,5],q(px[5,5]),'pal0',RGB9[0],RGB9[16])
sky=q(px[5,5]); idx=collections.defaultdict(list)
for b,B in enumerate(BLOCKS):
    for f in (0,1):
        k=tuple(sky if v is None else RGB9[v] for r in B for v in (r[::-1] if f else r))
        if f==0 or k not in idx: idx[k].append(b|f*0x800)      # bit 11 = mirror, as in Sonic 1's own chunk format
print('identical',len([v for v in idx.values() if len(v)>1])) #print('blocks that look identical to another:',[v for v in idx.values() if len(v)>1][:40])
cells=[[None]*208 for _ in range(16)]; bad=[]
for r in range(16):
    for c in range(208):
        k=tuple(q(px[c*16+x,r*16+y]) for y in range(16) for x in range(16)); cells[r][c]=idx.get(k)
        if k not in idx: bad.append((c,r))
print('cells',16*208,'unmatched',len(bad),bad[:20])
scr={};clash=0
for s,i in enumerate(MAP[0][:13]):
    d=[[cells[r][s*16+x] for x in range(16)] for r in range(16)]
    if i in scr and scr[i]!=d: clash+=1; print('screen',i,'at position',s,'differs from its earlier copy')
    scr.setdefault(i,d)
print('order',MAP[0][:13],'conflicts',clash,'distinct',sorted(scr)); json.dump(scr,open(WORK+'/fg_matches.json','w'))
