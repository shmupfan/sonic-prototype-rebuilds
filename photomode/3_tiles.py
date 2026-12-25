import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from paths import *
# 320x224 picture without Sonic -> Mega Drive tiles, map and palettes
import numpy as np
from PIL import Image
im=np.load(WORK+'/clean.npy'); src=im.copy(); sky=np.median(im[55:63,60:100].reshape(-1,3),0)
# platforms: the lit one and the turned one each appear twice; use the clean copies
def best(ty,tx,h,w,ys,xs,mask):
    t=src[ty:ty+h,tx:tx+w]; return min((np.abs(src[y:y+h,x:x+w]-t)[mask(y,x)].mean(),y,x) for y in ys for x in xs)
P1=(9,8,17,37); b=best(*P1,range(36,43),range(98,108),lambda y,x:np.add.outer(np.arange(17),0*np.arange(37))+0>=11); print('lit platform copy goes to (y,x)',b[1:],'difference %.1f'%b[0])
im[6:58,100:158]=sky; y,x=b[1:]; im[y:y+17,x:x+37]=src[9:26,8:45]
P2=(23,46,17,38); c=min((np.abs(src[6:14,x:x+38]-src[23+d:23+d+8,46:84]).mean(),d,x) for d in range(2,10) for x in range(140,152)); print('turned platform copy: hidden rows',c[1],'x',c[2],'difference %.1f'%c[0])
top=src[23:40,46:84]; yy=6-c[1]; im[0:14,140:186]=sky
for i in range(17):
    if 0<=yy+i<14: im[yy+i,c[2]:c[2]+38]=top[i]
im[0:6,:140]=sky; im[0:6,186:]=sky
for r in range(6): 
    n=6-r; s=src[r+6,:]; sh=int(round(2.2*6)); row=np.roll(s,sh,0); im[r,250:]=row[250:]             # roof line carried on at its own slope
# calibration: print black and white points, then 8 levels a channel
B=np.array([46,46,14.]);W=np.array([237,234,240.]); v=np.clip((im-B)/(W-B),0,1)
# take scan grain out of flat areas only
P=np.pad(v,((1,1),(1,1),(0,0)),mode='edge'); N=np.stack([P[1+dy:225+dy,1+dx:321+dx] for dy in (-1,0,1) for dx in (-1,0,1)]); sd=N.std(0).max(-1); med=np.median(N,0); v=np.where((sd<.055)[...,None],med,v)
# sky and far mountains are flat colours in the original: fill each from seeds, following only gentle changes, so uneven print does not show
def flood(seeds,lo,step):
    m=np.zeros((224,320),bool); st=[]
    for y,x in seeds: m[y,x]=1; st.append((y,x))
    while st:
        y,x=st.pop()
        for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
            Y,X=y+dy,x+dx
            if 0<=Y<224 and 0<=X<320 and not m[Y,X] and np.abs(flat[Y,X]-flat[y,x]).max()<step and lo(flat[Y,X]): m[Y,X]=1; st.append((Y,X))
    return m
flat=np.median(np.stack([np.roll(v,(dy,dx),(0,1)) for dy in (-1,0,1) for dx in (-1,0,1)]),0); skyv=np.median(v[55:63,60:100].reshape(-1,3),0); mtv=np.median(v[74:84,52:75].reshape(-1,3),0); print('sky',skyv.round(2),'mountain',mtv.round(2))
near=lambda c:(lambda p:p[2]-p[0]>.18 and p[2]-p[1]>.10 and p[2]<.62 and p[1]<.30)
M1=flood([(20,90),(60,80),(30,200),(50,180),(8,60),(60,190)],near(skyv),.06)
dS=((flat-skyv)**2).sum(-1); dM=((flat-mtv)**2).sum(-1)
M2=flood([(78,60),(80,135),(80,175),(80,225)],lambda p:p.max()<.5 and p[2]-p[0]>.03 and ((p-mtv)**2).sum()<((p-skyv)**2).sum()*1.0 and p[1]<.27 and p[2]>.2,.05)&(np.arange(224)[:,None]<112)
M1&=~M2; v[M1]=skyv; v[M2]=mtv; print('flat sky pixels',int(M1.sum()),'mountain',int(M2.sum()))
os.makedirs(OUT+'/photomode',exist_ok=True)
S=lambda c:np.round(np.clip(c,0,1)*7)/7
T=v.reshape(28,8,40,8,3).transpose(0,2,1,3,4).reshape(1120,64,3); wt=np.array([.9,1.1,.8]); skyc=S(np.median(v[55:63,60:100].reshape(-1,3),0)); print('sky colour',(skyc*7).astype(int)*2)
rng=np.random.default_rng(1)
yel=lambda X:(X[...,0]>.8)&(X[...,1]>.72)&(X[...,2]<.62)                     # small bright areas (platforms) would lose out by pixel count, so they weigh more
def kmeans(X,k,it=12,init=None):
    C=init if init is not None else X[rng.choice(len(X),k,replace=False)]
    for _ in range(it):
        d=((X[:,None]-C[None])**2*wt).sum(-1); a=d.argmin(1); C=np.array([X[a==j].mean(0) if (a==j).any() else X[d.min(1).argmax()] for j in range(k)])
    return C
def err(T,p): 
    q=np.vstack([p,skyc]); d=((T[:,:,None]-q[None,None])**2*wt).sum(-1); return (d.min(-1)*(1+7*yel(T))).sum(-1),d.argmin(-1)
bestE=None
for trial in range(8):
    mean=T.mean(1); lab=((mean[:,None]-kmeans(mean,3)[None])**2).sum(-1).argmin(1)
    for it in range(9):
        pal=[]
        for l in range(3):
            X=T[lab==l].reshape(-1,3); X=X[((X-skyc)**2).sum(1)>.004]; X=np.vstack([X]+[X[yel(X)]]*7); X=X[rng.choice(len(X),min(len(X),5000),replace=False)] if len(X)>20 else v.reshape(-1,3)[rng.choice(71680,500)]
            C=S(kmeans(X,15)); C=np.unique(C,axis=0); C=C[~(C==skyc).all(1)]          # sky is the shared see-through colour
            while len(C)<15:                                        # colours that snapped together: spend the spare entries on the worst-served pixels
                d=((X[:,None]-C[None])**2*wt).sum(-1).min(1); w=S(X[np.argsort(-d)[:400]]); u,n=np.unique(w,axis=0,return_counts=True); new=[c for c in u[np.argsort(-n)] if not (C==c).all(1).any() and not (c==skyc).all()]
                if not new: break
                C=np.vstack([C,new[0]])
            pal.append(C)
        E=np.stack([err(T,p)[0] for p in pal],1); lab=E.argmin(1)
    e=E.min(1).sum()
    if bestE is None or e<bestE[0]: bestE=(e,pal,lab)
    print('trial',trial,'error %.0f'%e)
e,pal,lab=bestE; idx=np.zeros((1120,8,8),np.uint8); out=np.zeros((1120,64,3))
for l in range(3):
    m=lab==l; k=err(T[m],pal[l])[1]; q=np.vstack([pal[l],skyc]); out[m]=q[k]; n=len(pal[l]); idx[m]=np.where(k==n,0,k+1).reshape(-1,8,8)
u,first,inv=np.unique(idx.reshape(1120,-1),axis=0,return_index=True,return_inverse=True); u=np.vstack([np.zeros((1,64),u.dtype),u]); inv=inv.reshape(-1)+1       # tile 0 stays blank: the empty background plane shows it
print('tiles',len(u),'by palette',np.bincount(lab))
np.savez(WORK+'/scene.npz',tiles=u.reshape(-1,8,8),map=inv.reshape(28,40),pal=lab.reshape(28,40),colors=np.array([np.vstack([skyc,p,np.zeros((15-len(p),3))]) for p in pal]))
o=(out.reshape(28,40,8,8,3).transpose(0,2,1,3,4).reshape(224,320,3)*255).astype(np.uint8); Image.fromarray(o).save(OUT+'/photomode/marble_backdrop.png')
