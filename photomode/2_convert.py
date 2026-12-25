import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from paths import *
import numpy as np
from PIL import Image
Z=np.load(WORK+'/sampled.npz'); im=Z['out'].copy(); seen=Z['seen']
ys=np.where(seen.any(1))[0]; xs=np.where(seen[ys[5]:ys[-5]].all(0))[0]; y0,y1,x0,x1=ys[0],ys[-1]-2,xs[0],xs[-1]-2      # last rows and columns catch the picture's frame
print('real picture: rows',y0,y1,'columns',x0,x1)
im=np.pad(im[y0:y1+1,x0:x1+1],((y0,223-y1),(x0,319-x1),(0,0)),mode='reflect')     # few pixels cropped by the magazine: mirrored
# joints check: strongest vertical edges in the brick area against multiples of 8
g=np.abs(np.diff(im.sum(2),axis=1))[96:200]; g=np.minimum(g,200).mean(0); print('column edge score by x mod 8',[round(float(g[(np.arange(319)+1)%8==k].mean()),1) for k in range(8)])
g=np.minimum(np.abs(np.diff(im.sum(2),axis=0)),200)[:,:].mean(1); print('row edge score by y mod 8',[round(float(g[(np.arange(223)+1)%8==k].mean()),1) for k in range(8)])
np.save(WORK+'/clean.npy',im); Image.fromarray(im.astype(np.uint8)).save(WORK+'/clean.png')
for n,(y,x,h,w) in dict(sky=(30,60,6,30),mountain=(75,55,6,20),glow=(143,10,2,20),yellow=(14,22,4,14),dark=(28,60,5,16),lava=(200,20,10,30)).items(): print(n,im[y:y+h,x:x+w].reshape(-1,3).mean(0).round(),im[y:y+h,x:x+w].reshape(-1,3).std(0).round())
print('dark/light percentiles',np.percentile(im.reshape(-1,3),[1,5,50,95,99],axis=0).round().tolist())
