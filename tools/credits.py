"""English credit roll rendered into the original 7350 video picture slots."""
from disc import *
import numpy as np
import json,io
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache
def roll():
    import av,movies
    data=get('/CH04/STUFF.SFD')
    native=Image.new('L',(320,7900))
    stream=b''.join(data[a:b] for a,b,t in movies.spans(data))
    with av.open(io.BytesIO(stream),format='mpegvideo') as container:
        for i,frame in enumerate(container.decode(video=0)):
            if i%405==0:native.paste(frame.to_image().convert('L'),(0,i*16//15))
    centers=json.loads((work/'ui/credit-rows.json').read_text())
    lines=(work/'translation/en/credits.txt').read_text('utf8').splitlines()
    assert len(centers)==len(lines)==172
    page=Image.new('L',(640,8352))
    # Carry the star field at the head of the original roll into the fade.
    page.paste(native.crop((0,0,320,600)).resize((640,600)),(0,0))
    draw=ImageDraw.Draw(page)
    def put(x,w,text,size,color):
        if not text:return
        face=ImageFont.truetype('ARIALNB.TTF',size)
        while face.getlength(text)>w:
            size-=1
            face=ImageFont.truetype('ARIALNB.TTF',size)
        assert size>=16,text
        draw.text((x,y),text,font=face,anchor='mm',fill=color)
    for i,(line,center) in enumerate(zip(lines,centers)):
        y=center
        def nameplate(left):
            cut=native.crop((left,center-13,309,center+13)).point(lambda p:p if p>65 else 0)
            cut=cut.crop(cut.getbbox())
            w=min(146,cut.width*2)
            page.paste(cut.resize((w,cut.height)),(534-w//2,y-cut.height//2))
        if line.startswith('#'):
            put(320,550,line[1:],27,215)
        elif '|' in line:
            role,person=line.split('|')
            if i in range(59,65) or i>=170:
                put(172,272,role,25,186)
                put(461,277,person,27,238)
            else:
                put(137,214,role,24,190)
                put(354,203,person,25,238)
                nameplate(178)
        else:
            if i<12:
                put(260,308,line,27,238)
                nameplate(100)
            else:put(320,550,line,27,238)
    assert y<7660,y
    print('Last credit',y)
    from PIL import ImageFilter
    return np.asarray(page.resize((320,page.height),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.5)))

def picture(i,frame):
    import av
    arr=np.full((720,320),128,np.uint8)
    y=(i*16+7)//15
    arr[:480]=roll()[y:y+480]
    out=av.VideoFrame.from_ndarray(arr,format='yuv420p')
    out.pict_type=frame.pict_type
    return out
