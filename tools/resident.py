"""Point executable text at a pool loaded with the resident 16px font."""
import struct,re,json,sys
import executable,font
from script import work,save,read,files
from strip_jp import target,batch
HOOK=font.MAP+0xe40
CALL=0x719e4
FONT='/NADE16.FON'
FONT_PTR=0x8c2813b8
ORIGINAL_MEMSET=0x8c08ba28
REPAIR_PARTS=('08D00C','08D014','08D020','08D034','08D044','08D04C','08D054','08D060')
TOKEN=re.compile(r'(%[-+0-9.]*[dsuxX]|%%|\{[^}]+\})')
def assemble(offset):
    # Hook the font initialization memset. Preserve r4-r7 and tail-call memset.
    words=[0xd107,0x6112,0xd207,0x321c,  # r1=font, r2=relocations
           0x6326,0x2338,0x8904,0x6026,  # read destination, stop at null, read offset
           0x301c,0x2302,0xaff8,0x0009,  # write font+offset to literal, repeat
           0xd303,0x432b,0x0009,0x0009]
    return struct.pack('<16H3I',*words,FONT_PTR,offset,ORIGINAL_MEMSET)
def patch(changes,english,tr):
    rows=executable.inventory()
    parts=[]
    for i,key in enumerate(REPAIR_PARTS):
        assert 0xe0ee8+4*i in rows['EX-'+key]['refs']
        parts.append(tr['EX-'+key]['en'])
    longest=max(map(len,parts))
    b=changes[font.EXE]
    original=changes[FONT]
    assert len(original)%4==0
    assert struct.unpack_from('<I',b,CALL)[0]==ORIGINAL_MEMSET
    code=assemble(len(original))
    assert not any(b[HOOK:HOOK+len(code)])
    b[HOOK:HOOK+len(code)]=code
    struct.pack_into('<I',b,CALL,font.BASE+HOOK)
    count=sum(len(rows[k]['refs']) for k in tr)
    start=len(original)+8*count+4
    table=bytearray()
    strings=bytearray()
    expected={}
    widths=font.font(24)[0]
    for k,v in sorted(tr.items()):
        r=rows[k]
        assert v['sha']==r['sha'] and TOKEN.findall(r['jp'])==TOKEN.findall(v['en']),k
        raw=b''.join(part.encode('ascii') if TOKEN.fullmatch(part) and part.startswith('%') else english(part)
                     for part in TOKEN.split(v['en']))+b'\0'
        # At 4E5AE the tally starts at SP+24. Sprite IDs begin at SP+40.
        # 4E626 formats three full-width digits before appending the suffix.
        if k=='EX-0859DC':
            assert 3*2+len(raw)<=16, (k,'proficiency tally exceeds 16 bytes')
        if k=='EX-08D2D0':
            # VMU slot rank and player name use separate 16px drawing calls.
            left,right=struct.unpack_from('<HH',b,0x6987c)
            assert (left,right)==(272,312)
            small=font.font(16)[0]
            assert sum(small[font.code(c)-64] for c in v['en'])<=right-left-2
        if v['en'] in ('Yes','No'):
            raw={'Yes':b'\x88\xa0\x88\xa1\0','No':b'\x88\xa2\x88\xa3\0'}[v['en']]
        for line in v['en'].split('{br0}'):
            # Item names can exceed 13 characters. Check the actual item list below.
            preview=line.replace('%s','W'*13).replace('{star}','')
            width=sum(widths[font.code(c)-64] for c in re.sub(r'\{98..\}','',preview))
            # The inserted component may occupy full-width character cells.
            width+=24*longest*line.count('{star}')
            assert width+24*len(re.findall(r'\{98..\}',preview))<=456,(k,line,width)
        # Combat buffer is 128 bytes. Reserve thirteen double-byte characters per string.
        assert len(raw)+24*raw.count(b'%s')+2*(longest-1)*v['en'].count('{star}')<=128,k
        for pos in r['refs']:
            assert pos not in expected and struct.unpack_from('<I',b,pos)[0]==font.BASE+int(k[3:],16),k
            table.extend(struct.pack('<II',font.BASE+pos,start+len(strings)))
            expected[pos]=raw
        strings.extend(raw)
        if len(strings)%2:strings.append(0)
    expanded=original+table+bytes(4)+strings
    assert len(expanded)<=(min(x for x,y in files.values())-font.LOC[FONT])*2048
    changes[FONT]=expanded
    # Resolve each emitted entry from the actual font bytes and compare with its source.
    for dst,off in struct.iter_unpack('<II',expanded[len(original):start-4]):
        raw=expected.pop(dst-font.BASE)
        assert off>=start and expanded[off:off+len(raw)]==raw
    assert not expected
    print('Relocations',count,'extra font bytes',len(expanded)-len(original))

if __name__=='__main__':
    from build import english
    from capstone import Cs,CS_ARCH_SH,CS_MODE_SH4
    rows=executable.inventory()
    tr=batch(rows,target/'alerts.txt','EX')
    changes=font.patch()
    patch(changes,english,tr)
    print(list(tr.items())[:2])
    for i in Cs(CS_ARCH_SH,CS_MODE_SH4).disasm(assemble(0)[:32],HOOK):
        print(hex(i.address),i.mnemonic,i.op_str)
    if '--write' in sys.argv:save(target/'exe/alerts.en.json',tr)
