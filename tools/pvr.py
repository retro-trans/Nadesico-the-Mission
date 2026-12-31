"""Dreamcast PVRT reader. Preserve headers and pixel order on round trips."""
import numpy as np
from PIL import Image
from disc import *
def indices(w,h,layout):
    if layout==9:return np.arange(w*h).reshape(h,w)
    assert layout==1 and w==h
    pos=np.arange(w,dtype=np.uint32)
    morton=sum(((pos>>k)&1)<<(2*k) for k in range(12))
    return 2*morton[None,:]+morton[:,None]

def unpack(data):
    assert data[16:20]==b'PVRT'
    fmt,kind,w,h=struct.unpack_from('<BB2xHH',data,24)
    assert fmt in (0,1,2)
    px=np.frombuffer(data,'<u2',offset=32)
    assert px.size==w*h
    return fmt,kind,px[indices(w,h,kind)]
def pack(data,px):
    fmt,kind,w,h=struct.unpack_from('<BB2xHH',data,24)
    dest=np.empty(w*h,'<u2')
    dest[indices(w,h,kind)]=px
    return data[:32]+dest.tobytes()
def rgba(data):
    fmt,kind,px=unpack(data)
    assert pack(data,px)==data
    spec=[[(10,31),(5,31),(0,31),(15,1)],[(11,31),(5,63),(0,31)],[(8,15),(4,15),(0,15),(12,15)]][fmt]
    bands=[((px>>shift)&mask)*255//mask for shift,mask in spec]
    if fmt==1:bands.append(np.full_like(px,255))
    return Image.fromarray(np.stack(bands,axis=-1).astype(np.uint8))
if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        data=get('/'+name+'.PVR')
        im=rgba(data)
        print(name,im.size,im.getbbox())
        im.save(work/'source'/(name+'.png'))
