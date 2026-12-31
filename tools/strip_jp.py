from script import *
target=work/'translation/en'
def export(rows):
    terms=json.loads((work/'glossary/terms.json').read_text('utf-8-sig'))
    lines={
        '001-001A':"Welcome aboard the Nadesico-B.{br6}We've been expecting you.",
        '001-0062':"Well, let's get right to it.{br4}Would you please enter your name{br4}into Omoikane, our main computer?",
        '001-00D7':"Boson levels are rising!",
        '001-0101':"Gravitational waves dead ahead!{br6}An enemy fleet just jumped in!",
        '001-014A':"Enemy ship count unknown!",
        '001-0165':"Your orders, Captain?"
    }
    result={}
    for k,r in rows.items():
        en=lines.get(k)
        if r['refs'][0][1] in ('2013','401E','10A3'):
            en=terms.get(r['jp'])
        if en:result[k]={'sha':r['sha'],'en':en}
    return result
def batch(rows,path,block):
    result={}
    for line in path.read_text('utf-8-sig').splitlines():
        offset,en=line.split(' ',1)
        k=block+'-'+offset
        assert k not in result
        result[k]={'sha':rows[k]['sha'],'en':en}
    return result
def inputs(restore=False):
    """Keep English editor inputs separate from the script record glob."""
    import re
    folder=target/'assets'
    def valid(name):
        return re.fullmatch(r'(?:[0-9]{3}[a-z]*|alerts|credits|help|tutorial|units)\.txt|(?:cutscenes|events|interface|keyboard|movies|speech|AN_[0-9]+[ABC]?\.levels|OPENING\.levels)\.json',name)
    if restore:
        files={p.name[:-8]:json.loads(p.read_text('utf8')) for p in folder.glob('*.en.json')}
    else:
        files={p.name:p.read_text('utf-8-sig') for p in target.iterdir()
               if p.is_file() and p.suffix in ('.txt','.json') and not p.name.endswith('.en.json')}
    if not files:raise ValueError('No translation inputs found')
    for name,text in files.items():
        if not valid(name) or not isinstance(text,str) or re.search(r'[\u3040-\u30ff\u3400-\u9fff]',text):
            raise ValueError('Review non-English or unexpected input: '+name)
    for name,text in files.items():
        if restore:
            path=target/name
            if not path.exists():path.write_text(text,'utf8')
        else:
            save(folder/(name+'.en.json'),text)
    print(len(files),'English working files checked')

if __name__=='__main__':
    if '--restore-inputs' in sys.argv:
        inputs(True)
        sys.exit()
    if '--export-inputs' in sys.argv:inputs()
    tutorial=batch(extract(source),target/'tutorial.txt','002')
    print(len(tutorial),list(tutorial.items())[:1])
    if '--write' in sys.argv:save(target/'tutorial.en.json',tutorial)

    out=export(extract(source))
    print(len(out),list((k,v['en']) for k,v in out.items())[:14])
    if '--write' in sys.argv:save(target/'opening.en.json',out)
