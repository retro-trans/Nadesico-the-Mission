"""Report outstanding locations, versioned records and widths without exporting Japanese."""
from build import *
def executable_report():
    rows=executable.inventory()
    groups={'registration':['EX-08CE94','EX-08CEA4']}
    groups['vmu']=['EX-08D3EC']
    used=set(groups['registration']+groups['vmu'])
    for name in ('units','help','alerts'):
        part=json.loads((work/'translation/en/exe'/(name+'.en.json')).read_text('utf8'))
        assert used.isdisjoint(part)
        for k,v in part.items():assert rows[k]['sha']==v['sha'],k
        groups[name]=sorted(part)
        used.update(part)
    retained={'symbols and padding':['EX-'+s for s in '082E44 082E50 084214 084218 084248 084288 085BAC 0916C0 0926B4'.split()],
              'English font sample':['EX-0914C4']}
    # Pointers into functions can accidentally decode as terminated text.
    # Match only the ten inspected entry sequences on this disc revision.
    code={
        0x000608:'224fe9be090084d2', 0x036148:'224f64e66735008b',
        0x042906:'224fe5b3090004b0', 0x0447ce:'224f8fbf09000f60',
        0x049184:'224fe7bf090039d3', 0x05fa78:'224f8ebf0900264f',
        0x10c294:'50e04e00fb88028b', 0x10c43c:'8c9748e04c377e00',
        0x12bd7c:'82d32b430900e62f', 0x178fea:'09904d000188018b',
    }
    original=get(font.EXE)
    retained['SH-4 instructions']=[f'EX-{p:06X}' for p,signature in code.items()
                                   if original[p:p+8]==bytes.fromhex(signature)]
    excluded=set(sum(retained.values(),[]))
    assert excluded<=rows.keys() and excluded.isdisjoint(used)
    pending=sorted(rows.keys()-used-excluded)
    return dict(version=version,candidates=len(rows),inserted=len(used),
                groups=groups,retained=retained,pending=pending)
def report():
    rows=extract(source)
    translations={}
    for path in sorted((work/'translation/en').glob('*.en.json')):
        part=json.loads(path.read_text('utf8'))
        assert not translations.keys()&part.keys()
        translations.update(part)
    new=scripts(translations)
    verify(new,translations)
    coverage={}
    for j in range(len(new)//SIZE):
        a,c=struct.unpack_from('<HH',new,j*SIZE)
        ids=[k for k in rows if k.startswith('%03d-'%j)]
        pending=[k for k in ids if k not in translations and rows[k]['jp']!='{sigma}']
        coverage['%03d'%j]=dict(records=len(ids),inserted=sum(k in translations for k in ids),
            runtime=[k for k in ids if rows[k]['jp']=='{sigma}'],pending=pending,free=SIZE-8-a-c)
    return coverage
if __name__=='__main__':
    info=report()
    for k,v in info.items():
        if k in sys.argv or (len(sys.argv)==1 and int(k)<5):
            print(k,v['inserted'],'/',v['records'],'free',v['free'],'next',v['pending'][:4])
    if '--write' in sys.argv:
        save(root/'docs'/'script-status.json',info)
        save(root/'docs'/'executable-status.json',executable_report())
