"""Read-only visual inventory. Emit silent local previews and source addresses."""
from disc import *
import hashlib,io,json,re,subprocess,sys
from PIL import Image,ImageDraw
import pvr
out=work/'source'/'audit'
def entries(data):
    assert data.startswith(b'GOUHEAD')
    count=struct.unpack_from('<I',data,12)[0]
    for i in range(1,count+1):
        name,off,span,size=struct.unpack_from('<16sIII',data,i*32)
        if size:
            assert size<=span and off+size<=len(data)
            yield name.split(b'\0')[0].decode('cp932'),off,data[off:off+size]
def textures():
    for k in files:
        if k.endswith(('.PVR','.TGA')):yield k,0,get(k)
    for k in ('/WEAPON.CAT','/LADER.CAT'):
        for name,pos,data in entries(get(k)):yield k+'/'+name,pos,data
    for name,pos,data in entries(get('/GOU.GGG')):
        for m in re.finditer(b'PVRT',data):
            start=m.start()
            fmt,kind,w,h=struct.unpack_from('<BB2xHH',data,start+8)
            size=2*w*h
            if kind==2:size=(w*h*4//3+3)*2
            yield '/GOU.GGG/'+name+'#'+str(start),pos+start,bytes(16)+data[start:start+16+size]
def preview(data):
    if data[16:20]!=b'PVRT':return Image.open(io.BytesIO(data)).convert('RGBA')
    fmt,kind,w,h=struct.unpack_from('<BB2xHH',data,24)
    if kind==2:
        data=data[:25]+b'\x01'+data[26:32]+data[-2*w*h:]
    return pvr.rgba(data)
def catalog():
    records={}
    ids={}
    sheet=None
    for name,pos,data in textures():
        digest=hashlib.sha256(data[16:] if data[16:20]==b'PVRT' else data).hexdigest()
        if digest not in ids:
            n=len(ids)
            ids[digest]=n
            if n%60==0:
                sheet=Image.new('RGB',(1200,648),'#393445')
                draw=ImageDraw.Draw(sheet)
            try:im=preview(data)
            except Exception:
                print(name,pos,len(data))
                raise
            im.thumbnail((118,90))
            x=n%10*120
            y=n%60//10*108
            sheet.paste(im,(x,y),im)
            draw.text((x,y+90),str(n)+' '+name.rsplit('/',1)[-1][:12],fill='white')
            if n%60==59:sheet.save(out/f'tex{n//60:03}.png')
        records[name]=[pos,ids[digest]]
    sheet.save(out/f'tex{n//60:03}.png')
    print(len(records),len(ids))
    (out/'textures.json').write_text(json.dumps(records,indent=1))
def movies():
    info={}
    for name in files:
        if not name.endswith('.SFD'):continue
        data=get(name)
        frames=data.count(b'\0\0\1\0')
        step=max(1,frames//19)
        path=out/(name.split('/')[-1]+'.png')
        subprocess.run(['ffmpeg','-loglevel','error','-i','pipe:0','-an','-vf',
            f'select=not(mod(n\\,{step})),scale=192:144,tile=5x4','-frames:v','1','-y',str(path)],input=data,check=True)
        assert path.exists()
        info[name]=dict(picture_headers=frames,step=step,preview=path.name)
    (out/'movies.json').write_text(json.dumps(info,indent=1))
def cuts(paths):
    """Index silent samples at most 30 frames apart and at larger visual changes."""
    from movies import av
    import numpy as np
    index=[]
    for name in paths:
        previous=None
        with av.open(io.BytesIO(get(name)),format='mpeg') as movie:
            for frame_id,frame in enumerate(movie.decode(video=0)):
                assert not frame.is_corrupt,(name,frame_id)
                if frame_id%5:continue
                small=frame.to_ndarray(format='gray')[::6,::6].astype('int16')
                if previous is not None and frame_id-last<30 and abs(small-previous).mean()<30:
                    continue
                previous,last=small,frame_id
                number=len(index)
                cell=number%120
                if not cell:sheet=Image.new('RGB',(1200,1080))
                sheet.paste(frame.to_image().resize((120,90)),(cell%10*120,cell//10*90))
                index.append([name,frame_id])
                if cell==119:sheet.save(out/f'cuts{number//120}.png')
        print(name,frame_id+1,len(index),flush=True)
    if index and len(index)%120:sheet.save(out/f'cuts{number//120}.png')
    (out/'cuts.json').write_text(json.dumps(index),'utf8')

if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    if '--textures' in sys.argv:catalog()
    if '--movies' in sys.argv:movies()
    if '--cuts' in sys.argv:
        names=sys.argv[sys.argv.index('--cuts')+1:]
        cuts(names or [k for k in files if k.endswith('.SFD')])
