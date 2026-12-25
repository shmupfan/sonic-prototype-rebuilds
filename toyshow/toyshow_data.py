# Decodes SONIC1/TOOL/MAPEDIT/BLOCK.S28 (23 Jul 1990): tiles, blocks, palettes, screen order.
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from paths import *
SRC=SONIC1+'/TOOL/MAPEDIT/BLOCK.S28'
def srec(p):
    m={}
    for l in open(p,'rb').read().replace(b'\x1a',b'').split():
        if l[:1]==b'S' and l[1:2] in b'123':
            k=int(l[1:2])+1;b=bytes.fromhex(l[2:].decode());a=int.from_bytes(b[1:1+k],'big')
            assert sum(b)&255==255
            for i,c in enumerate(b[1+k:-1]): m[a+i]=c
    return m
def nem(d):
    h=d[0]<<8|d[1]; xor=h>>15; n=h&0x7fff; p=2; T={}
    while d[p]!=0xff:
        pal=d[p]&15; p+=1
        while not d[p]&0x80:
            T[(d[p]&15,d[p+1])]=(pal,((d[p]>>4)&7)+1); p+=2
    pos=(p+1)*8
    def bits(k):
        nonlocal pos
        v=0
        for _ in range(k): v=v<<1|(d[pos>>3]>>(7-(pos&7))&1); pos+=1
        return v
    out=[]
    while len(out)<n*64:
        c=L=0
        while True:
            c=c<<1|bits(1); L+=1
            if (L,c) in T: hit=T[(L,c)];break
            if L==6 and c==0x3f: r=bits(3); hit=(bits(4),r+1);break
            assert L<8
        out+=[hit[0]]*hit[1]
    out=out[:n*64]
    if xor:
        for i in range(8,len(out)): out[i]^=out[i-8]
    return n,out
M=srec(SRC); g=lambda a,n:bytes(M.get(a+i,0) for i in range(n)); w=lambda a:int.from_bytes(g(a,2),'big')
MAP=[list(g(0xffa600+r*32,32)) for r in range(16)]
PAL=[w(0xffa800+2*i) for i in range(32)]
NT,PX=nem(g(0xffab46,0x24ba)+bytes(8))
WORDS=[w(0xffd000+2*i) for i in range(228*4)]
def block(b):
    'colour index 0-31 per pixel, None = transparent'
    o=[[None]*16 for _ in range(16)]
    for q in range(4):
        v=WORDS[b*4+q]; t=(v&0x7ff)-0x100
        if not 0<=t<NT: continue
        for y in range(8):
            for x in range(8):
                c=PX[t*64+(7-y if v&0x1000 else y)*8+(7-x if v&0x800 else x)]
                if c: o[(q>>1)*8+y][(q&1)*8+x]=(v>>13&1)*16+c
    return o
BLOCKS=[block(b) for b in range(228)]
lev=lambda n:n&7
RGB9=[((c>>1)&7,(c>>5)&7,(c>>9)&7) for c in PAL]
