# "Debut approaching" lettering, redrawn from the 1990 booth photo onto Sega's own sprite layout (ACT.ASM td1991pat).
import numpy as np
from PIL import Image,ImageDraw
from sega_tables import LETTERING
DE,SE=LETTERING
NT=0x106; X0={0:64,1:200}; Y0=74                                  # where Sega's code stops each half on screen
RED,WHITE,DARK=12,6,13                                            # colours in Sonic's palette line
# strokes in screen pixels: (width, points)
KANA=[(9,[(41,45),(53,45)]),(8,[(61,35),(63,35)]),(9,[(37,65),(57,65)]),(9,[(50,66),(50,86),(48,97),(43,109)]),            # de
 (9,[(73,36),(74,60),(76,90),(78,107),(83,112),(92,112)]),(9,[(93,38),(90,54),(85,68),(78,78)]),(9,[(93,37),(98,35)]),              # bi
 (9,[(109,75),(117,75)]),(9,[(117,75),(116,92),(116,111)]),(9,[(108,112),(123,112)]),(13,[(135,82),(145,82)])]                         # yu, bar
SETSU=[(7,[(180,35),(180,111),(174,110)]),(7,[(173,53),(185,53)]),(7,[(173,85),(186,78)]),                                             # hand
 (7,[(205,35),(205,42)]),(7,[(195,46),(218,46)]),(6,[(199,50),(201,59)]),(6,[(213,50),(210,59)]),(7,[(194,65),(221,65)]),           # stand
 (6,[(204,71),(197,93),(212,102),(219,112)]),(6,[(216,84),(209,100),(201,108),(190,113)]),(7,[(193,82),(221,82)])]                      # woman
KIN=[(7,[(235,43),(238,47)]),(7,[(230,76),(235,76),(234,99)]),(7,[(230,108),(234,104),(243,110),(255,113),(274,113)]),                       # road
 (7,[(270,43),(259,47),(248,49)]),(7,[(248,49),(248,74),(246,88),(243,96)]),(7,[(250,69),(271,69)]),(7,[(261,70),(261,101)])]         # axe
def canvas(strokes,S=8):
    I=Image.new('L',(300*S,130*S)); d=ImageDraw.Draw(I)
    for w,p in strokes:
        q=[(x*S,y*S) for x,y in p]; r=w*S/2
        d.line(q,fill=255,width=int(w*S),joint='curve')
        for x,y in q: d.ellipse([x-r,y-r,x+r,y+r],fill=255)
    a=np.asarray(I).reshape(130,S,300,S).mean((1,3))>127
    o=a.copy()
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): o|=np.roll(a,(dy,dx),(0,1))
    out=np.zeros((130,300),np.uint8); out[o]=WHITE; out[a]=RED; return out
s8=lambda v:v-256 if v>127 else v
def tiles():
    full=[canvas(KANA),canvas(SETSU+KIN)]; T=np.zeros((NT,8,8),np.uint8); lost=0
    for k,(M,img) in enumerate(zip((DE,SE),full)):
        cov=np.zeros(img.shape,bool)
        for y,sz,hi,t,x in M:
            n=(hi&7)<<8|t; w=(sz>>2&3)+1; h=(sz&3)+1; X=X0[k]+s8(x); Y=Y0+s8(y)
            for cx in range(w):
                for cy in range(h): T[n]=img[Y+cy*8:Y+cy*8+8,X+cx*8:X+cx*8+8]; cov[Y+cy*8:Y+cy*8+8,X+cx*8:X+cx*8+8]=1; n+=1
        lost+=int(((img>0)&~cov).sum())
    return T,full,lost
