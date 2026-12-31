"""Render English menu labels directly into the game's ARGB1555 glyph tiles."""
from pvr import *
from PIL import ImageFont, ImageFilter
import json
def color(r,g,b):return 0x8000|((r>>3)<<10)|((g>>3)<<5)|(b>>3)
def glyphs(s,w,h,size,face):
    f=ImageFont.truetype(face,size)
    box=f.getbbox(s)
    mask=f.getmask(s,mode='L')
    ink=np.array(mask,dtype='uint8').reshape(mask.size[::-1])
    y,x=np.where(ink>20)
    ink=ink[min(y):max(y)+1,min(x):max(x)+1]
    if ink.shape[1]>w or ink.shape[0]>h:
        ink=np.array(Image.fromarray(ink).resize((min(w,ink.shape[1]),min(h,ink.shape[0])),Image.Resampling.LANCZOS))
    return ink

def banner(data,name,a,text):
    """Rasterize a combat caption in the original ARGB4444 tile."""
    styles={
        'BUKI11':(30,12,114,54,0xfff,0xfff,0xd13),
        'SSM':(12,12,330,85,0xfff,0xfc0,0xb50),
        'SEM':(13,12,332,85,0xfff,0xf58,0xd02),
        'SKM':(14,13,332,85,0xfff,0xacf,0x36d),
        'BFM':(14,21,479,81,0xfff,0x68f,0x12b),
        'HPM':(2,0,137,39,0xcff,0x6af,0x22d),
        'RENKEION':(13,24,257,74,0xfff,0xaff,0x269),
        'RENKEIOFF':(14,25,260,72,0xfff,0xaff,0x269)
    }
    if name.startswith('SKILL'):style=(6,10,312,78,0xfff,0xfe3,0x740)
    elif name.startswith('RENKEI') and name[-1].isdigit():style=(8,10,304,76,0xfff,0xaff,0x269)
    else:style=styles[name]
    x,y,w,h,top,bottom,edge=style
    a[:]=0
    r=2 if name=='HPM' else 4
    ink=glyphs(text,w-2*r,h-2*r,int(h*.85),'ARIALNB.TTF')
    dh,dw=ink.shape
    mask=np.zeros((h,w),dtype=np.uint8)
    i,j=(h-dh)//2,(w-dw)//2
    mask[i:i+dh,j:j+dw]=ink
    tile=a[y:y+h,x:x+w]
    for radius,tint in ((r,0x001),(r-1,edge),(0,top)):
        coverage=np.asarray(Image.fromarray(mask).filter(ImageFilter.MaxFilter(radius*2+1))) if radius else mask
        alpha=coverage.astype(np.uint16)*15//255
        pixel=(alpha<<12)|tint
        if not radius:
            ramp=np.linspace(0,1,h)[:,None]
            rgb=sum(np.rint(((top>>q)&15)*(1-ramp)+((bottom>>q)&15)*ramp).astype(np.uint16)<<q for q in [0,4,8])
            pixel=0xf000|rgb
        np.copyto(tile,pixel,where=alpha>(1 if radius else 7))
    return pack(data,a),[dict(text=text,x=x,y=y,w=w,h=h)]

def captions(data,name,a,words):
    boxes=[]
    def put(text,x,y,w,h,sz,fg=0xffff,bg=0,outline=0):
        tile=a[y:y+h,x:x+w]
        tile[:]=bg
        ink=glyphs(text,w-4,h-4,sz,'ARIALNB.TTF')
        dh,dw=ink.shape
        i,j=(h-dh)//2,(w-dw)//2
        mask=np.zeros((h,w),dtype=np.uint8)
        mask[i:i+dh,j:j+dw]=ink
        if outline:
            tile[np.asarray(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>65]=0xf111
        else:tile[1:,1:][mask[:-1,:-1]>80]=0xf000
        tile[mask>85]=fg
        boxes.append(dict(text=text,x=x,y=y,w=w,h=h))
    if name=='KC':
        for i,text in enumerate(words):
            for x in (0,152):
                put(text,x,19*i,152,19,17,0xffff,a[19*i:19*i+19,x:x+1].copy())
    elif name in ('PS','KHS'):
        for text,x,y,w,h,size,fg,bg in words:
            put(text,x,y,w,h,size,fg,bg)
    elif name=='SK':
        for s,y in zip(words,[16,56,91,126,161,211]):
            put(s,11,y,259 if y==16 else 170,30,25 if y==16 else 22,0xffff,0xe114)
    elif name=='SS':
        for s,(x,y,w,h,sample) in zip(words,[(12,6,111,23,10),(17,32,155,23,15),(192,32,49,23,190),
                (254,32,53,23,248),(317,32,73,23,313),(84,103,115,23,82),(12,134,112,23,11),(160,134,113,23,158)]):
            put(s,x,y,w,h,18,0xffff,a[y:y+h,sample:sample+1].copy())
    elif name=='ZM':
        put(words[0],32,0,209,32,30,0xf5fb,0x0f0f,2)
    elif len(words)==2:
        put(words[0],5,29,260,35,32,outline=2)
        put(words[1],48,64,242,37,33,outline=2)
    else:
        y,x=np.where(a>>12)
        left,top=int(x.min()),int(y.min())
        put(words[0],left,top,max(int(x.max())+1-left,275),int(y.max())+1-top,42,outline=2)
    return pack(data,a),boxes

def source_tile(name):
    if name=='BUKI11':
        from audit import entries
        return next(b for n,pos,b in entries(get('/WEAPON.CAT')) if n=='BUKI11.PVR')
    return get('/'+name+'.PVR')

def render(name,words):
    data=source_tile(name)
    fmt,kind,a=unpack(data)
    assert pack(data,a)==data
    if name.startswith('CH01/NN'):
        import keyboard
        assert fmt==2
        boxes=[]
        keyboard.draw(name,words,a,boxes)
        return pack(data,a),boxes
    if name=='SL':
        assert fmt==2
        boxes=[]
        def vmulabel(s,x,y,w,h,active):
            box=a[y:y+h,x:x+w]
            box[:]=0xf000 if y>300 else a[y:y+h,x-1:x].copy()
            ink=glyphs(s,w-2,h-2,17,'arialbd.ttf')
            dy,dx=ink.shape
            top,left=(h-dy)//2,(w-dx)//2
            box[top:top+dy,left:left+dx][ink>80]=0xffff if active else 0xf9cf
            boxes.append(dict(text=s,x=x,y=y,w=w,h=h))
        for c in (0,1):
            for i in range(4):vmulabel(words[i],11+96*i,46+32*c,74,20,c)
            for i in range(2):vmulabel(words[i+4],7+136*i,110+32*c,123,20,c)
            vmulabel(words[6+c],180,382+c*24,304,24,True)
        return pack(data,a),boxes
    if fmt==2 and (name in ('SK','SS','ZM','KC','PS','KHS') or name.startswith('T') and name[1:].isdigit()):
        return captions(data,name,a,words)
    if fmt==2:return banner(data,name,a,words[0])
    assert fmt==0
    boxes=[]
    def label(s,x,y,w,h,sz,fg,bg=None,face='arialbd.ttf',shadow=True,right_pad=0):
        box=a[y:y+h,x:x+w]
        assert box.shape==(h,w)
        if bg is None:
            for row in box:row[:]=collections.Counter(row).most_common(1)[0][0]
        elif isinstance(bg,int):box[:]=bg
        else:box[:]=bg
        if not s.strip():
            boxes.append(dict(text=s,x=x,y=y,w=w,h=h))
            return
        ink=glyphs(s,w-right_pad-2,h-2,sz,face)
        dh,dw=ink.shape
        i=(h-dh)//2
        j=(w-right_pad-dw)//2
        if shadow:box[i+1:i+dh+1,j+1:j+dw+1][ink>50]=0x8000
        tile=box[i:i+dh,j:j+dw]
        m=ink.astype(np.uint32)
        pix=np.full(ink.shape,0x8000,dtype='uint16')
        for shift in (10,5,0):
            v=(((fg>>shift)&31)*m+((tile>>shift)&31)*(255-m)+127)//255
            pix|=(v<<shift).astype('uint16')
        tile[m>45]=pix[m>45]
        boxes.append(dict(text=s,x=x,y=y,w=w,h=h))
    colors=[0xffff,color(130,10,0),color(226,226,226)]
    if name.endswith('/BG12L'):
        label(words[0],163,90,316,51,41,color(170,202,203),a[90:141,157:158].copy())
        for s,x,w in [(words[1],105,112),(words[2],440,71)]:
            texture=np.tile(a[193:204,x:x+w],(6,1))[:56]
            label(s,x,203,w,56,31,color(208,222,239),texture,'ARIALNB.TTF',False)
    if name.endswith('/BG14L'):
        for i,s in enumerate(words):
            label(s,311,146+24*i,48,24,16,color(255,220,226),color(137,40,65),'ARIALNB.TTF',False)
    if name.endswith('/BG18BL'):
        # The door also exists without the note. Restore the paint around the new lettering.
        region=a[86:231,315:409]
        region[:]=unpack(get('/CH02/BG18L.PVR'))[2][86:231,315:409]
        y,x=np.indices(region.shape)
        u=np.rint(.956*(x-47)-.293*(y-72)).astype(int)+26
        v=np.rint(+.293*(x-47)+.956*(y-72)).astype(int)+65
        paper=np.full((130,53),color(248,252,249),dtype=np.uint16)
        for i,s in enumerate(words):
            ink=glyphs(s,47,32,27,'ARIALNB.TTF')
            h,w=ink.shape
            top=30+i*38
            paper[top:top+h,(53-w)//2:(53-w)//2+w][ink>90]=0x8000
        visible=(u>=0)&(u<53)&(v>=0)&(v<130)
        region[visible]=paper[v[visible],u[visible]]
        boxes.append(dict(text=' '.join(words),x=315,y=86,w=94,h=145))
    if isinstance(words[0],list) and len(words[0])==8 and isinstance(words[0][1],int):
        for row in words:
            label(*row,face='ARIALNB.TTF',shadow=row[6]!=0x8000)
        return pack(data,a),boxes
    if name=='ZK':label(words[0],6,3,126,18,15,0xffff,0x8000)
    if name=='SE':
        label(words[0],14,5,48,19,16,0xffff,0x8000)
        label(words[1],0,34,56,19,16,0xffff,0x8000)
    if name=='TOBEL':
        for s,y in zip(words,[145,215]):
            a[y:y+50,100:130]=0x8000
            label(s,130,y,380,50,36,0xffff,0x8000)
            boxes[-1].update(x=100,w=410)
    if name=='TOBER':
        a[215:265,:32]=0x8000
        boxes.append(dict(text=' ',x=0,y=215,w=32,h=50))
    if name.endswith('/EDW08'):
        label(words[0],0,18,200,64,50,0xffe0,a[18:82,:1].copy(),'ARIALNB.TTF')
    if name=='CH01/EDW40':
        for s,y,h,sz,fg,outline in [(words[0],35,67,40,0xffef,0xd002),(words[1],126,80,55,0xffff,0x9018)]:
            box=a[y:y+h,:320]
            box[:]=a[y:y+h,:1].copy()
            ink=glyphs(s,304,h-8,sz,'arialbd.ttf')
            dy,dx=ink.shape
            mask=np.zeros((h,320),dtype=np.uint8)
            i,j=(h-dy)//2,(320-dx)//2
            mask[i:i+dy,j:j+dx]=ink
            box[np.asarray(Image.fromarray(mask).filter(ImageFilter.MaxFilter(7)))>50]=outline
            box[mask>100]=fg
            boxes.append(dict(text=s,x=0,y=y,w=320,h=h))
    if name in ('BB','BC','BBG'):
        label(words[0],304,3,109,27,23,0xffff,a[3:30,302:303].copy())
        if name=='BBG':
            label(words[1],327,198,84,22,20,0xffff,a[198:220,315:316].copy())
        else:
            # The dynamic duration starts at screen x=476 (texture x=288).
            # Clear the original width but stop the ink before that sprite.
            label(words[1],210,186,83,21,16,0xaf7c,a[186:207,303:304].copy(),
                  face='ARIALNB.TTF',right_pad=9)
    if name=='BBC':
        for i,s in enumerate(words[:5]):
            label(s,3,24*i+2,109,20,16,0xffff,a[24*i+2:24*i+22,6:7].copy())
        for s,(x,y,w) in zip(words[5:12],[(186,22,44),(179,44,52),(176,66,60),(351,0,64),(327,22,111),(320,44,125),(295,66,176)],strict=True):
            label(s,x,y+1,w,20,16,0xffff,0x80e4,shadow=False)
        label(words[12],278,106,109,20,17,0xfee3,a[106:126,279:280].copy())
    if name=='BI':
        for i,(s,w) in enumerate(zip(words,[32,32,48,64,64,112,144,208],strict=True)):
            for x in [0,w]:
                y=i*16 if i<6 else 96+32*(i-6)+16*(x>0)
                if i>=6:x=0
                label(s,x,y,w,16,15,0x8000,a[y:y+16,x:x+1].copy(),shadow=False)
    if name in ('KH','KK','SG'):
        for i,s in enumerate(words):
            label(s,9,5+27*i,110,27,21,0xffe0 if name!='SG' else 0xffff,0x9400 if name!='SG' else 0xb000)
    if name in ('PGK','PGT'):
        label(words[0],14,14,62,24,15,0xffe0,0x8008 if name=='PGK' else 0xb000)
    if name=='RD':
        label(words[0],10,5,81,18,15,0xaffe,0x8008)
    if name=='TITLE':
        for c in range(2):
            for i,s in enumerate(words):
                label(s,0,32+32*i+96*c,[128,184,128][i],32,24,[color(144,182,255),color(255,226,62)][c],0,'arialbi.ttf')
    if name in ('SC','STC2','SCZ','CY1'):
        for i,s in enumerate(words):
            if s is None:continue
            for c,fg in enumerate(colors):
                if name=='SC':
                    x,y=88*c+15,44*i+8
                    label(s,x,y,58,26,20,fg,a[y:y+26,x:x+1].copy(),'ARIALNB.TTF',c!=1)
                if name=='SCZ':
                    label(s,88*c+15,44*i+8,58,26,19,0x8000,int(a[44*i+14,88*c+16]),'ARIALNB.TTF',False)
                if name=='STC2':
                    x,y=64*c+10,44*i+12
                    label(s,x,y,44,22,17,fg,a[y:y+22,x:x+1].copy(),'ARIALNB.TTF',c!=1)
                if name=='CY1':
                    if i==7 and c==2:continue
                    x,y=48*c,20*i
                    label(s,x,y,48,20,17,fg,a[y:y+20,x:x+1].copy() if i!=7 else 0,'ARIALNB.TTF',c!=1)
    if name=='KS':
        for i,(x,y,w,h) in enumerate([(12,5,100,18),(10,176,64,17),(10,203,68,16),(10,227,68,16)]):
            label(words[i],x,y,w,h,15,0xffff,0x800d,'arialbd.ttf')
            if i>=2:label(words[i],x+96,y,w,h,15,0x9000,color(255,205,30),shadow=False)
    if name=='OP':
        label('Options',20,3,114,20,18,0xffff)
        for c in range(2):
            for col,lines in enumerate(words):
                for i,s in enumerate(lines):
                    x,y=[4,182,322][col],31+28*i+196*c
                    ref=[130,178,318][col]
                    back=a[y:y+20,ref:ref+1].copy()
                    if not col and i==0:back=a[y+28:y+48,ref:ref+1].copy()
                    label(s,x,y,[133,87,87][col],20,17,0xffff if c else (0xbfef if not col else 0xd2df),back)
    return pack(data,a),boxes

def resources():
    labels=json.loads((work/'translation/en/interface.json').read_text('utf-8-sig'))
    events=json.loads((work/'translation/en/events.json').read_text('utf8'))
    assert not labels.keys() & events.keys()
    labels.update(events)
    return {name:render(name,words) for name,words in labels.items()}

def disc_changes():
    from audit import entries
    tiles=resources()
    weapon=tiles.pop('BUKI11')[0]
    cat=bytearray(get('/WEAPON.CAT'))
    pos,old=next((p,b) for n,p,b in entries(cat) if n=='BUKI11.PVR')
    assert len(weapon)==len(old)
    cat[pos:pos+len(old)]=weapon
    return {'/WEAPON.CAT':cat,**{'/'+n+'.PVR':v[0] for n,v in tiles.items()}}
if __name__=='__main__':
    import sys
    previews=resources()
    for name,(data,boxes) in previews.items():
        print(name,len(boxes),boxes[0])
        if '--write' in sys.argv:rgba(data).save(work/'source'/(name.replace('/','_')+'-en.png'))
    if '--write' in sys.argv:
        (work/'ui/tiles.json').write_text(json.dumps({n:v[1] for n,v in previews.items()},indent=1),'utf8')
