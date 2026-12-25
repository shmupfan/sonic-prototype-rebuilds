"""Scenery of the 1990 level: Sega's sprite layouts (read from your source) and positions measured from Hidden Palace's animation."""
from sega_tables import SCENERY as PAT
s8=lambda v:v-256 if v>127 else v
def render(name):
    'dict (x,y)->palette index 0-31, relative to the object position'
    from toyshow_data import PX
    o={}
    for y,sz,at,t,x in reversed(PAT[name]):
        w,h=(sz>>2&3)+1,(sz&3)+1; k=t
        for cx in range(w):
            for cy in range(h):
                for py in range(8):
                    for px in range(8):
                        c=PX[k*64+py*8+px]
                        if c: o[(s8(x)+cx*8+px,s8(y)+cy*8+py)]=(at>>5&1)*16+c
                k+=1
    return o
# frames used in the test ROM. Front palms get their trunk continued to the bottom of the screen with Sega's trunk tile (yashi2).
def _palm(k): return PAT['palm']+[(0x28+16*i,1,0,0x3b,0xf8) for i in range(k)]
FRAMES=[PAT['cloud'],PAT['bush'],PAT['rock'],PAT['trunk'],[PAT['post1'][0],(4,0,0x20,0xd5,0)],[(0,0,0x20,0xd5,0),(4,0,0x20,0xd5,0)]]+[_palm(k) for k in (0,1,2,3,4)]
CLOUD,BUSH,ROCK,TRUNK,POSTW,POSTS,PALM=range(7)
# front pieces: x in the front plane (repeats every 1024), y on screen with the camera at 16
FRONT=[(8,'palm',136),(56,'rock',192),(248,'rock',224),(328,'palm',184),(376,'palm',152),(472,'rock',208),(600,'palm',144),(648,'palm',200),(728,'palm',232),(808,'palm',216),(888,'rock',208),(984,'rock',224)]
CLOUDS=[(347,8,5),(457,32,3)]            # x at start, y, total speed seen at camera speed 1 (2 of it is the front plane)
BUSHES=[80,336,592,2384,2896,3152]; TRUNKS=[(x,176) for x in (32,288,544,2336,2592,2848,3104)]+[(x,144) for x in (1568,1648,1824,1904)]; POSTS_W=[1243,2267]; POST_S=[2656]
def ext(y): return max(0,min(4,-(-(224-(y+40))//16)))
