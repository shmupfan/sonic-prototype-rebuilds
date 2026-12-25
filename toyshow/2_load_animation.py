import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
import sys,time
import numpy as np
from PIL import Image
from toyshow_data import *
t=time.time(); g=Image.open(PICTURES+'/Sonic1_MD_TTS.gif'); F=[];ID=[]
for f in range(0,g.n_frames,6):
    g.seek(f); a=np.asarray(g.convert('RGB')).astype(int); q=np.minimum(7,np.rint(a/255*7)).astype(np.uint16)
    F.append(q[...,0]|q[...,1]<<3|q[...,2]<<6); ID.append(f)
F=np.array(F,dtype=np.uint16); np.savez_compressed(WORK+'/frames.npz',F=F,ID=np.array(ID)); print(F.shape,round(time.time()-t,1),'s')
code=lambda c:c[0]|c[1]<<3|c[2]<<6
B={}
for b in list(range(102,146)):
    m=np.array([[code(RGB9[0] if v is None else RGB9[v]) for v in r] for r in BLOCKS[b]],dtype=np.uint16)
    if len(np.unique(m))>1: B[b]=m
print('candidate blocks',len(B))
import collections
for k in (0,40,83,166,250,333,433):
    fr=F[k]; c=collections.Counter()
    for b,m in B.items():
        for fl in (0,1):
            mm=m[:,::-1] if fl else m
            W=np.lib.stride_tricks.sliding_window_view(fr,(16,16)); hit=np.argwhere((W==mm).all((2,3)))
            for y,x in hit: c[(int(y%16),int(x%16))]+=1
    print('frame',ID[k],c.most_common(4))
