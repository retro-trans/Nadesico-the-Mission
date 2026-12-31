"""English speech cues use zero-based, end-exclusive MPEG display frames."""
import json
from disc import work
from PIL import ImageFont

def add_speech(labels):
    cues=json.loads((work/'translation/en/speech.json').read_text('utf8'))
    face=ImageFont.truetype('ARIALNB.TTF',14)
    for name,lines in cues.items():
        rows=labels.setdefault(name,[])
        prev=0
        for start,end,dialogue,*position in lines:
            assert prev<=start<end,(name,start)
            prev=end
            text=dialogue.split('|')
            assert 1<=len(text)<=2
            y=position[0] if position else 220-20*len(text)
            for line in text:
                assert line.strip() and face.getlength(line)<=278,(name,line)
                width=min(300,2*round(face.getlength(line)*15/28+10))
                x=(position[1] if len(position)>1 else 160)-width//2
                assert 0<=x<=320-width
                for a,b,l,t,w,h,_ in rows:
                    assert end<=a or b<=start or y+20<=t or t+h<=y or x+width<=l or l+w<=x,(name,start,a)
                rows.append([start,end,x,y,width,20,line])
                y+=20
    return labels
