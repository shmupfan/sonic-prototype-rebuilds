import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
import sys,json,collections
import numpy as np
from toyshow_data import *
Z=np.load(WORK+'/frames.npz'); F=Z['F']; ID=Z['ID']
code=lambda c:c[0]|c[1]<<3|c[2]<<6
mat=lambda b:np.array([[code(RGB9[0] if v is None else RGB9[v]) for v in r] for r in BLOCKS[b]],dtype=np.uint16)
key={mat(b).tobytes():b for b in [0]+list(range(112,143))}
uni={0,112}
def hits(n,row):
    W=np.lib.stride_tricks.sliding_window_view(F[n,row*16:row*16+16],(16,16))[0]
    return [(x,key[t]) for x in range(277) if (t:=W[x].tobytes()) in key]
def track(rows,name,cols=64,rng=range(-3,12)):
    acc={r:[collections.Counter() for _ in range(cols)] for r in rows}; pos=None; path=[]; P=cols*16
    for n in range(len(F)):
        H=[(r,x,b) for r in rows for x,b in hits(n,r)]; sig=[h for h in H if h[2] not in uni]
        if len(sig)<3: continue
        ph=collections.Counter(x%16 for _,x,_ in sig).most_common(1)[0][0]
        if pos is None: pos=(-ph)%16
        best=None
        for d in rng:
            s=pos+d
            if (s+ph)%16: continue
            v=0
            for r,x,b in sig:
                if x%16==ph:
                    a=acc[r][((s+x)//16)%cols]
                    if a: v+=1 if a.most_common(1)[0][0]==b else -1
            if best is None or (v,-abs(d-2))>best[0]: best=((v,-abs(d-2)),s)
        if best is None: continue
        pos=best[1]; path.append((int(ID[n]),pos))
        for r,x,b in H:
            if x%16==ph: acc[r][((pos+x)//16)%cols][b]+=1
    out={}
    print('##',name,'frames used',len(path),'scroll',path[0],path[len(path)//2],path[-1])
    for r in rows:
        t=[a.most_common(1)[0] if a else None for a in acc[r]]; tot=sum(sum(a.values()) for a in acc[r])
        print('row %2d seen %d/%d agree %.4f |'%(r,sum(x is not None for x in t),cols,sum(x[1] for x in t if x)/max(1,tot)),' '.join('...' if x is None else '%3d'%x[0] if x[0] else '  .' for x in t))
        out[r]=[x and x[0] for x in t]
    return out
A=track(range(0,9),'mountains'); json.dump(A,open(WORK+'/mount.json','w'))
B=track(range(8,11),'water'); json.dump(B,open(WORK+'/water.json','w'))
