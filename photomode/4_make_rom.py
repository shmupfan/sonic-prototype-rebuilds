#!/usr/bin/env python3
"""Marble Zone photo mode ROM: a port of Sega's PHOTO.ASM (15 Nov 1990) onto a private copy of the Sonic 1 disassembly."""
import os,shutil,subprocess,sys,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from paths import *
SRC=S1DISASM; W=WORK+'/s1photo'; os.makedirs(OUT+'/photomode',exist_ok=True)
MAG=(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (124,27,6,1)     # x, y, pose, flip in the magazine, see NOTES.md
if os.path.exists(W): shutil.rmtree(W)          # a generated copy
shutil.copytree(SRC,W,ignore=shutil.ignore_patterns('.git'))
Z=np.load(WORK+'/scene.npz'); T=Z['tiles']; md=lambda c:int(round(c[2]*7))<<9|int(round(c[1]*7))<<5|int(round(c[0]*7))<<1
put=lambda p,b:open(W+'/'+p,'wb').write(b)
put('artunc/Photo Marble.bin',b''.join(bytes(int(a)<<4|int(b) for a,b in zip(t.flat[::2],t.flat[1::2])) for t in T))
put('tilemaps/Photo Marble.bin',b''.join((int(p)+1<<13|int(t)).to_bytes(2,'big') for t,p in zip(Z['map'].flat,Z['pal'].flat)))
sp=bytearray(open(SRC+'/palette/Sonic.bin','rb').read()[:32]); sp[:2]=md(Z['colors'][0][0]).to_bytes(2,'big')
put('palette/Photo Marble.bin',bytes(sp)+b''.join(md(c).to_bytes(2,'big') for p in Z['colors'] for c in p))
open(W+'/_inc/Photo Mode.asm','w').write(f'''
; ===========================================================================
; Photo mode, after Sega's PHOTO.ASM and the disabled play02 object in SPACT.ASM.
; D-pad: move one pixel.  B: flip.  C: next pose (0 to 24).   - all Sega's
; A: Sega's went to the next scene; only one survives, so it swaps between the position in the code and the magazine's.
; Start: Sega's paused or left the mode; here it freezes the animation.
; ===========================================================================
photo_flip:	equ $30
photo_freeze:	equ $31
photo_spot:	equ $32

GM_Photo:
		move.b	#bgm_Stop,d0
		jsr	(QueueSound2).l
		jsr	(ClearPLC).l
		jsr	(PaletteFadeOut).l
		lea	(vdp_control_port).l,a6
		move.w	#vreg_mode1|%000100,(a6)
		move.w	#vreg_fgvram|(vram_fg>>10),(a6)
		move.w	#vreg_bgvram|(vram_bg>>13),(a6)
		move.w	#vreg_bgcolor|0<<4|0,(a6)
		move.w	#vreg_mode3|%0000,(a6)
		move.w	#$8F02,(a6)
		clr.b	(f_wtr_state).w
		disable_ints
		disable_display
		jsr	(ClearScreen).l
		lea	(vdp_data_port).l,a5
		move.l	#$40000000,4(a5)			; tiles from VRAM 0, as in PHOTO.ASM
		lea	(Art_PhotoMarble).l,a0
		move.w	#{len(T)*8}-1,d0
.art:
		move.l	(a0)+,(a5)
		dbf	d0,.art
		lea	(Map_PhotoMarble).l,a0
		move.l	#$40000003,d1				; plane A, 40 x 28
		moveq	#28-1,d2
.row:
		move.l	d1,4(a5)
		moveq	#20-1,d0
.cell:
		move.l	(a0)+,(a5)
		dbf	d0,.cell
		addi.l	#$800000,d1
		dbf	d2,.row
		lea	(v_objspace).w,a1
		moveq	#0,d0
		move.w	#$2000/4-1,d1
.clear:
		move.l	d0,(a1)+
		dbf	d1,.clear
		move.l	d0,(v_screenposx).w
		move.l	d0,(v_screenposy).w
		move.l	d0,(v_scrposy_vdp).w
		move.b	#-1,(v_sonframenum).w
		lea	(Pal_PhotoMarble).l,a0
		lea	(v_palette_fading).w,a1
		moveq	#$80/4-1,d0
.pal:
		move.l	(a0)+,(a1)+
		dbf	d0,.pal
		lea	(v_player).w,a0
		move.b	#id_SonicPlayer,obID(a0)
		move.l	#Map_Sonic,obMap(a0)
		move.w	#ArtTile_Sonic,obGfx(a0)
		move.b	#sprite_cam_field,obRender(a0)
		move.b	#2,obPriority(a0)
		move.b	#$18,obActWid(a0)
		move.b	#$13,obHeight(a0)
		move.b	#9,obWidth(a0)
		move.w	#$21,obX(a0)				; picset3: Sonic at $21,$32
		move.w	#$32,obY(a0)
		move.b	#id_Walk,obAnim(a0)			; pose 2 then; the RAM dumps in PHOTO.ASM show that was walking
		bsr.w	Photo_Draw
		enable_display
		jsr	(PaletteFadeIn).l
Photo_Loop:
		move.b	#id_VBlank_Continue,(v_vblank_routine).w
		jsr	(WaitForVBlank).l
		lea	(v_player).w,a0
		bsr.s	Photo_Control
		bsr.w	Photo_Draw
		bra.s	Photo_Loop

Photo_Control:
		move.b	(v_jpadhold1).w,d4
		btst	#0,d4
		beq.s	.nup
		subq.w	#1,obY(a0)
.nup:
		btst	#1,d4
		beq.s	.ndown
		addq.w	#1,obY(a0)
.ndown:
		btst	#2,d4
		beq.s	.nleft
		subq.w	#1,obX(a0)
.nleft:
		btst	#3,d4
		beq.s	.nright
		addq.w	#1,obX(a0)
.nright:
		move.b	(v_jpadpress1).w,d4
		btst	#4,d4
		beq.s	.nflip
		addq.b	#1,photo_flip(a0)
		andi.b	#3,photo_flip(a0)
.nflip:
		btst	#5,d4
		beq.s	.npose
		addq.b	#1,obAnim(a0)
		cmpi.b	#24+1,obAnim(a0)
		blo.s	.npose
		clr.b	obAnim(a0)
.npose:
		btst	#7,d4
		beq.s	.nstart
		eori.b	#1,photo_freeze(a0)
.nstart:
		btst	#6,d4
		beq.s	.nspot
		clr.b	photo_freeze(a0)
		eori.b	#1,photo_spot(a0)
		beq.s	.code
		move.w	#{MAG[0]},obX(a0)				; measured from the magazine picture
		move.w	#{MAG[1]},obY(a0)
		move.b	#{MAG[2]},obAnim(a0)
		move.b	#{MAG[3]},photo_flip(a0)
		rts
.code:
		move.w	#$21,obX(a0)
		move.w	#$32,obY(a0)
		move.b	#id_Walk,obAnim(a0)
		clr.b	photo_flip(a0)
.nspot:
		rts

Photo_Draw:
		tst.b	photo_freeze(a0)
		bne.s	.still
		jsr	(Sonic_Animate).l
.still:
		andi.b	#$FC,obRender(a0)
		move.b	photo_flip(a0),d0
		or.b	d0,obRender(a0)
		jsr	(Sonic_LoadGfx).l
		jsr	(DisplaySprite).l
		jmp	(BuildSprites).l

Art_PhotoMarble:	binclude	"artunc/Photo Marble.bin"
		even
Map_PhotoMarble:	binclude	"tilemaps/Photo Marble.bin"
		even
Pal_PhotoMarble:	binclude	"palette/Photo Marble.bin"
		even
''')
def sub(f,*pairs):
    p=W+'/'+f; s=open(p,encoding='utf-8').read()
    for a,b in pairs: assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
sub('sonic.asm',('GM_Sega:\n','GM_Sega:\n		jmp	(GM_Photo).l				; photo mode takes the place of the Sega screen\n'),('Nem_GHZ_1st:	binclude','		include	"_inc/Photo Mode.asm"\nNem_GHZ_1st:	binclude'))
r=subprocess.run(['lua','build.lua'],cwd=W,capture_output=True,text=True); print((r.stdout+r.stderr)[-1800:])
if not os.path.exists(W+'/s1built.bin'): sys.exit('build failed')
b=open(W+'/s1built.bin','rb').read(); assert len(b)<=1<<20; open(OUT+'/photomode/PhotoMode-Marble.bin','wb').write(b); print('ROM bytes',len(b))
