"""Play selected movies in a test copy using the muted Flycast headless launcher."""
import json
import subprocess
import sys
from pathlib import Path
from save_probe import prepare,redirect,work,build

def main():
    base=Path(__file__).parent
    play=Path.home()/'.codex/skills/flycast-ai/scripts/play.py'
    route=(base/'movie-route.txt').read_text().splitlines()[:10]
    cues=json.loads((work/'translation/en/speech.json').read_text('utf8'))
    inventory=json.loads((base.parent/'docs/movie-status.json').read_text('utf8'))
    target=None
    for request in sys.argv[1:]:
        name,_,retry=request.partition('=')
        path='/'+name+'.SFD'
        stop=inventory[path]['frames']
        if target is None:
            target=prepare(path)
        else:
            redirect(target,path)
        if retry=='map':
            points=list(range(250,438,5)) if name=='CH04/AN_07' else list(range(680,852,5))
        elif retry:
            points=[]
            for index in map(int,retry.split(',')):
                a,b,*_=cues[name][index-1]
                points.extend((a+b)//2+dt for dt in (-27,-16,0,17,30))
        elif name in cues:
            points=[(a+b)//2 for a,b,*_ in cues[name]]
        else:
            points=list(range(90,stop,300 if stop>5000 else 90))
        if not retry:points.extend([stop-5,stop+180])
        steps=route.copy()
        current=0
        points=sorted({p for p in points if p>0})
        for frame in points:
            end=2*frame
            steps.extend([f'advance {end-current}','shot'])
            current=end
        out=work/('movie-test-'+build.version)/Path(path).stem
        if retry=='map':
            out=work/('maps-'+build.version)/Path(path).stem
        elif retry:
            out=work/('redo'+build.version.split('.')[-1]+'-'+Path(path).stem)
        out.parent.mkdir(exist_ok=True)
        print(name,len(points),flush=True)
        with out.with_suffix('.log').open('x') as log:
            subprocess.run([sys.executable,'-B','-u',str(play),str(target/'Probe.gdi'),
                            '--root',str(work/'flycast'),'--out',str(out),'--timeout','1200'],
                           input='\n'.join(steps)+'\n',text=True,stdout=log,check=True)
        assert len(list(out.glob('frame-*.png')))==len(points)

if __name__=='__main__':
    main()
