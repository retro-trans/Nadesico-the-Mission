from disc import *
import re,json,hashlib,sys
SIZE=49152
DAT='/NADESICO.DAT'
source=get(DAT)
def sha(b):return hashlib.sha256(b).hexdigest()
def commands(d):
    a,c,h=struct.unpack_from('<HHH',d)
    assert h==2 and d[6+a+c:8+a+c]==b'\xff\xff' and not any(d[8+a+c:])
    p=6
    while p<6+a:
        op,flag=struct.unpack_from('<HH',d,p)
        n=op>>12
        yield p,op,flag,struct.unpack_from('<'+'H'*n,d,p+4)
        p+=4+2*n
    assert p==6+a
def decode(b):
    s=b.decode('cp932','surrogateescape')
    # Custom glyphs have ASCII trail bytes. Decode them only at character boundaries.
    s=re.sub(r'\udc98([s-vy-}])',lambda m:'{98%02X}'%ord(m[1]),s)
    s=re.sub(r'\t+(?!\t)(?=\n)',lambda m:'{tab%d}'%len(m[0]),s)
    s=re.sub(r'\n\t*',lambda m:'{br%d}'%(len(m[0])-1),s)
    return re.sub(r'\t+',lambda m:'{tab%d}'%len(m[0]),s).replace('＠','{name}').replace('Σ','{sigma}').replace('＊','{star}')
def encode(s):
    out=b''
    for v in re.split(r'(\{[^}]+\})',s):
        if v.startswith('{br'):out+=b'\n'+b'\t'*int(v[3:-1])
        elif v.startswith('{tab'):out+=b'\t'*int(v[4:-1])
        elif v in ('{star}','{sigma}'):out+=('＊' if v=='{star}' else 'Σ').encode('cp932')
        elif v=='{name}':out+='＠'.encode('cp932')
        elif v.startswith('{98'):out+=bytes.fromhex(v[1:-1])
        else:out+=v.encode('cp932')
    return out
slots={0x5002:[2],0x4002:[2],0x2013:[1],0x10a3:[0],0x2017:[0],0x3017:[0],0x1017:[0],0x401e:[0,1,2],
       0x201b:[0]}  # Block 000 also displays each stage choice after selection.
def extract(b):
    rows={}
    for j in range(len(b)//SIZE):
        d=b[j*SIZE:(j+1)*SIZE]
        a,c=struct.unpack_from('<HH',d)
        t=d[6+a:6+a+c]
        refs=collections.defaultdict(list)
        for p,op,flag,args in commands(d):
            for k in slots.get(op,[]):
                v=args[k]
                if v<c and (not v or not t[v-1]):
                    refs[v].append([p+4+k*2,'%04X'%op,k,list(args)])
        for m in re.finditer(b'[^\0]+',t):
            raw=m[0]
            if max(raw)<128:continue
            s=decode(raw)
            assert encode(s)==raw,(j,m.start(),s)
            key='%03d-%04X'%(j,m.start())
            rows[key]=dict(jp=s,sha=sha(raw),refs=refs[m.start()])
    return rows
def save(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n','utf8')
if __name__=='__main__':
    rows=extract(source)
    print(len(rows),collections.Counter(r['refs'][0][1] if r['refs'] else '?' for r in rows.values()))
    for k,r in rows.items():
        if k.startswith(tuple(sys.argv[1:])) or not r['refs']:print(k,r['jp'][:90],str(r['refs'][:1])[:60])
    if '--write' in sys.argv:
        save(work/'source'/'scripts.json',rows)
        save(work/'source'/'files.json',files)

