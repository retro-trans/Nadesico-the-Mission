"""Localize MPEG-1 captions in place. Keep every pack header and audio packet."""
from disc import *
import io,sys,json,re
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(work/'deps'))
import av
from fractions import Fraction
def spans(data):
 for i in range(0,len(data),2048):
  if data[i+12:i+16]!=b'\x00\x00\x01\xe0':continue
  end=i+18+int.from_bytes(data[i+16:i+18],'big')
  assert end<=i+2048
  pos=i+18
  while data[pos]==255:pos+=1
  if data[pos]&192==64:pos+=2
  flag=data[pos]>>4
  assert flag in (0,2,3)
  yield pos+{0:1,2:5,3:10}[flag],end,flag

def frames(v):
    return [m.start() for m in re.finditer(b'\0\0\1\0',v)]

@lru_cache(maxsize=256)
def lettering(caption,w,h):
    im=Image.new('RGB',(w,h),(4,9,23))
    draw=ImageDraw.Draw(im)
    size=h-5
    while size>=9:
        face=ImageFont.truetype('ARIALNB.TTF',size)
        l,t,r,b=face.getbbox(caption)
        if r-l<=w-6:break
        size-=1
    assert size>=9,(size,caption)
    draw.text(((w-r-l)//2,(h-b-t)//2),caption,font=face,fill='white')
    return im

def overlay(f,rows):
    import numpy as np
    im=f.to_image()
    for start,end,x,y,w,h,caption in rows:
        if f.height==480:
            label=lettering(caption,w,h//2).resize((w,h),Image.Resampling.LANCZOS)
        else:
            label=lettering(caption,w,h)
        im.paste(label,(x,y))
    # Avoid changing black levels in untouched areas of full-range Sofdec movies.
    planes=f.to_ndarray(format='yuv420p').copy()
    changed=av.VideoFrame.from_image(im).to_ndarray(format='yuv420p')
    for start,end,x,y,w,h,caption in rows:
        planes[y:y+h,x:x+w]=changed[y:y+h,x:x+w]
        for a,b in zip(np.split(planes[f.height:].reshape(-1,f.width//2),2),
                       np.split(changed[f.height:].reshape(-1,f.width//2),2)):
            a[y//2:(y+h+1)//2,x//2:(x+w+1)//2]=b[y//2:(y+h+1)//2,x//2:(x+w+1)//2]
    new=av.VideoFrame.from_ndarray(planes,format='yuv420p')
    new.pict_type=f.pict_type
    return new

def encodevideo(v,q,rows,levels=None):
 src=av.open(io.BytesIO(v),format='mpegvideo')
 st=src.streams.video[0]
 c=av.CodecContext.create('mpeg1video','w')
 c.width=st.width;c.height=st.height;c.time_base=Fraction(1,30);c.framerate=Fraction(30,1);c.pix_fmt='yuv420p'
 c.max_b_frames=2;c.gop_size=100;c.qmin=q;c.qmax=q
 c.options={'sc_threshold':'1000000000'}
 c.open()
 for i,frame in enumerate(src.decode(video=0)):
  if rows is None:
   import credits
   frame=credits.picture(i,frame)
  else:
   active=[row for row in rows if row[0]<=i<row[1]]
   if active:frame=overlay(frame,active)
  if levels is not None:c.qmin=c.qmax=levels.get(i-2,q)
  frame.pts=i;frame.time_base=c.time_base
  for pkt in c.encode(frame):yield bytes(pkt)
 for pkt in c.encode(None):yield bytes(pkt)

def replace_video(v,rows,q,levels=None,issues=None):
    # Encoded pictures have the same type, temporal reference and byte address.
    # Leave the sequence dimensions, rate, VBV size and GOP timecodes in place.
    starts=frames(v)
    stop=v.rindex(b'\0\0\1\xb7')
    result=bytearray(v)
    assert v[:4]==b'\0\0\1\xb3' and starts[0]==84 and v[11]&3==1
    result[11]&=0xfc  # encoder uses the standard quantization matrices
    result[12:76]=bytes(64)
    for i,pkt in enumerate(encodevideo(v,q,rows,levels)):
        pos=starts[i]
        end=starts[i+1] if i+1<len(starts) else stop
        if v[end-8:end-4]==b'\0\0\1\xb8':end-=8
        (prefix,)=frames(pkt)
        raw=bytearray(pkt[prefix:])
        assert (v[pos+5]&56)==(raw[5]&56),(i,pos)
        # The encoder emits new GOP headers at mid-group cuts. Keep the source clock.
        raw[4]=v[pos+4]
        raw[5]=(raw[5]&63)|(v[pos+5]&192)
        if len(starts)==1562 and i in (490,491):
            # AN_05 black hold. Original B pictures only reference adjacent black frames.
            assert end-pos==37 and (v[pos+5]&56)==24
            continue
        if len(starts)==2703 and i in (490,1264,2676):
            # These three solid black I pictures contain only DC coefficients.
            assert end-pos==2265 and (v[pos+5]&56)==8
            continue
        if len(starts)==2703 and end-pos==41:
            # The original black frames use compact skipped macroblocks.
            assert i in (1265,1267) or 2678<=i<=2683
            continue
        if len(starts)==960 and i>=900 and starts[903]-starts[902]==28:
            # AN_13 ends with solid black. Preserve the original hold, including two 28-byte pictures.
            continue
        if len(raw)>end-pos:
            if issues is None:raise OverflowError((i,len(raw),end-pos))
            issues[i]=len(raw)/(end-pos)
            continue
        result[pos:end]=raw.ljust(end-pos,b'\0')
    assert i+1==len(starts) and frames(result)==starts
    return result

def cache_key(v,levels,rows):
    import hashlib
    h=hashlib.sha256(v)
    h.update(Path(__file__).read_bytes())
    h.update(json.dumps([rows,levels,av.__version__],sort_keys=True).encode())
    h.update(Path(ImageFont.truetype('ARIALNB.TTF',20).path).read_bytes())
    return h.hexdigest()

def patch(name,rows):
    data=get(name)
    parts=list(spans(data))
    v=b''.join(data[a:b] for a,b,t in parts)
    if '/AN_' in name or name=='/OPENING.SFD' or (work/'translation/en'/(Path(name).stem+'.levels.json')).exists():
        import hashlib
        stem=Path(name).stem
        path=work/'translation/en'/(stem+'.levels.json')
        levels={int(k):n for k,n in json.loads(path.read_text()).items()}
        cached=work/'source'/(stem+'.m1v')
        proof=cached.with_suffix('.proof')
        key=cache_key(v,levels,rows)
        if cached.exists() and proof.exists() and proof.read_text()==key+' '+hashlib.sha256(cached.read_bytes()).hexdigest():
            stream=cached.read_bytes()
        else:
            stream=replace_video(v,rows,5,levels)
        q='adaptive'
    else:
        q=10 if rows is None else 3
        stream=replace_video(v,rows,q)
    out=bytearray(data)
    pos=0
    for a,b,t in parts:
        out[a:b]=stream[pos:pos+b-a]
        pos+=b-a
    assert len(out)==len(data) and pos==len(stream)
    print(name,q,len(frames(v)),flush=True)
    return out
def labels():
    d={}
    for source in ('movies','cutscenes'):
        d.update(json.loads((work/'translation/en'/(source+'.json')).read_text('utf8')))
    d['CH04/STUFF']=None
    from subtitles import add_speech
    return add_speech(d)
def resources():
    d=labels()
    return {'/'+n+'.SFD':patch('/'+n+'.SFD',rows) for n,rows in d.items()}
if __name__=='__main__':
    for n,b in resources().items():
        if '--preview' in sys.argv:
            rows=labels()[n[1:-4]] or [[i,i] for i in (1040,2250,3580,4960,5930,6820)]
            src=av.open(io.BytesIO(b),format='mpeg')
            for i,f in enumerate(src.decode(video=0)):
                for j,row in enumerate(rows):
                    if i==(row[0]+row[1])//2:f.to_image().save(work/'source'/(Path(n).stem+str(j)+'-en.png'))
            print(i+1)

