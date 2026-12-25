import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from paths import *
# scan -> 320x224, one sample per original pixel, following the scanlines
import numpy as np
from PIL import Image
a=np.asarray(Image.open(PICTURES+'/marble_magazine_scan.jpg').convert('RGB')).astype(float); L=a.sum(2); Hh,Ww=L.shape
def blur(z,sy,sx):
    for ax,s in ((0,sy),(1,sx)):
        r=int(3*s); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); z=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),ax,z)
    return z
hp=np.clip(L-(np.roll(L,1,0)+np.roll(L,-1,0)+np.roll(L,2,0)+np.roll(L,-2,0)+L)/5,-60,60); hp[:14]=0; hp[512:]=0; hp[:,:12]=0; hp[:,688:]=0
s0=2.354; Y=np.arange(Hh)[:,None]; z=blur(hp*np.exp(-2j*np.pi*Y/s0),14,45); ph=np.unwrap(np.unwrap(np.angle(z),axis=0),axis=1)
row=Y/s0-ph/(2*np.pi)*-1                                   # scanline number, up to a constant
r0=row[260]; 
print('rows across the height at x=100,350,600:',[round(float(row[508,x]-row[16,x]),2) for x in (100,350,600)],'tilt at mid height',round(float(row[260,650]-row[260,50]),2),'strength ratio',round(float(np.abs(z[60:480,60:640]).min()/np.abs(z).max()),2))
# constant: which scanline is a tile edge? score |difference between neighbouring rows| for each of 8 phases
def at(img,y,x):
    y=np.clip(y,0,Hh-1.01);x=np.clip(x,0,Ww-1.01);y0=y.astype(int);x0=x.astype(int);fy=(y-y0)[...,None];fx=(x-x0)[...,None]
    return img[y0,x0]*(1-fy)*(1-fx)+img[y0,x0+1]*(1-fy)*fx+img[y0+1,x0]*fy*(1-fx)+img[y0+1,x0+1]*fy*fx
lo=int(np.ceil(row[12].max())); hi=int(row[514].min()); N=np.arange(lo,hi+1)
ycol=np.array([np.interp(N,row[8:520,x],np.arange(8,520)) for x in range(Ww)]).T            # photo y of each scanline at each column
strip=np.array([[a[int(round(ycol[i,x])),x] for x in range(Ww)] for i in range(len(N))])      # rows x photo columns
d=np.minimum(np.abs(np.diff(strip,axis=0)).sum(2),120)[:,14:686].mean(1); sc=[d[(np.arange(len(d))-p)%8==0].mean() for p in range(8)]; p=int(np.argmax(sc)); print('scanlines',len(N),'tile-edge score by phase',[round(v,1) for v in sc])
# columns: scale, offset, lean, slight curve
g=np.minimum(np.abs(np.diff(strip,axis=1)).sum(2),200); g=g-np.apply_along_axis(lambda v:np.convolve(v,np.ones(17)/17,'same'),1,g); ry=np.arange(len(N))-len(N)/2
best=(-9,)
for lean in np.arange(-.03,.0101,.005):
    c=np.array([np.interp(np.arange(707)+lean*r,np.arange(707),v) for r,v in zip(ry[::2],g[::2])]).mean(0)
    for s in np.arange(2.145,2.1751,.0025):                    # brick joints put the first edge near 15 and the scale near 2.16
        for o in np.arange(12,19,.25):
            for q in (-9e-5,-6e-5,-3e-5,0,3e-5,6e-5,9e-5):
                k=np.arange(39)*8.; e=o+s*k+q*(k-156)**2; e=e[e<686]; v=np.interp(e,np.arange(707)+.5,c).mean()
                if v>best[0]: best=(v,s,o,lean,q)
print('columns (score, scale, first tile edge, lean, curve)',[round(float(v),5) for v in best])
v,s,o,lean,q=best
first=8                                                      # the first whole tile edge in the picture is game x 8 (4 or 5 px are cropped off the left)
out=np.zeros((224,320,3)); seen=np.zeros((224,320),bool)
ytop=8-((p+1)%8)                                              # game y of the first sampled scanline, if under 8 lines are cropped off the top
for i in range(len(N)):
    y=ytop+i
    if not 0<=y<224: continue
    k=np.arange(320)-first; xs=lambda f:o+s*(k+f)+q*(k+f-156)**2+lean*ry[i]
    acc=0
    for f in (.3,.5,.7):
        X=xs(f)+.5; yy=np.array([np.interp(c,np.arange(Ww),ycol[i]) for c in X]); acc=acc+at(a,yy,X)
    out[y]=acc/3; seen[y]=(xs(.5)>9)&(xs(.5)<689)
print('game rows covered',ytop,ytop+len(N)-1,'columns',int(np.where(seen[100])[0].min()),int(np.where(seen[100])[0].max()))
np.savez(WORK+'/sampled.npz',out=out,seen=seen)
