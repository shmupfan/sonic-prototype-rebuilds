import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
import sys,json,collections
import numpy as np
from toyshow_data import *
Z=np.load(WORK+'/frames.npz'); F=Z['F']
code=lambda c:c[0]|c[1]<<3|c[2]<<6
# decode at 8x8 level from the picture: per layer pixel vote, only pixels whose colour belongs to that layer
dark=code(RGB9[16+0]) if 0 else None
T=np.array([[code(RGB9[0] if v is None else RGB9[v]) for v in range(1)]])
cols112=int(np.unique(np.array([[code(RGB9[BLOCKS[112][y][x]]) for x in range(16)] for y in range(16)]))[0])
city=set(int(code(RGB9[v])) for b in range(113,125) for r in BLOCKS[b] for v in r if v is not None)
print('dark colour',oct(cols112),'city colours',[oct(c) for c in city])
for off in (-2,-1,0,1,2):
    V=[[collections.Counter() for _ in range(1024)] for _ in range(48)]
    bad=0;tot=0
    A=np.zeros((48,1024,512),dtype=np.uint16)
    for n in range(len(F)):
        s=n*3+off; sub=F[n,144:192]; xs=(s+np.arange(292))%1024
        m=np.isin(sub,list(city)); yy,xx=np.nonzero(m); np.add.at(A,(yy,xs[xx],sub[yy,xx]),1)
    t=A.sum(2); mx=A.max(2); print('offset',off,'pixels seen',(t>0).sum(1)[[0,8,16,20,24,28,31,36]],'agree %.4f'%(mx.sum()/t.sum()))
    if off==0 or 'best' not in globals() or mx.sum()/t.sum()>best[0]: best=(mx.sum()/t.sum(),off,A.argmax(2),t,mx)
ag,off,img,t,mx=best; print('chosen',off,ag)
W={b:np.array([[code(RGB9[v]) if v is not None else 0 for v in r] for r in BLOCKS[b]]) for b in range(112,125)}
res={}
for row in (0,1,2):
    L=[]
    for c in range(64):
        a=img[row*16:row*16+16,c*16:c*16+16]; k=t[row*16:row*16+16,c*16:c*16+16]>0
        sc=sorted(((int(((W[b]!=a)&k).sum()),b) for b in W)); ties=[b for d,b in sc if d==sc[0][0]]
        L.append((sc[0][0],ties,int(k.sum())))
    res[row+9]=L
    print('row',row+9,' '.join(('%s%s'%('/'.join(map(str,b)) if len(b)<4 else '?', '' if d==0 else '(%d)'%d))+('' if n==256 else ':%d'%n) for d,b,n in L))
np.savez(WORK+'/water.npz',img=img,t=t); json.dump({str(k):v for k,v in res.items()},open(WORK+'/water.json','w'))
