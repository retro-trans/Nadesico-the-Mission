"""Resolve speaker subroutines, match recurring events and export English-only rows."""
from strip_jp import *
from bisect import bisect_left

def voices(rows):
    result={}
    for i in range(len(source)//SIZE):
        d=source[i*SIZE:(i+1)*SIZE]
        names={p:rows[f'{i:03}-{a[0]:04X}']['jp'] for p,op,flag,a in commands(d) if op==0x10a3}
        offsets=sorted(names)
        last=None
        for p,op,flag,a in commands(d):
            # Inline speaker commands also introduce 2017/3017 dialogue.
            if op==0x10a3:
                last=names[p]
            if op in (0x5002,0x4002):
                target=a[0]+6
                idx=bisect_left(offsets,target)
                last=names[offsets[idx]] if idx<len(offsets) and offsets[idx]-target<1024 else None
            if op in (0x5002,0x4002,0x2017,0x3017,0x2013,0x401e):
                for n in slots[op]:
                    k=f'{i:03}-{a[n]:04X}'
                    if k in rows: result.setdefault(k,set()).add(last if op not in (0x2013,0x401e) else 'menu')
    return result

def collect(rows):
    out={}
    base=export(rows)
    for p in sorted(target.glob('[0-9][0-9][0-9]*.txt')):
        for k,v in batch(rows,p,p.name[:3]).items():
            assert k not in base and k not in out,k
            out[k]=v
    tutorial=batch(rows,target/'tutorial.txt','002')
    voices_by_id=voices(rows)
    # Limit reuse to battle scripts with the plate selector or mission results.
    battle={k[:3] for k,r in rows.items() if r['jp']==rows['002-2EA1']['jp']}
    lookup={}
    def sig(k):
        return rows[k]['sha'],rows[k]['refs'][0][1],frozenset(voices_by_id.get(k,()))
    for k,v in (tutorial|out).items():
        if k.startswith('002-') and k!='002-2129':
            lookup[sig(k)]=k
    for k,r in rows.items():
        if k in out or k in tutorial or k in base:continue
        first=lookup.get(sig(k))
        if first and k[:3] in battle:
            if len(r['jp'])<8 and int(first[4:],16)<0x2ea1:continue
            out[k]=dict(tutorial.get(first) or out[first],shared=first)
    # Match repeated scenes only when at least one immediate neighbor agrees.
    # This preserves isolated short responses in unrelated conversations.
    known={}
    ids=list(rows)
    for i,k in enumerate(ids):
        if k not in out or 'shared' in out[k]:continue
        for step in (-1,1):
            if 0<=i+step<len(ids) and ids[i+step][:3]==k[:3]:
                key=(sig(k),step,sig(ids[i+step]))
                known.setdefault(key,[]).append(k)
    for i,k in enumerate(ids):
        if k in out or k in tutorial or k in base:continue
        matches=[]
        for step in (-1,1):
            if 0<=i+step<len(ids) and ids[i+step][:3]==k[:3]:
                matches+=known.get((sig(k),step,sig(ids[i+step])),[])
        if matches and len({out[m]['en'] for m in matches})==1:
            out[k]=dict(out[matches[0]],shared=matches[0])
    items=json.loads((work/'glossary/items.json').read_text('utf8'))
    for k,r in rows.items():
        award=re.fullmatch(r'『([^』]+)』を(２つ|３つ)?(\{br8\})?入手しました',r['jp'])
        if not award:continue
        assert voices_by_id[k]=={'オモイカネ'},k
        name,qty,br=award.groups()
        label=items[name]
        if qty:
            assert label.endswith(('Frame','Kit'))
            label={'２つ':'Two ','３つ':'Three '}[qty]+label+'s'
        en=label+(br or ' ')+'acquired.'
        if k in out:assert out[k]['en']==en,k
        else:out[k]=dict(sha=r['sha'],en=en,award=True)
    return out

if __name__=='__main__':
    rows=extract(source)
    entries=collect(rows)
    print(len(entries),'including',sum('shared' in v for v in entries.values()),'shared')
    print(list((k,v['en']) for k,v in entries.items())[:3])
    print(list((k,v['shared']) for k,v in entries.items() if 'shared' in v)[:6])
    from build import scripts,verify
    all_rows=entries|export(rows)|batch(rows,target/'tutorial.txt','002')
    data=scripts(all_rows)
    verify(data,all_rows)
    print('verified',len(all_rows))
    if '--write' in sys.argv:save(target/'scenes.en.json',entries)
