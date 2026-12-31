from script import *
import executable,font,zipfile,tempfile,shutil
sys.path.insert(0,str(work/'deps'))
import pyxdelta
version='0.8.0'
out=work/'output'
def english(s):
    data=bytearray()
    for v in re.split(r'(\{[^}]+\})',s):
        if re.fullmatch(r'\{[^}]+\}',v): data.extend(encode(v))
        else:
            for c in v:data.extend((0x85,font.code(c)))
    return data
def allocate(pool_size,limit,items):
    """Pack translated strings into the tail, reclaiming only translated spans if needed."""
    spans=[]
    if sum(len(raw) for off,size,raw,k in items)>limit-pool_size:
        for off,size,_,_ in sorted(items):
            if spans and spans[-1][1]==off:spans[-1][1]+=size
            else:spans.append([off,off+size])
    spans.append([pool_size,limit])
    for off,size,raw,k in sorted(items,key=lambda it:(-len(it[2]),it[0])):
        fits=[(end-beg,i) for i,(beg,end) in enumerate(spans)
              if end-beg>=len(raw)+(beg==off)]
        if not fits:raise ValueError(f'{k} needs {len(raw)}, largest gap {max(y-x for x,y in spans)}')
        _,idx=min(fits)
        pos=spans[idx][0]
        if pos==off:pos+=1
        spans[idx][0]=pos+len(raw)
        yield k,pos,raw

def scripts(trans):
    rows=extract(source)
    new=bytearray(source)
    widths=font.font(24)[0]
    overflow=[]
    blocks=collections.defaultdict(list)
    for k,v in trans.items():
        r=rows[k]
        assert r['sha']==v['sha'],k
        tokens=lambda s:re.findall(r'\{[^}]+\}',s)
        assert tokens(r['jp'])==tokens(v['en']),k
        j=int(k[:3])*SIZE
        raw=english(v['en'])+b'\0'
        op=r['refs'][0][1]
        if op=='10A3':assert len(raw)<=64,k
        for line in re.split(r'\{br\d+\}',v['en']):
            width=sum(widths[font.code(x)-64] for x in re.sub(r'\{[^}]+\}','',line))
            width+=sum({'{sigma}':144,'{name}':120,'{star}':240}.get(tok,24 if tok.startswith('{98') else 0) for tok in tokens(line))
            limit={'10A3':164,'2013':405}.get(op,456)
            if width>limit:overflow.append(f'wide {k} {width}/{limit} {line}')
        blocks[j].append((int(k[4:],16),len(encode(r['jp']))+1,raw,k))
    if overflow:raise ValueError('\n'.join(overflow))
    for j,items in blocks.items():
        a,c=struct.unpack_from('<HH',source,j)
        start=j+6+a
        end=c
        for k,pos,raw in allocate(c,SIZE-a-8,items):
            new[start+pos:start+pos+len(raw)]=raw
            end=max(end,pos+len(raw))
            for p,op,i,args in rows[k]['refs']:
                assert struct.unpack_from('<H',new,j+p)[0]==int(k[4:],16)
                struct.pack_into('<H',new,j+p,pos)
        struct.pack_into('<H',new,j+2,end)
        new[start+end:start+end+2]=b'\xff\xff'
    for j in range(0,len(new),SIZE):list(commands(new[j:j+SIZE]))
    return new
def verify(data,trans):
    rows=extract(source)
    assert len(data)==len(source)
    # Reconstruct exactly the permitted changes from the observed references.
    expected_image=bytearray(source)
    for j in range(0,len(source),SIZE):
        a,c=struct.unpack_from('<HH',data,j)
        old_a,old_c=struct.unpack_from('<HH',source,j)
        assert a==old_a and c>=old_c and a+c+8<=SIZE
        struct.pack_into('<H',expected_image,j+2,c)
        if c>old_c:
            expected_image[j+a+6+old_c:j+a+8+old_c]=b'\0\0'
            expected_image[j+a+6+c:j+a+8+c]=b'\xff\xff'
        list(commands(data[j:j+SIZE]))
    for k,r in rows.items():
        j=int(k[:3])*SIZE
        a,c=struct.unpack_from('<HH',data,j)
        t=data[j+6+a:j+6+a+c]
        expected=english(trans[k]['en']) if k in trans else encode(r['jp'])
        assert r['refs']
        for p,*_ in r['refs']:
            off=struct.unpack_from('<H',data,j+p)[0]
            assert off<c and t[off:off+len(expected)+1]==expected+b'\0',k
            if k in trans:
                assert off!=int(k[4:],16),k
                struct.pack_into('<H',expected_image,j+p,off)
                start=j+6+a+off
                expected_image[start:start+len(expected)+1]=expected+b'\0'
            else:assert off==int(k[4:],16),k
    assert expected_image==data,'Unexpected script modifications'
def portable_delta(data):
    # pyxdelta stores absolute filenames in the optional VCDIFF application header.
    assert data[:5]==b'\xd6\xc3\xc4\x00\x04'
    size=0
    for i in range(5,10):
        size=(size<<7)|(data[i]&127)
        if data[i]<128:
            end=i+1+size
            assert end<len(data)
            return data[:4]+b'\0'+data[end:]
    raise ValueError('Invalid VCDIFF header')

def dcp(changes):
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp)
        path=tmp/f'Nadesico-English-{version}.dcp'
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
            for f,data in changes.items():
                clean=tmp/f[1:]
                clean.parent.mkdir(parents=True,exist_ok=True)
                clean.write_bytes(get(f))
                changed=tmp/'modified'
                changed.write_bytes(data)
                delta=tmp/(f[1:]+'.xdelta')
                assert pyxdelta.run(str(clean),str(changed),str(delta))
                z.writestr(zipfile.ZipInfo(f[1:]+'.xdelta'),portable_delta(delta.read_bytes()),zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(path) as z:
            for f,data in changes.items():
                delta=z.extract(f[1:]+'.xdelta',tmp/'apply')
                decoded=tmp/'decoded'
                assert pyxdelta.decode(str(tmp/f[1:]),delta,str(decoded))
                assert decoded.read_bytes()==data
        shutil.copyfile(path,out/path.name)
def image(changes,trans):
    path=out/'English-track03.iso'
    reuse='--test' in sys.argv and path.exists() and path.stat().st_size==1032499200
    with path.open('r+b' if reuse else 'w+b') as fp:
        for i in range(45000,45000 if reuse else 549150,4096):
            fp.write(read(i,min(4096,549150-i)*2048))
        def seek(lba):fp.seek((lba-45000)*2048)
        lba,size=struct.unpack_from('<I4xI',read(45016,2048),158)
        directory=bytearray(read(lba,size))
        offsets=directory_index(directory)
        for f,b in changes.items():
            dest=font.LOC.get(f,files[f][0])
            if f in font.LOC:
                assert not any(read(dest,len(b)))
                i=offsets[f[1:]]
                assert struct.unpack_from('<I4xI',directory,i+2)==files[f]
                for p,n in [(i+2,dest),(i+10,len(b))]:
                    struct.pack_into('<I',directory,p,n)
                    struct.pack_into('>I',directory,p+4,n)
            else:assert len(b)==files[f][1]
            seek(dest)
            fp.write(b)
        seek(lba)
        fp.write(directory)
        seek(lba)
        directory=fp.read(size)
        offsets=directory_index(directory)
        listing={'':(directory,offsets)}
        for f,b in changes.items():
            parent,_,base=f.rpartition('/')
            if parent not in listing:
                sector,length=directories[parent]
                seek(sector)
                sub=fp.read(length)
                assert sub==read(sector,length)
                listing[parent]=(sub,directory_index(sub))
            table,indices=listing[parent]
            i=indices[base]
            dest,n=struct.unpack_from('<I4xI',table,i+2)
            assert (dest,n)==(font.LOC.get(f,files[f][0]),len(b)),f
            seek(dest)
            actual=fp.read(n)
            assert actual==b
            if f==DAT:verify(actual,trans)
    (out/f'English-{version}.gdi').write_text(f'3\n1 0 4 2352 "{tracks[0].name}" 0\n2 1103 0 2352 "{tracks[1].name}" 352800\n3 45000 4 2048 {path.name} 0\n')
if __name__=='__main__':
    trans={}
    for path in (work/'translation/en').glob('*.en.json'):
        part=json.loads(path.read_text('utf8'))
        assert not trans.keys()&part.keys()
        trans.update(part)
    assert scripts({})==source
    import interface
    changes=font.patch()
    changes.update(interface.disc_changes())
    import movies
    changes.update(movies.resources())
    executable.patch(changes[font.EXE],english)
    import resident
    resident.patch(changes,english,json.loads((work/'translation/en/exe/alerts.en.json').read_text('utf8')))
    changes[DAT]=scripts(trans)
    verify(changes[DAT],trans)
    print(len(trans),'records',[(f,len(b)) for f,b in changes.items()],flush=True)
    if '--test' in sys.argv:image(changes,trans)
    elif '--write' in sys.argv:
        with tracks[-1].open('rb') as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()=='9fe404832cb45ae090a5d51bf1ef7198bb9f08e228c01c05607e2cad25bbb9da'
        dcp(changes)
        image(changes,trans)
        print('Verified',version)

