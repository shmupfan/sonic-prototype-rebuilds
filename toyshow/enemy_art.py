"""Redrawn art for the lost Toy Show enemy (enemy00). Frame 0 follows the 1990 magazine picture; frames 1 to 4 are new
drawings that keep to the outlines of Sega's five surviving sprite layouts. Colours are Sonic's palette line, as in Sega's code."""
import os
import numpy as np
from paths import S1DISASM
from sega_tables import ENEMY_FRAMES as LAYOUT
s8=lambda v:v-256 if v>127 else v
def cells(fr): return [(s8(x)+8*a,s8(y)+8*b,(th<<8|tl)+a*((sz&3)+1)+b) for y,sz,th,tl,x in fr for a in range((sz>>2&3)+1) for b in range((sz&3)+1)]
X0,Y0,W,H=-24,-24,48,48
SPAN={-20:(-7,2),-19:(-9,4),-18:(-10,5),-17:(-11,5),-16:(-11,6),-15:(-12,6),-14:(-12,6),-13:(-12,7),-12:(-12,7),-11:(-12,7),-10:(-11,8),-9:(-11,8),
 -8:(-12,8),-7:(-14,8),-6:(-15,8),-5:(-15,8),-4:(-15,8),-3:(-15,7),-2:(-15,7),-1:(-14,6),0:(-13,5),1:(-11,3),2:(-8,0)}
class Pic:
    def __init__(s): s.a=np.zeros((H,W),np.uint8)
    def p(s,x,y,c):
        x=int(round(x))-X0; y=int(round(y))-Y0
        if 0<=x<W and 0<=y<H: s.a[y,x]=c
    def row(s,y,x0,x1,c):
        for x in range(x0,x1+1): s.p(x,y,c)
    def art(s,x,y,rows):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c not in ' .': s.p(x+i,y+j,int(c,16))
    def line(s,x0,y0,x1,y1,cols):
        'limb, one column per colour given'
        n=int(max(abs(x1-x0),abs(y1-y0)))
        for k in range(n+1):
            x=round(x0+(x1-x0)*k/n); y=round(y0+(y1-y0)*k/n)
            for i,c in enumerate(cols): s.p(x+i,y,c)
def body(P,dx=0,dy=0,cut=0,gape=0):
    'cut: rows taken out of the top of the head; gape: rows the jaw drops'
    sp={}
    for y,(a,b) in SPAN.items():
        if y<-20+cut: continue
        if cut and y<-20+cut+2: a+=3-(y+20-cut); b-=3-(y+20-cut)
        sp[y+(gape if y>=-7 else 0)]=(a,b)
    for g in range(gape): sp[-7+g]=(-11,8)
    ys=sorted(sp); top,bot=ys[0],ys[-1]
    for y in ys:
        a,b=sp[y]; up,dn=sp.get(y-1,(99,-99)),sp.get(y+1,(99,-99))
        for x in range(a,b+1):
            u=(x+3)/12; v=(y+8)/12; l=-.55*u-.65*v-.35*(u*u+v*v)
            c=5 if l>.62 else 4 if l>-.5 else 3
            edge=x==a or x==b or not up[0]<=x<=up[1] or not dn[0]<=x<=dn[1]
            if edge: c=(5 if l>.1 else 4) if (y<-8 and x<3) else 2 if (x>0 or y>-3) else 3
            P.p(x+dx,y+dy,c)
    # nose, brow, eye. White tall eye with the pupil towards Sonic
    P.art(-12+dx,-15+dy,['555','443','223','443','555','433'])
    P.art(-6+dx,-16+dy,['..5665','.55555','.22225','2.6622','.26662','266662','166662','166662','16662.','16662.','2662..'])
    # mouth: long underbite, teeth standing up from the lower jaw
    for x in range(-12,-6): P.p(x+dx,-9+dy,2); 
    for g in range(gape+1): P.row(-8+g+dy,-12+dx,-7+dx,1)
    j=dy+gape
    for g in range(gape): P.row(-6+g+dy,-6+dx,0+dx,1)
    P.row(-6+j,-13+dx,-1+dx,2); P.art(-14+dx,-8+j,['6.','66','67']); P.art(-9+dx,-8+j,['.6.','666','767']); P.art(0+dx,-8+j,['6.','66','67','22'])
    P.row(-4+j,-13+dx,-5+dx,5); P.row(-5+j,-14+dx,-9+dx,5)
def glove(P,x,y,flip=False,up=False):
    g=['....CCD.','...CCCCD','..CCCCCD','.CCCCCCD','CCCCCCCD','C6CCCCDD','CCCCCCDE','CCCCCDD.','.CCCDDE.','..DDE...']
    if up: g=g[::-1]
    if flip: g=[r[::-1] for r in g]
    P.art(x,y,g)
FOOT=['...554..','.555444.','55544443','65444433','54443332','.2222222']
def frame(k):
    P=Pic()
    if k==0:
        P.line(-6,1,-6,9,[2,3]); P.art(-11,9,['..333..','.33332.','4333322','3332222','.22222.'])
        P.line(-2,2,-1,9,[5,4,3]); P.art(-5,9,['...554....','.55544433.','5554444333','6544443332','5444333322','.222222222']); body(P); P.line(8,-9,9,-4,[5,3]); glove(P,3,-4)
    if k==1:                                              # weight down: body 4 lower, legs bent
        P.line(-7,5,-9,9,[2,3]); P.art(-12,9,['..333..','.33332.','4333322','3332222','.22222.'])
        P.line(-1,6,1,9,[5,4,3]); P.art(-3,9,['...554...','.5554443.','555444433','654444332','544433322','.22222222']); body(P,0,4); P.line(8,-5,9,0,[5,3]); glove(P,3,0)
    if k==2:                                              # leaning back, near foot lifted, glove swung out behind
        P.line(-4,2,-5,10,[2,3,3]); P.art(-9,9,['...444..','.444333.','54433333','44333322','43333222','.2222222'])
        P.line(2,2,4,5,[5,4,3]); P.art(2,5,FOOT); body(P,3); P.line(10,-8,13,-8,[5,3]); P.line(10,-7,13,-7,[4,2]); glove(P,12,-13)
    if k==3:                                              # jumping up: head tucked, legs trailing
        P.line(-4,0,-7,5,[2,3,3]); P.art(-12,6,['..333...','.333333.','43333322','33332222','.222222.'])
        P.line(1,-1,2,9,[5,4,3]); P.art(0,9,['.5544..','5554443','5444433','.544433','..44433','...3332','....222']); body(P,0,-3,3); P.line(8,-11,9,-4,[5,3]); glove(P,4,-4)
    if k==4:                                              # coming down: mouth open, glove up, feet out in front
        P.line(-9,2,-12,5,[2,3]); P.art(-18,4,['...333..','.333332.','43333322','33332222','.222222.'])
        P.line(-5,3,-6,6,[5,4,3]); P.art(-10,5,['...5544..','.555444443','5554444433','6544443333','5444333322','.222222222']); body(P,-4,0,0,2); P.line(4,-8,11,-11,[5,4,3]); P.line(4,-7,11,-10,[3,3,2]); glove(P,11,-19,True,True)
    m=np.zeros((H,W),bool); T=cells(LAYOUT[k])
    for x,y,_ in T: m[y-Y0:y-Y0+8,x-X0:x-X0+8]=True
    lost=int((P.a[~m]>0).sum()); P.a[~m]=0; empty=[t for x,y,t in T if not P.a[y-Y0:y-Y0+8,x-X0:x-X0+8].any()]
    return P.a,lost,empty
def tiles():
    t=np.zeros((82,8,8),np.uint8)
    for k in range(5):
        a,_,_=frame(k)
        for x,y,n in cells(LAYOUT[k]): t[n]=a[y-Y0:y-Y0+8,x-X0:x-X0+8]
    return t
def pal():
    d=open(S1DISASM+'/palette/Sonic.bin','rb').read(); return [((d[2*i+1]&14)*255//14,(d[2*i+1]>>4&14)*255//14,(d[2*i]&14)*255//14) for i in range(16)]
