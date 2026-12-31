"""Track in-picture labels in the two orbital maps and the fleet zoom.

Coordinates are display pixels. Both 11 sequences use the same animation.
Run this before tune.py AN_07 AN_11B AN_11C after editing the keyframes.
"""
import json
from disc import work

def position(frame,keys):
    if frame<=keys[0][0]:return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if frame<=b[0]:
            return [round(x+(y-x)*(frame-a[0])/(b[0]-a[0])) for x,y in zip(a[1:],b[1:])]
    return keys[-1][1:]

def orbital():
    rows=[[719,844,24,184,98,34,'Navigation Data']]
    def put(a,b,label,keys):
        for i in range(a,b):
            x,y,w,h=position(i,keys)
            x=max(0,min(x,320-w))
            if label!=' ' and h>21:
                rows.append([i,i+1,x,y,w,h,' '])
                y+=(h-21)//2
                h=21
            # Cover the source right up to the edge, but keep the lettering
            # inside the horizontal crop visible in Flycast.
            shift={757:-7,790:4,791:5,797:3,762:-2,766:-6}.get(i,0)
            if shift and label.strip() and (x==0 if shift>0 else x+w==320):
                rows.append([i,i+1,x,max(0,y),w,h,' '])
                x+=shift
            rows.append([i,i+1,x,max(0,y),w,h,label])
    put(719,752,'Mars',[(723,184,30,40,19),(725,152,42,40,19),(728,127,53,40,17),
                         (733,102,65,40,17),(739,77,75,40,16),(744,56,80,37,15),(751,25,84,34,14)])
    put(719,741,'Phobos orbit',[(723,15,62,74,18),(727,12,74,65,16),(733,12,85,58,15),
                                  (740,8,91,56,14)])
    put(741,748,'Phobos',[(741,9,92,42,14),(747,8,92,39,14)])
    put(752,760,'Mars orbit',[(752,219,0,101,17),(753,199,0,115,22),(754,180,0,106,27),
                               (756,150,10,90,27),(759,117,26,74,22)])
    put(756,757,' ',[(756,307,0,13,37)])
    put(757,760,'Venus orbit',[(757,260,4,60,41),(758,224,15,96,36),(759,198,24,117,31)])
    put(760,788,'Mars / Venus',[(760,109,29,170,30),(762,97,36,136,29),(765,85,42,106,27),
                                 (770,74,47,87,25),(779,74,47,87,25),(783,55,43,89,26),(787,26,36,88,28)])
    put(788,792,'Mars / Venus',[(788,12,35,90,28),(790,0,30,72,30),(791,0,27,56,30)])
    put(789,795,' ',[(789,85,39,16,16),(790,65,35,16,16),(791,50,31,20,15),
                       (792,0,23,51,28),(793,0,20,31,26),(794,0,17,14,24)])
    put(761,763,' ',[(761,303,46,17,30),(762,270,49,50,33)])
    put(763,766,'Earth',[(763,247,49,73,31),(765,209,58,84,25)])
    put(766,798,'Earth',[(766,195,60,76,26),(770,161,61,79,25),(779,161,61,79,25),
                           (783,146,58,76,23),(787,111,50,89,26),(789,83,45,101,28),
                           (791,55,39,108,30),(793,0,25,134,42),(795,0,14,96,44),(797,0,0,47,46)])
    put(762,791,'Sun',[(762,287,0,33,15),(763,277,0,43,18),(765,247,3,41,23),(768,221,11,40,21),
                         (770,211,14,40,21),(779,211,14,40,21),(785,194,1,40,23),(790,165,0,51,15)])
    put(763,766,' ',[(763,310,39,10,14),(764,292,38,28,24),(765,277,39,43,22)])
    put(766,804,'Mercury',[(766,269,42,51,20),(770,244,46,59,20),(779,244,46,59,20),
                            (786,231,37,65,22),(792,206,24,83,25),(796,184,10,94,28),
                            (799,160,0,109,29),(803,119,0,134,14)])
    put(804,808,' ',[(804,299,84,19,14),(807,287,80,19,14)])
    put(808,844,'Earth',[(808,266,75,43,16),(810,244,72,43,16),(811,225,68,43,16),
                          (812,207,62,43,17),(813,188,57,43,17),(814,181,54,43,19)])
    put(808,844,'Moon',[(808,219,78,43,16),(809,197,77,43,16),(810,170,74,43,16),
                         (811,135,73,43,16),(812,94,70,43,17),(813,58,66,43,17),(814,42,65,43,19)])
    return rows

def fleet():
    # Centers at the key poses of the perspective zoom. Keep the cyan hulls visible.
    anchors=[357,361,365,369,373,376,378,380]
    data=[
        ('Yugiri',36,[(105,89),(84,98),(60,95),(46,81),(39,71),(34,66),(26,65),(20,65)]),
        ('Oregano',42,[(154,101),(137,113),(119,115),(100,105),(91,92),(78,86),(70,83),(64,82)]),
        ('Tsukiwa',39,[(160,146),(136,163),(105,168),(76,153),(58,130),(47,116),(40,108),(32,107)]),
        ('Ajisai',34,[(173,182),(170,199),(137,211),(103,202),(78,169),(61,148),(50,139),(42,135)]),
        ('Pampas',43,[(228,12),(232,25),(238,36),(238,42),(234,47),(222,51),(209,52),(200,53)]),
        ('Tinaria',40,[(244,61),(243,81),(244,92),(239,92),(228,88),(213,84),(199,81),(191,80)]),
        ('Azami',37,[(246,94),(248,116),(245,129),(234,127),(219,118),(204,108),(189,102),(179,101)]),
        ('Aster',36,[(270,124),(279,149),(277,166),(270,166),(250,151),(228,138),(216,129),(206,126)]),
        ('Yumiharizuki',68,[(295,34),(307,59),(317,74),(317,79),(313,78),(301,77),(288,73),(277,73)]),
        ('Fukemachizuki',73,[(298,97),(287,147),(328,161),(335,155),(332,139),(318,133),(298,125),(291,121)])]
    result=[]
    for label,width,centers in data:
        keys=[(t,*p) for t,p in zip(anchors,centers)]
        for i in range(357,381):
            x,y=position(i,keys)
            if label=='Fukemachizuki' and i<375:continue
            if label=='Ajisai':
                if i<371:continue
                y=min(y,176)
            left=max(6,min(x-width//2,314-width))
            if label=='Aster' and i>=375:left=min(left,208)
            w=width
            if label=='Yumiharizuki':w=320-left
            if label=='Fukemachizuki':
                left,w=244,69
                result.append([i,414 if i==380 else i+1,310,y-7,10,15,' '])
            result.append([i,414 if i==380 else i+1,left,y-7,w,15,label])
    return result

def chart(variant):
    source=orbital()
    if variant=='B':return source
    assert variant=='C'
    result=[]
    for a,b,*plate in source:
        if b-a>1:
            assert (a,b)==(719,844)
            result.append([a-2,b-2,*plate])
    # C uses the same art but drops one pose and repeats the last pose
    # in each of two pans. Determine which B pose is visible at C's frame.
    for i in range(717,842):
        pose=i+(3 if 750<=i<760 or 800<=i<810 else 2)
        for a,b,*plate in source:
            if a==pose and b==a+1:
                result.append([i,i+1,*plate])
    return result

def write():
    path=work/'translation/en/cutscenes.json'
    records=json.loads(path.read_text('utf8'))
    for variant in 'BC':
        records['CH04/AN_11'+variant]=chart(variant)
    records['CH04/AN_07']=[r for r in records['CH04/AN_07'] if r[0]<350 or r[-1]=='Regrouping']+fleet()
    path.write_text('{\n'+',\n'.join(' '+json.dumps(k)+': [\n'+',\n'.join('  '+json.dumps(r) for r in v)+'\n ]' for k,v in records.items())+'\n}\n','utf8')

if __name__=='__main__':write()
