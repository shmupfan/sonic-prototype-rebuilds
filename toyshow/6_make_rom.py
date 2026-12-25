#!/usr/bin/env python3
"""Tokyo Toy Show test ROM: puts the rebuilt level into a private copy of the Sonic 1 disassembly and builds it.
Reads inputs/ only; writes work/s1toyshow and output/toyshow."""
import json,math,os,shutil,subprocess,sys
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from toyshow_data import *
SRC=S1DISASM; W=WORK+'/s1toyshow'; os.makedirs(OUT+'/toyshow',exist_ok=True)
if os.path.exists(W): shutil.rmtree(W)          # a generated copy
shutil.copytree(SRC,W,ignore=shutil.ignore_patterns('.git'))
S={int(k,16):[[int(c,16) for c in r] for r in v] for k,v in json.load(open(WORK+'/screens.json')).items()}
ORDER=[x for x in MAP[0][:13]]; BGO=MAP[1][:8]
assert BGO==[0x10,0x11,0x12,0x13]*2
wb=lambda v:bytes(v)
def put(p,b): open(W+'/'+p,'wb').write(b); return len(b)
# --- tiles: Sega's own compressed data, unchanged
raw=g(0xffab46,0x2500); n=0
def nemlen(d):
    hi=len(d); lo=16
    want=nem(d+bytes(8))[1]
    while lo<hi:                                   # shortest prefix that still decodes to the same tiles
        m=(lo+hi)//2
        try: ok=nem(d[:m]+b'\0'*4)[1]==want
        except Exception: ok=False
        if ok: hi=m
        else: lo=m+1
    return lo
L=nemlen(raw)+2; put('artnem/ToyShow.nem',raw[:L+(L&1)])
# --- 16x16 blocks: same words, tile base 100h removed, palette lines moved up two (Sonic and objects own lines 0 and 1)
def word(v):
    t=(v&0x7ff)-0x100
    return (v&0x9800)|(((v>>13&3)+2)<<13)|t if t>0 else 0
blk=[word(v) for v in WORDS]
bits=''.join('111'+f'{len(c)-1:04b}'+''.join(f'{v>>15&1:b}{v>>14&1:b}{v>>13&1:b}{v>>12&1:b}{v>>11&1:b}{v&0x7ff:011b}' for v in c) for c in (blk[i:i+15] for i in range(0,len(blk),15)))+'1111111'
bits+='0'*(-len(bits)%8)
eni=bytes([11,0x1f,0,0,0,0])+bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)); put('map16/ToyShow.eni',eni+bytes(2+len(eni)%2))
# --- 256x256 chunks 01-13h, ground blocks marked solid
GROUND=range(1,70)
ch=b''
for i in range(1,0x14):
    for r in S.get(i,[[0]*16]*16):
        for c in r:
            b=c&0x7ff; ch+=((c&0x800)|b|(0x6000 if b in GROUND and i<0x10 else 0)).to_bytes(2,'big')
CH=ch
def kos(d):
    'plain Kosinski stream, literals only'
    o=bytearray(); desc=[];buf=bytearray(); pos=0
    def flush():
        nonlocal desc,buf
        v=sum(b<<i for i,b in enumerate(desc)); o.extend(v.to_bytes(2,'little')); o.extend(buf); desc=[];buf=bytearray()
    def bit(b):
        desc.append(b)
    out=[]
    # the decoder fetches the next descriptor right after using bit 16, before the byte that bit describes
    toks=[(1,bytes([x])) for x in d]+[(0,b''),(1,b'\0\xf0\0')]
    o=bytearray(); i=0; allbits=[t[0] for t in toks]
    allbits+= [0]*(-len(allbits)%16)
    words=[sum(b<<k for k,b in enumerate(allbits[j:j+16])).to_bytes(2,'little') for j in range(0,len(allbits),16)]+[b'\0\0']
    o+=words[0]
    for k,(b,data) in enumerate(toks):
        if k%16==15: o+=words[k//16+1]
        o+=data
    return bytes(o)
k=kos(ch); put('map256/ToyShow.kos',k+bytes(len(k)%2))
# --- layouts
put('levels/toyshow.bin',bytes([13,0]+ORDER+[1])); put('levels/toyshowbg.bin',bytes([7,0]+BGO))
# --- palette: line 1 keeps Green Hill's object colours, lines 2 and 3 are the 1990 colours
gp=open(SRC+'/palette/Green Hill Zone.bin','rb').read(); put('palette/ToyShow.bin',gp[:32]+b''.join(v.to_bytes(2,'big') for v in PAL))
put('startpos/toyshow.bin',(0x50).to_bytes(2,'big')+(168).to_bytes(2,'big'))
# --- collision (made here; Sega's is lost): grass line averaged over 16 px, feet 2 px into the grass
level=[sum((S[i][r] for i in ORDER),[]) for r in range(16)]
def solid(x,y):
    c=level[y>>4][x>>4]; b=c&0x7ff
    if b not in GROUND: return False
    xx=x&15; xx=15-xx if c&0x800 else xx
    return BLOCKS[b][y&15][xx] is not None
top=[next(y for y in range(256) if solid(x,y)) for x in range(3328)]
sm=[sum(top[max(0,min(3327,x+d))] for d in range(-8,8))/16+2 for x in range(3328)]
acc={}
for r in range(16):
    for c in range(208):
        v=level[r][c]; b=v&0x7ff
        if b in GROUND:
            a=[max(0,min(16,r*16+16-sm[c*16+x])) for x in range(16)]; acc.setdefault(b,[]).append(a[::-1] if v&0x800 else a)
Hh=[[0]*16 for _ in range(256)]; ang=[0xff]*256; spread=0
for b,L2 in acc.items():
    m=[sum(a[x] for a in L2)/len(L2) for x in range(16)]; spread=max(spread,max(abs(a[x]-m[x]) for a in L2 for x in range(16)))
    if max(m)-min(m)<1: m=[sum(m)/16]*16           # flat grass: keep it exactly level
    Hh[b]=[round(v) for v in m]
    part=[(x,v) for x,v in enumerate(m) if 0<v<16]
    if len(part)>=2:
        n=len(part);mx=sum(p[0] for p in part)/n;my=sum(p[1] for p in part)/n
        s=sum((p[0]-mx)*(p[1]-my) for p in part)/sum((p[0]-mx)**2 for p in part); ang[b]=round(-math.atan(s)*128/math.pi)&0xff&~1
        if ang[b] in (2,254): ang[b]=0
E8=lambda v:v&0xff
rot=[[ (lambda cols: 16 if len(cols)==16 else 0 if not cols else (16-cols[0] if cols[-1]==15 else -(cols[-1]+1)))([x for x in range(16) if h[x]>=16-y]) for y in range(16)] for h in Hh]
put('collide/ToyShow Normal.bin',bytes(E8(v) for h in Hh for v in h)); put('collide/ToyShow Rotated.bin',bytes(E8(v) for h in rot for v in h))
put('collide/ToyShow Angle.bin',bytes(ang)); put('collide/ToyShow.bin',bytes(b if b in acc else 0 for b in range(768)))
def floor(x):
    for r in range(16):
        v=level[r][x>>4]; b=v&0x7ff
        if b in GROUND:
            h=Hh[b][15-(x&15) if v&0x800 else x&15]
            if h: return r*16+16-h
F=[floor(x) for x in range(3328)]; print('collision blocks',len(acc),'largest disagreement between uses %.2f px'%spread,'largest step',max(abs(a-b) for a,b in zip(F,F[1:])),'floor range',min(F),max(F),'max gap to grass %.1f'%max(abs(a-b) for a,b in zip(F,sm)))
json.dump(F,open(WORK+'/floor.json','w')); open(WORK+'/blk.bin','wb').write(b''.join(v.to_bytes(2,'big') for v in blk)); open(WORK+'/chunks.bin','wb').write(CH)
# --- code changes
def sub(f,*pairs):
    p=W+'/'+f; s=open(p,encoding='utf-8').read()
    for a,b in pairs:
        assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
sub('sonic.asm',
 ('		move.b	#id_Title,(v_gamemode).w		; go to title screen\n','		clr.w	(v_zone_act).w\n		clr.w	(f_demo).w\n		clr.b	(v_lastlamp).w\n		bra.w	PlayLevel				; Toy Show: straight into the level\n'),
 ('Level_NoPLC:\n','Level_NoPLC:\n		moveq	#plcid_Main,d0				; Toy Show: normally loaded by the title screen\n		bsr.w	AddPLC\n'),
 ('Nem_GHZ_1st:	binclude','		include	"_incObj/Toy Show Enemy.asm"\nNem_ToyShow:	binclude	"artnem/ToyShow.nem"\n		even\nBlk16_ToyShow:	binclude	"map16/ToyShow.eni"\n		even\nBlk256_ToyShow:	binclude	"map256/ToyShow.kos"\n		even\nCol_ToyShow:	binclude	"collide/ToyShow.bin"\n		even\nArt_ToySign:	binclude	"artunc/ToyShow Sign.bin"\n		even\nArt_ToyEnemy:	binclude	"artunc/ToyShow Enemy.bin"\n		even\nNem_GHZ_1st:	binclude'),
 ('collide/Angle Map.bin','collide/ToyShow Angle.bin'),('collide/Collision Array (Normal).bin','collide/ToyShow Normal.bin'),('collide/Collision Array (Rotated).bin','collide/ToyShow Rotated.bin'),
 ('ColPointers:	dc.l Col_GHZ','ColPointers:	dc.l Col_ToyShow'),
 ('"levels/ghz1.bin"','"levels/toyshow.bin"\n		even'),('"levels/ghzbg.bin"','"levels/toyshowbg.bin"\n		even'),
 ('		dc.w ObjPos_GHZ1-ObjPos_Index, ObjPos_Null-ObjPos_Index\n		dc.w ObjPos_GHZ2','		dc.w ObjPos_Null-ObjPos_Index, ObjPos_Null-ObjPos_Index\n		dc.w ObjPos_GHZ2'))
sub('_inc/LevelHeaders.asm',('lhead	plcid_GHZ,	Nem_GHZ_2nd,	plcid_GHZ2,	Blk16_GHZ,	Blk256_GHZ,','lhead	plcid_GHZ,	Nem_ToyShow,	0,		Blk16_ToyShow,	Blk256_ToyShow,'))
p=W+'/_inc/Pattern Load Cues.asm'; s=open(p,encoding='utf-8').read(); a=s.index('		plcm	Nem_GHZ_1st'); s=s[:a]+'		plcm	Nem_ToyShow,	ArtTile_Level\n'+s[s.index('PLC_GHZ_end:'):]; open(p,'w',encoding='utf-8').write(s)
sub('_inc/Palette.asm',('"palette/Green Hill Zone.bin"','"palette/ToyShow.bin"'),('		dc.w PalCycle_GHZ-PalCycle_Index		; Ending','		dc.w PalCycle_GHZ-PalCycle_Index		; Ending') ,('PalCycle_GHZ:\n','PalCycle_GHZ:\n		rts						; Toy Show: no water colour cycling\n'))
sub('_inc/LevelSizeArray.asm',('lvlsize     0, $24BF,     0,  $300 ; GHZ1','lvlsize     0,  $BC0,   $10,   $10 ; Toy Show: height locked, raising it shows background rows that were never seen in 1990'))
sub('_inc/DynamicLevelEvents.asm',('		move.w	#$300,(v_limitbtm1).w			; initial boundary\n		cmpi.w	#$1780','		rts						; Toy Show: fixed height\n		cmpi.w	#$1780'))
sub('_inc/LevelSizeLoad & BgScrollSpeed.asm',('StartLocArray:	binclude	"startpos/ghz1.bin"','StartLocArray:	binclude	"startpos/toyshow.bin"'))
f='_inc/Level Drawing (REV01).asm'; p=W+'/'+f; s=open(p,encoding='utf-8').read()
i,j,e=s.index('DrawBG_Bottom:'),s.index('DrawBG_Block3:'),s.index('; End of function Draw_SBZ')
A,B,C,D=s[:i],s[i:j],s[j:e],s[e:]
assert B.count('#screen_height/2,d4')==4 and B.count('#3-1,d6')==2 and C.count('#64,d4')==4 and C.count('#3-1,d6')==2
B=B.replace('#screen_height/2,d4','#144,d4').replace('#3-1,d6','#5-1,d6'); C=C.replace('#64,d4','#0,d4').replace('#3-1,d6','#9-1,d6')
s=A+B+C+D; m='dc.b 0,0,0,0,6,6,6,4,4,4,0,0,0,0,0,0'; assert s.count(m)==1; s=s.replace(m,'dc.b 6,6,6,6,6,6,6,6,6,4,4,4,4,4,4,4'); open(p,'w',encoding='utf-8').write(s)
f='_inc/DeformLayers (REV01).asm'; p=W+'/'+f; s=open(p,encoding='utf-8').read(); i=s.index('Deform_GHZ:\n'); j=s.index('; End of function Deform_GHZ')
s=s[:i]+'''Deform_GHZ:
		; mountains: a quarter of camera speed
		move.w	(v_scrshiftx).w,d4
		ext.l	d4
		asl.l	#6,d4
		moveq	#0,d6
		bsr.w	BGScroll_Block3
		; water: half of camera speed
		move.w	(v_scrshiftx).w,d4
		ext.l	d4
		asl.l	#7,d4
		moveq	#0,d6
		bsr.w	BGScroll_Block2
		clr.w	(v_bgscrposy_vdp).w
		lea	(v_hscrolltablebuffer).w,a1
		move.w	(v_screenposx).w,d0
		neg.w	d0
		swap	d0
		move.w	(v_bg3screenposx).w,d0
		neg.w	d0
		move.w	#144-1,d1
	.mountains:
		move.l	d0,(a1)+
		dbf	d1,.mountains
		move.w	(v_bg2screenposx).w,d0
		neg.w	d0
		move.w	#80-1,d1
	.water:
		move.l	d0,(a1)+
		dbf	d1,.water
		rts
'''+s[j:]; open(p,'w',encoding='utf-8').write(s)
# --- scenery objects: Sega's sprite layouts (ACT.ASM bgsprpat), positions from Hidden Palace's animation
from scenery_data import *
import sign_art
SIGN_Y=80   # the tracing grid put it at 74; the photo's grass line comes out 4 to 5 px too high on that grid, so the text belongs lower
SIGN_T,_,_=sign_art.tiles(); put('artunc/ToyShow Sign.bin',b''.join(bytes(int(a)<<4|int(b) for a,b in zip(t.flat[::2],t.flat[1::2])) for t in SIGN_T))
h=lambda v:'$%X'%(v&0xff)
# --- the lost enemy: layouts and animation read from Sega's ENEMY.ASM, drawing in enemy_art.py, position from the 1990 magazine picture
import enemy_art
from sega_tables import ENEMY_ANIMATION as ANI
put('artunc/ToyShow Enemy.bin',b''.join(bytes(int(a)<<4|int(b) for a,b in zip(t.flat[::2],t.flat[1::2])) for t in enemy_art.tiles()))
assert [a[-1] for a in ANI]==[-1]*3
EFIT=dict(x=1539)   # measured from the 1990 magazine picture, see NOTES.md
print('enemy at',EFIT['x'],'floor there',floor(EFIT['x']),'animation',ANI)
asm=["""
; ===========================================================================
; Tokyo Toy Show scenery. Sprite layouts are Sega's; this code is new.
; ===========================================================================
tsc_x0:		equ $30
tsc_y0:		equ $32
tsc_time:	equ $34
tsc_speed:	equ $36
tsc_state:	equ $38

ToyScenery_Load:
		move	#$2700,sr				; lettering goes straight after the 512 level tiles, where Sega's code expects it
		lea	(vdp_control_port).l,a6
		move.w	#$8F02,(a6)
		move.l	#$40000001,(a6)				; VRAM $4000 = tile $200
		lea	(Art_ToySign).l,a1
		move.w	#2096-1,d0
.art:
		move.l	(a1)+,(vdp_data_port).l
		dbf	d0,.art
		move	#$2300,sr
		lea	ToyScenery_List(pc),a2
		lea	(v_lvlobjspace).w,a1
.next:
		move.w	(a2)+,d0				; kind and frame, or -1 at the end
		bmi.s	.done
		move.b	#id_ToyScenery,obID(a1)
		move.b	d0,obFrame(a1)
		lsr.w	#8,d0
		move.b	d0,obSubtype(a1)
		move.w	(a2)+,tsc_x0(a1)
		move.w	(a2)+,tsc_y0(a1)
		move.w	(a2)+,obGfx(a1)
		move.w	(a2)+,d0
		move.b	d0,obPriority(a1)
		move.w	(a2)+,tsc_speed(a1)
		move.l	#Map_ToyScenery,obMap(a1)
		move.b	#48,obActWid(a1)
		lea	object_size(a1),a1
		bra.s	.next
.done:
		move	#$2700,sr
		lea	(vdp_control_port).l,a6
		move.l	#$7A000001,(a6)				; VRAM $7A00 = tile $3D0, where Sega's enemy00 expects its art
		lea	(Art_ToyEnemy).l,a2
		move.w	#82*8-1,d0
.enemyart:
		move.l	(a2)+,(vdp_data_port).l
		dbf	d0,.enemyart
		move	#$2300,sr
		move.b	#id_ToyEnemy,obID(a1)
		rts

ToyScenery:
		move.b	obSubtype(a0),d0
		beq.s	.level
		subq.b	#1,d0
		beq.s	.show
		subq.b	#1,d0
		bne.s	ToyScenery_Sign
		move.w	tsc_speed(a0),d0
		add.w	d0,tsc_time(a0)
.show:
		jmp	(DisplaySprite).l			; placed when drawn, after the camera has moved
.level:
		move.b	#sprite_cam_field,obRender(a0)
		move.w	tsc_x0(a0),obX(a0)
		move.w	tsc_y0(a0),obY(a0)
		jmp	(DisplaySprite).l

; "Debut approaching". Layout, stopping places, draw order, 4 second hold and leaving with the level are from
; Sega's de1991 object (the last two from its disabled lines). Start delay and slide speed are made up here.
ToyScenery_Sign:
		move.b	#96,obActWid(a0)
		move.b	tsc_state(a0),d0
		beq.s	.wait
		subq.b	#1,d0
		beq.s	.slide
		subq.b	#1,d0
		bne.s	.show
		addq.w	#1,tsc_time(a0)
		cmpi.w	#4*60,tsc_time(a0)
		blo.s	.show
		addq.b	#1,tsc_state(a0)			; from here it belongs to the level and scrolls away with it
		move.b	#sprite_cam_field,obRender(a0)
		move.w	tsc_x0(a0),d0
		add.w	(v_screenposx).w,d0
		move.w	d0,obX(a0)
		move.w	tsc_y0(a0),d0
		add.w	(v_screenposy).w,d0
		move.w	d0,obY(a0)
.show:
		jmp	(DisplaySprite).l
.wait:
		addq.w	#1,tsc_time(a0)
		cmpi.w	#90,tsc_time(a0)
		blo.s	.hide
		clr.w	tsc_time(a0)
		addq.b	#1,tsc_state(a0)
		move.w	tsc_x0(a0),d0
		addi.w	#$80+320,d0
		move.w	d0,obX(a0)
		move.w	tsc_y0(a0),d0
		addi.w	#$80,d0
		move.w	d0,obScreenY(a0)
.hide:
		rts
.slide:
		subq.w	#4,obX(a0)
		move.w	tsc_x0(a0),d0
		addi.w	#$80,d0
		cmp.w	obX(a0),d0
		blo.s	.show
		move.w	d0,obX(a0)
		addq.b	#1,tsc_state(a0)
		bra.s	.show

; in: a0 = object; out: d2, d3 = sprite position. Uses d0.
ToyScenery_Pos:
		move.b	obSubtype(a0),d0
		beq.s	.done
		cmpi.b	#3,d0
		bhs.s	.done
		move.w	#$80+16,d2
		sub.w	(v_screenposy).w,d2
		add.w	tsc_y0(a0),d2
		move.w	tsc_x0(a0),d3				; the front plane moves at twice camera speed
		sub.w	(v_screenposx).w,d3
		sub.w	(v_screenposx).w,d3
		subq.b	#1,d0
		bne.s	.cloud
		andi.w	#$3FF,d3				; front pieces repeat every 1024 pixels
		cmpi.w	#$3B0,d3
		blo.s	.place
		subi.w	#$400,d3
		bra.s	.place
.cloud:
		sub.w	tsc_time(a0),d3
		andi.w	#$1FF,d3				; clouds repeat every 512 pixels, as in Sega's kumo code
		cmpi.w	#$1B0,d3
		blo.s	.place
		subi.w	#$200,d3
.place:
		addi.w	#$80,d3
		move.w	d3,obX(a0)
		move.w	d2,obScreenY(a0)
.done:
		rts

ToyScenery_List:"""]
def ent(kind,fr,x,y,gfx,pri,sp=0): asm.append('		dc.w	$%X,$%X,$%X,$%X,%d,%d'%(kind<<8|fr,x&0xffff,y&0xffff,gfx,pri,sp))
for x,y,v in CLOUDS: ent(2,CLOUD,x,y,0xC000,0,v-2)
for x,n,y in FRONT:
    base=FRAMES[ROCK if n=='rock' else PALM+ext(y)]
    cut=[t for t in base if y+s8(t[0])<224]
    if cut not in FRAMES: FRAMES.append(cut)
    ent(1,FRAMES.index(cut),x,y,0xC000,0)
for x in POSTS_W: ent(0,POSTW,x,176,0x4000,4)
for x in POST_S: ent(0,POSTS,x,176,0x4000,4)
for x,y in TRUNKS: ent(0,TRUNK,x,y-4,0x4000,4)
for x in BUSHES: ent(0,BUSH,x,157,0x4000,3)
for k,fr in enumerate((sign_art.DE,sign_art.SE)): FRAMES.append(fr); ent(3,len(FRAMES)-1,sign_art.X0[k],SIGN_Y,0x200,1)
asm.append('		dc.w	-1\nMap_ToyScenery:')
asm+=['		dc.w	.f%d-Map_ToyScenery'%i for i in range(len(FRAMES))]
for i,fr in enumerate(FRAMES):
    asm.append('.f%d:	dc.b	%d'%(i,len(fr))); asm+=['		dc.b	'+','.join(h(v) for v in t) for t in fr]
asm.append('		even\n'); open(W+'/_incObj/Toy Show Scenery.asm','w').write('\n'.join(asm)); asm=[]
asm.append('''
; ===========================================================================
; The 1990 enemy (Sega's enemy00). New code that follows Sega's: wait 96 frames, turn to Sonic, jump at him.
; Like Sega's surviving version it does not touch Sonic.
; ===========================================================================
ten_time:	equ $30
ten_home:	equ %d

ToyEnemy:
		moveq	#0,d0
		move.b	obRoutine(a0),d0
		move.w	ToyEnemy_Index(pc,d0.w),d1
		jmp	ToyEnemy_Index(pc,d1.w)
ToyEnemy_Index:	dc.w ToyEnemy_Init-ToyEnemy_Index, ToyEnemy_Wait-ToyEnemy_Index
		dc.w ToyEnemy_Up-ToyEnemy_Index, ToyEnemy_Down-ToyEnemy_Index

ToyEnemy_Init:							; stays unloaded until the camera is close, as the object manager would do
		move.w	#ten_home,d0
		sub.w	(v_screenposx).w,d0
		addi.w	#64,d0
		cmpi.w	#64+320+64,d0
		bhs.w	.off
		move.w	#ten_home,obX(a0)
		move.w	#%d,obY(a0)
		move.b	#14,obHeight(a0)
		move.b	#7,obWidth(a0)
		move.b	#24,obActWid(a0)
		move.b	#2,obPriority(a0)
		move.b	#sprite_cam_field,obRender(a0)
		move.w	#$3D0,obGfx(a0)
		move.l	#Map_ToyEnemy,obMap(a0)
		move.w	#96-1,ten_time(a0)
		clr.w	obVelX(a0)
		clr.w	obVelY(a0)
		clr.b	obStatus(a0)
		clr.b	obAnim(a0)
		move.b	#-1,obPrevAni(a0)
		move.b	#6,obRoutine(a0)			; Sega starts it falling on to the ground
.off:
		rts

ToyEnemy_Wait:
		bclr	#0,obStatus(a0)
		move.w	(v_player+obX).w,d0
		cmp.w	obX(a0),d0
		blo.s	.left
		bset	#0,obStatus(a0)
.left:
		subq.w	#1,ten_time(a0)
		bpl.w	ToyEnemy_Show
		move.w	#96-1,ten_time(a0)
		move.w	#-$200,obVelX(a0)
		btst	#0,obStatus(a0)
		beq.s	.jump
		neg.w	obVelX(a0)
.jump:
		move.w	#-$600,obVelY(a0)
		move.b	#1,obAnim(a0)
		move.b	#4,obRoutine(a0)
		bra.w	ToyEnemy_Show

ToyEnemy_Up:
		jsr	(ObjectFall).l
		tst.w	obVelY(a0)
		bmi.w	ToyEnemy_Show
		move.b	#2,obAnim(a0)
		move.b	#6,obRoutine(a0)
		bra.w	ToyEnemy_Show

ToyEnemy_Down:
		jsr	(ObjectFall).l
		jsr	(ObjFloorDist).l
		tst.w	d1
		bpl.w	ToyEnemy_Show
		add.w	d1,obY(a0)
		clr.w	obVelX(a0)
		clr.w	obVelY(a0)
		clr.b	obAnim(a0)
		move.b	#2,obRoutine(a0)

ToyEnemy_Show:
		cmpi.w	#24,obX(a0)				; keep it inside the level
		bge.s	.right
		move.w	#24,obX(a0)
.right:
		cmpi.w	#$BC0+320-24,obX(a0)
		ble.s	.range
		move.w	#$BC0+320-24,obX(a0)
.range:
		move.w	obX(a0),d0				; left far behind: go back to the start position
		sub.w	(v_screenposx).w,d0
		addi.w	#192,d0
		cmpi.w	#192+320+192,d0
		blo.s	.draw
		clr.b	obRoutine(a0)
		rts
.draw:
		lea	(Ani_ToyEnemy).l,a1
		jsr	(AnimateSprite).l
		jmp	(DisplaySprite).l

Ani_ToyEnemy:	dc.w .a0-Ani_ToyEnemy, .a1-Ani_ToyEnemy, .a2-Ani_ToyEnemy'''%(EFIT['x'],floor(EFIT['x'])-14))
for k,a in enumerate(ANI): asm.append('.a%d:		dc.b %s,afEnd'%(k,','.join(map(str,a[:-1]))))
asm.append('		even\nMap_ToyEnemy:'); asm+=['		dc.w	.f%d-Map_ToyEnemy'%i for i in range(5)]
for i,fr in enumerate(enemy_art.LAYOUT): asm.append('.f%d:	dc.b	%d'%(i,len(fr))); asm+=['		dc.b	'+','.join(h(v) for v in t) for t in fr]
asm.append('		even\n'); open(W+'/_incObj/Toy Show Enemy.asm','w').write('\n'.join(asm))   # kept out of the main code: branches there are at their limit
sub('_inc/Objects.asm',('BuildSpr_Draw:\n','''BuildSpr_Draw:
		cmpi.b	#id_ToyScenery,obID(a0)			; Toy Show: scenery skips pieces that are off screen
		bne.w	.normal
		jsr	(ToyScenery_Pos).l
		movea.w	obGfx(a0),a3
.piece:
		cmpi.b	#sprites_max,d5
		beq.s	.done
		move.b	(a1),d4
		ext.w	d4
		add.w	d2,d4
		cmpi.w	#$80+screen_height,d4
		bge.s	.skip
		moveq	#0,d0
		move.b	1(a1),d0
		andi.w	#$C,d0
		add.w	d0,d0
		addq.w	#8,d0					; piece width in pixels
		move.b	4(a1),d4
		ext.w	d4
		add.w	d3,d4
		cmpi.w	#$80+screen_width,d4
		bge.s	.skip
		add.w	d4,d0
		cmpi.w	#$80,d0
		ble.s	.skip
		move.b	(a1),d0
		ext.w	d0
		add.w	d2,d0
		move.w	d0,(a2)+
		move.b	1(a1),(a2)+
		addq.b	#1,d5
		move.b	d5,(a2)+
		move.b	2(a1),d0
		lsl.w	#8,d0
		move.b	3(a1),d0
		add.w	a3,d0
		move.w	d0,(a2)+
		move.w	d4,(a2)+
.skip:
		addq.w	#5,a1
		dbf	d1,.piece
.done:
		rts
.normal:
'''),('id_Obj04:		objptr	NullObject		; 04','id_ToyScenery:		objptr	ToyScenery		; 04'),('id_Obj05:		objptr	NullObject		; 05','id_ToyEnemy:		objptr	ToyEnemy		; 05'))
sub('sonic.asm',('		jsr	(ObjPosLoad).l				; initialize object manager\n','		jsr	(ObjPosLoad).l				; initialize object manager\n		jsr	(ToyScenery_Load).l\n'),
 ('		include	"_incObj/11 GHZ Bridge.asm"','		include	"_incObj/Toy Show Scenery.asm"\n		include	"_incObj/11 GHZ Bridge.asm"'))
import glob
p=[f for f in glob.glob(W+'/_incObj/*.asm') if '\nSonic_LevelBound:' in open(f,encoding='utf-8').read()][0]; s=open(p,encoding='utf-8').read()
i=s.index('\nSonic_LevelBound:'); j=s.index('addi.w	#64,d0',i); assert j-i<2500
s=s[:j]+'addi.w	#0,d0'+s[j+len('addi.w	#64,d0'):]; open(p,'w',encoding='utf-8').write(s)      # stop him at the visible edge
p=W+'/sonic.asm'; s=open(p,encoding='utf-8').read(); a='		move.b	#id_HUD,(v_hud).w			; load HUD object\n'; i=s.index('Level_NoPLC:'); j=s.index(a,i); assert s.count(a)==2 and j-i<9000,j-i
s=s[:j]+'		; Toy Show: no score display. The 1990 booth photo shows none, and it frees 10 sprites\n'+s[j+len(a):]; open(p,'w',encoding='utf-8').write(s)
r=subprocess.run(['lua','build.lua'],cwd=W,capture_output=True,text=True); print((r.stdout+r.stderr)[-2500:])
if not os.path.exists(W+'/s1built.bin'): sys.exit('build failed')
b=open(W+'/s1built.bin','rb').read(); assert len(b)<=1<<20; open(OUT+'/toyshow/ToyShow-test.bin','wb').write(b); print('ROM bytes',len(b),b[0x100:0x110])
