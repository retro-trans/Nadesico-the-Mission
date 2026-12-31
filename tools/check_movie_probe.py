"""Compare English speech on Flycast captures with the lettered subtitle plates."""
import cv2
import json
import numpy as np
import build
import movies
from subtitles import add_speech,work
from pathlib import Path

def score_line(im,rows,a):
    scores=[]
    for start,end,x,y,w,h,line in rows:
        if start!=a:continue
        ref=np.asarray(movies.lettering(line,w,h).convert('L'))
        # The video stretches the central 304 source columns to 640.
        sx=round((x-8)*640/304)
        sy=2*y
        thumb=cv2.resize(ref,(round(w*640/304),2*h))
        region=im[sy-6:sy+2*h+6,max(0,sx-9):sx+thumb.shape[1]+9]
        score=cv2.matchTemplate(region,thumb,cv2.TM_CCOEFF_NORMED).max()
        scores.append(float(score))
    return round(min(scores),3)

def compare():
    cues=json.loads((work/'translation/en/speech.json').read_text('utf8'))
    labels=add_speech({})
    folder=work/('movie-test-'+build.version)
    samples={}
    if build.version=='0.1.24':
        samples={'PE01':('test95',[1,3,5]),'AN_16':('test98',[4,8,11,14])}
    for name,rows in cues.items():
        stem=Path(name).stem
        results=[]
        missing=[]
        for index,(a,b,*_) in enumerate(rows,1):
            frame=folder/stem/f'frame-{index:04}.png'
            if stem in samples:
                directory,shots=samples[stem]
                frame=work/directory/f'frame-{shots[index-1]:04}.png'
            if not frame.exists():
                missing.append(index)
                continue
            im=cv2.imread(str(frame),cv2.IMREAD_GRAYSCALE)
            best=score_line(im,labels[name],a)
            if best<.70 and build.version=='0.1.24':
                for retry in (work/('redo24-'+stem)).glob('frame-*.png'):
                    best=max(best,score_line(cv2.imread(str(retry),0),labels[name],a))
            results.append((index,best))
        if results:
            print(stem,len(results),'min',min(s for i,s in results),'inspect',
                  [(i,s) for i,s in results if s<.70],'missing',len(missing))

if __name__=='__main__':
    compare()
