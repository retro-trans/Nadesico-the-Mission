from script import *
from font import BASE,MAP,EXE
def inventory():
    b=get(EXE)
    refs=collections.defaultdict(list)
    for p,(address,) in enumerate(struct.iter_unpack('<I',b)):
        if BASE<=address<BASE+len(b):refs[address-BASE].append(p*4)
    found={}
    for offset,locations in sorted(refs.items()):
        end=b.find(b'\0',offset,offset+512)
        if end==-1:continue
        raw=b[offset:end]
        if not re.fullmatch(rb'(?:[\x09\x0a\x0d\x20-\x7e]|[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+',raw):continue
        if max(raw)<128:continue
        s=decode(raw)
        try:
            if encode(s)!=raw:continue
        except UnicodeError:continue
        found['EX-%06X'%offset]=dict(jp=s,sha=sha(raw),refs=locations)
    return found
def help_data():
    from strip_jp import target,batch
    return batch(inventory(),target/'help.txt','EX')

def patch_help(b,english,rows):
    from font import font,code
    widths=font(24)[0]
    path=work/'translation/en/exe/help.en.json'
    tr=json.loads(path.read_text('utf8'))
    # All text and padding in this interval belongs to the 38 help strings.
    lo,hi=0x82260,0x82e44
    pos=lo
    for k,r in rows.items():
        offset=int(k[3:],16)
        if lo<=offset<hi:
            assert offset==pos and k in tr
            pos+=len(encode(r['jp']))
            assert not any(b[pos:(pos+4)&~3])
            pos=(pos+4)&~3
    assert pos==hi and len(tr)==39
    # Extra space is in the invalid low-byte portion of the SJIS lookup.
    spare=[MAP+n for n in range(0x1600,0x3000,0x200)]
    pos=lo
    for k,v in sorted(tr.items()):
        r=rows[k]
        assert r['sha']==v['sha']
        tokens=lambda s:re.findall(r'\{[^}]+\}',s)
        assert tokens(r['jp'])==tokens(v['en'])
        raw=english(v['en'])+b'\0'
        assert len(raw)<=128,k
        for line in v['en'].split('{br0}'):
            assert sum(widths[code(c)-64] for c in line)<=456,k
        if pos+len(raw)<=hi:
            dest=pos
            pos=(pos+len(raw)+1)&~1
        else:
            dest=spare.pop(0)
            assert not any(b[dest:dest+128])
        b[dest:dest+len(raw)]=raw
        for p in r['refs']:
            assert struct.unpack_from('<I',b,p)[0]==BASE+int(k[3:],16)
            struct.pack_into('<I',b,p,BASE+dest)
    for k,v in tr.items():
        raw=english(v['en'])+b'\0'
        for p in rows[k]['refs']:
            dest=struct.unpack_from('<I',b,p)[0]-BASE
            assert b[dest:dest+len(raw)]==raw,k
    # The unit table has separate English asset identifiers. Leave these intact.
    units=json.loads((path.parent/'units.en.json').read_text('utf8'))
    gaps=[[x,x+128] for x in spare]
    for k,v in sorted(units.items(),key=lambda t:-len(t[1]['en'])):
        r=rows[k]
        assert r['sha']==v['sha'] and len(v['en'])<=13
        raw=english(v['en'])+b'\0'
        gap=next(x for x in gaps if x[1]-x[0]>=len(raw))
        dest=gap[0]
        gap[0]+=len(raw)+1
        assert not any(b[dest:dest+len(raw)])
        b[dest:dest+len(raw)]=raw
        for p in r['refs']:
            assert 0xe1640<=p<=0xe47c0 and (p-0xe1640)%132==0 and struct.unpack_from('<I',b,p)[0]==BASE+int(k[3:],16)
            struct.pack_into('<I',b,p,BASE+dest)
            a=struct.unpack_from('<I',b,p)[0]-BASE
            assert b[a:a+len(raw)]==raw
    print('Units verified',len(units),'remaining bytes',sum(y-x for x,y in gaps))
    print('Help verified' ,len(tr))

def patch(b,english):
    data=inventory()
    # VMU descriptions are read by the BIOS, outside the patched font renderer.
    for off,original,label in [(0x8d3dc,'b7c4deb3beddb6dd20c5c3debcba',b'Nadesico'),
                               (0x8d3ec,'8b4093ae90ed8acd8369836683568352',b'Nadesico Mission')]:
        raw=bytes.fromhex(original)
        assert b[off:off+len(raw)+1]==raw+b'\0' and len(label)<=len(raw)
        b[off:off+len(raw)]=label.ljust(len(raw),b'\0')
    patch_help(b,english,data)
    for off,slot,s in [(0x8ce94,0x1200,'Prospector'),(0x8cea4,0x1400,"Oh my. Already?{br0}Let's see what our would-be{br0}captain can do.")]:
        r=data['EX-%06X'%off]
        assert len(r['refs'])==1
        p=r['refs'][0]
        assert struct.unpack_from('<I',b,p)[0]==BASE+off
        raw=english(s)+b'\0'
        assert len(raw)<=128 and not any(b[MAP+slot:MAP+slot+128])
        b[MAP+slot:MAP+slot+len(raw)]=raw
        struct.pack_into('<I',b,p,BASE+MAP+slot)
if __name__=='__main__':
    rows=inventory()
    from strip_jp import target,batch
    units=batch(rows,target/'units.txt','EX')
    if '--write' in sys.argv:save(target/'exe/units.en.json',units)
    help_rows=help_data()
    print(len(rows),len(help_rows),list(help_rows.items())[:1])
    if '--write' in sys.argv:save(work/'translation/en/exe/help.en.json',help_rows)
    for k,v in rows.items():
        if k.startswith(tuple(sys.argv[1:])):print(k,v['jp'][:50],v['refs'][:2])
    if '--write' in sys.argv:save(work/'source/executable.json',rows)

