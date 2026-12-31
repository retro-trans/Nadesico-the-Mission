"""Fit the re-encoded pictures into their source slots, then record quantizers."""
from movies import *
import math,hashlib
folder=work/'translation/en'
def tune(name,rows):
    data=get('/'+name+'.SFD')
    v=b''.join(data[a:b] for a,b,t in spans(data))
    path=folder/(name.split('/')[-1]+'.levels.json')
    levels={int(k):n for k,n in json.loads(path.read_text()).items()} if path.exists() else {}
    for step in range(9):
        issues={}
        result=replace_video(v,rows,5,levels,issues)
        print(name,step,len(issues),sorted(issues.items(),key=lambda x:-x[1])[:12],flush=True)
        if not issues:
            cached=work/'source'/(name.split('/')[-1]+'.m1v')
            cached.write_bytes(result)
            cached.with_suffix('.proof').write_text(cache_key(v,levels,rows)+' '+hashlib.sha256(result).hexdigest())
            return levels
        for i,ratio in issues.items():
            old=levels.get(i,5)
            levels[i]=min(30,math.ceil(old*ratio*1.18))
    raise ValueError(name)
if __name__=='__main__':
    records=labels()
    for name,rows in records.items():
        if rows is None:continue
        if not sys.argv[1:] and name.split('/')[-1].startswith('PE') and not (folder/(name.split('/')[-1]+'.levels.json')).exists():continue
        if len(sys.argv)>1 and name.split('/')[-1] not in sys.argv:continue
        try:levels=tune(name,rows)
        except (AssertionError,ValueError) as e:
            print('Failed',name,e,flush=True)
            continue
        (folder/(name.split('/')[-1]+'.levels.json')).write_text(json.dumps(levels,indent=1)+'\n','utf8')
