import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
# Assembles the ten Toy Show screens as 16x16 grids of Sega block numbers (Sonic 1 chunk words: bit 11 = mirrored).
import json,sys,collections
import numpy as np
from PIL import Image
from toyshow_data import *
S=WORK; T=OUT+'/toyshow'; os.makedirs(T,exist_ok=True)
fg={int(k):v for k,v in json.load(open(S+'/fg_matches.json')).items()}
low=lambda L:min(b&0x7ff for b in L)|(min(L,key=lambda b:b&0x7ff)&0x800)
screens={i:[[low(c) for c in r] for r in d] for i,d in fg.items()}
mount=json.load(open(S+'/mount.json')); z=np.load(S+'/water.npz'); img,t=z['img'],z['t']; wj=json.load(open(S+'/water.json'))
code=lambda c:c[0]|c[1]<<3|c[2]<<6
W=lambda b:np.array([[code(RGB9[v]) if v is not None else 0 for v in r] for r in BLOCKS[b]])
def miss(row,c,b):
    r=row-9; k=t[r*16:r*16+16,c*16:c*16+16]>0; return int(((W(b)!=img[r*16:r*16+16,c*16:c*16+16])&k).sum()),int(k.sum())
bg=[[0]*64 for _ in range(16)]; status=[['blank']*64 for _ in range(16)]
for r in range(9):
    for c in range(64):
        v=mount[str(r)][c]; bg[r][c]=0 if v is None else v; status[r][c]='read' if v is not None else 'guess'
for r in (9,10):
    for c in range(64):
        d,ties,n=wj[str(r)][c]; bg[r][c]=ties[0]; status[r][c]='read' if d==0 and n>=160 else 'guess'
for r in (9,10):
    for c in range(52,64): bg[r][c]=112; status[r][c]='guess'     # hidden behind the hill in every frame
    for c in range(49,52): status[r][c]='read'                    # only the lowest pixels are under grass tips
for r in range(11,16): bg[r]=[112]*64; status[r]=['guess']*64      # below the grass line, never clearly seen
for k,i in enumerate((0x10,0x11,0x12,0x13)): screens[i]=[row[k*16:k*16+16] for row in bg]
screens[0x3f]=[[0]*16 for _ in range(16)]                          # filler, no picture of it exists
def draw(grid,sky=True):
    h,w=len(grid),len(grid[0]); a=np.zeros((h*16,w*16),np.uint16); m=np.zeros((h*16,w*16),bool)
    for r in range(h):
        for c in range(w):
            B=BLOCKS[grid[r][c]&0x7ff]
            for y in range(16):
                L=B[y][::-1] if grid[r][c]&0x800 else B[y]
                for x,v in enumerate(L):
                    a[r*16+y,c*16+x]=code(RGB9[v or 0]); m[r*16+y,c*16+x]=v is not None
    return a,m
def rgb(a): return np.stack([(a&7)*255//7,(a>>3&7)*255//7,(a>>6&7)*255//7],-1).astype(np.uint8)
order=MAP[0][:13]; FG=[sum((screens[i][r] for i in order),[]) for r in range(16)]
fa,fm=draw(FG); ba,bm=draw(bg)
Image.fromarray(rgb(fa)).save(T+'/ground-13-screens.png'); Image.fromarray(rgb(ba)).save(T+'/background-4-screens.png')
for i in screens: Image.fromarray(rgb(draw(screens[i])[0])).save(T+f'/screen_{i:02X}.png')
json.dump({f'{i:02X}':[[f'{b:04X}' for b in r] for r in d] for i,d in sorted(screens.items())},open(S+'/screens.json','w'),indent=0)
open(S+'/screens.bin','wb').write(b''.join(b.to_bytes(2,'big') for i in sorted(screens) for r in screens[i] for b in r))
json.dump({'order':order,'bg_status':status},open(S+'/status.json','w'))
# check: rebuild sampled frames from the screens and compare with the animation
Z=np.load(S+'/frames.npz'); F=Z['F']; ID=Z['ID']; pos=None; res=[]
for n in range(0,len(F),8):
    f=F[n]; best=None
    ex=int(ID[n])
    for cx in (range(max(0,ex-40),min(3328-292,ex+40)) if pos is None else range(max(0,pos-4),min(3328-291,pos+140))):
        for cy in ((0,8,16,24,32) if best is None else (best[2],)) if pos is None else (yp,yp-1,yp+1,yp-2,yp+2):
            if not 0<=cy<=32: continue
            sm=fm[cy:cy+224:4,cx:cx+292:4]; v=(fa[cy:cy+224:4,cx:cx+292:4]==f[::4,::4])[sm].mean()
            if best is None or v>best[0]: best=(v,cx,cy)
    v,pos,yp=best; mx=int(round(int(ID[n])*0.25)); wx=int(ID[n])//2
    out=np.empty((224,292),np.uint16)
    out[:144]=ba[:144][:,(mx+np.arange(292))%1024]; out[144:]=ba[144:224][:,(wx+np.arange(292))%1024]
    q=fm[yp:yp+224,pos:pos+292]; out=np.where(q,fa[yp:yp+224,pos:pos+292],out); res.append((int(ID[n]),pos,yp,float((out==f).mean())))
    if n in (0,160,256,400): Image.fromarray(np.concatenate([rgb(f),np.full((224,6,3),255,np.uint8),rgb(out)],1)).save(T+f'/check_{int(ID[n])}.png')
a=np.array([r[3] for r in res]); print('frames compared',len(res),'pixels equal: mean %.3f min %.3f max %.3f'%(a.mean(),a.min(),a.max())); print(res[:3],res[20:23],res[-2:])
c=collections.Counter(x for r in status for x in r); print('background cells',c); print('ground cells',len(FG)*len(FG[0]))
