"""The CH01 name grid shares a row-major lookup with its highlighted glyph tiles."""
import json,struct,hashlib
from disc import get,work

TABLE=0xe0aac
UV=0xe0794
def grid():
    keys=json.loads((work/'translation/en/keyboard.json').read_text('utf8'))
    assert len(keys)==6 and all(len(s)==15 for s in keys)
    return ''.join(keys)

def patch(b):
    import font
    assert hashlib.sha256(b[TABLE:TABLE+360]).hexdigest()=='e4dd3119aebb29b3c20fac30767fb80f2d5ed45686fac6bc154ac542cb8136a3'
    for i,c in enumerate(grid()):
        offset=TABLE+4*i
        old=struct.unpack_from('<I',b,offset)[0]
        assert (old==0x8140)==(c==' '),i
        if c!=' ':struct.pack_into('<I',b,offset,0x8500+font.code(c))

def draw(name,words,a,boxes):
    import numpy as np
    from interface import glyphs
    from PIL import Image,ImageFilter
    def text(s,x,y,w,h,sz,back=0,gold=False,active=False):
        box=a[y:y+h,x:x+w]
        assert box.shape==(h,w)
        box[:]=back
        mask=np.zeros((h,w),dtype=np.uint8)
        if s.strip():
            ink=glyphs(s,w-4,h-4,sz,'arialbd.ttf')
            dh,dw=ink.shape
            top,left=(h-dh)//2,(w-dw)//2
            mask[top:top+dh,left:left+dw]=ink
            edge=np.asarray(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))
            box[edge>40]=0xfb50 if gold else 0xf136
            box[mask>76]=(0xffe5 if gold else (0xf9ef if active else 0xffff))
        boxes.append(dict(text=s,x=x,y=y,w=w,h=h))
    if name=='CH01/NNC':
        text(words[0],28,30,266,32,23,a[30:62,24:25].copy())
        text(words[1],54,64,60,32,21,a[64:96,32:33].copy())
        text(words[2],186,64,88,32,21,a[64:96,32:33].copy())
        text(words[3],30,156,355,37,23,a[156:193,27:28].copy())
        text(words[1],0,224,64,32,21,gold=True)
        text(words[2],64,224,96,32,21,gold=True)
        return
    gold=name.endswith('1')
    b=get('/1ST_READ.BIN')
    for i,s in enumerate(grid()):
        row,col=divmod(i,15)
        x,y=struct.unpack_from('<II',b,UV+8*i)
        text(s if s!=' ' else ('_' if gold else ' '),x,y,32,32,25,gold=gold,active=True)
        if not gold:
            text(s,64+col*32+16*(col//5),236+row*32,32,32,25,0xd000,active=True)
    for i,s in enumerate(words[:3]):
        w=128 if i==2 else 96
        text(s,640,384+i*32,w,32,22,gold=gold,active=True)
        if not gold:
            y=100+i*32
            text(s,440,y,w,32,22,np.tile(a[y:y+32,400:440],(1,4))[:,:w],active=True)
    if not gold:
        text(words[3],56,47,494,34,23,np.tile(a[47:81,55:66],(1,45))[:,:494].copy())
