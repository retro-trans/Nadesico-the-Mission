from disc import *
from PIL import Image,ImageFont,ImageDraw
EXE='/1ST_READ.BIN'
TBL='/NADESICO.TBL'
LOC={'/NADE24.FON':48900,'/NADE16.FON':49116}
MAP=0xe7e88
BASE=0x8c010000
def code(c):
    assert 32<=ord(c)<126,c
    return ord(c)+32+(ord(c)>=95)
def font(n):
    face=ImageFont.truetype('arialbd.ttf',20 if n==24 else 13)
    out=bytearray()
    widths=bytearray(96)
    for i in range(32,126):
        s=chr(i)
        im=Image.new('L',(n,n))
        x=max(0,-face.getbbox(s)[0])
        ImageDraw.Draw(im).text((x,0),s,font=face,fill=255)
        widths[code(s)-64]=max(round(face.getlength(s)),(im.getbbox() or [0]*4)[2])+1
        pix=im.tobytes()
        out.extend((a&240)|(b>>4) for a,b in zip(pix[::2],pix[1::2]))
    # Inverted selections paint a solid cell. Draw each choice across two
    # nonoverlapping fixed cells, outside the proportional 8540..859F range.
    for choice in ('Yes','No'):
        line=Image.new('L',(n*2,n))
        ImageDraw.Draw(line).text(((2*n-face.getlength(choice))//2,0),choice,font=face,fill=255)
        for left in [0,n]:
            pix=line.crop((left,0,left+n,n)).tobytes()
            out.extend((a&240)|(b>>4) for a,b in zip(pix[::2],pix[1::2]))
    return widths,out
def patch():
    b=bytearray(get(EXE))
    t=bytearray(get(TBL))
    out={EXE:b,TBL:t}
    for n,f in [(24,'/NADE24.FON'),(16,'/NADE16.FON')]:
        widths,extra=font(n)
        out[f]=get(f)+extra
        p=MAP+(0x500 if n==24 else 0x600)*2
        assert not any(b[p:p+96])
        b[p:p+96]=widths
    for i in range(32,126):
        index=struct.unpack_from('<H',b,MAP+2*(0x400+code(chr(i))))[0]-256
        assert struct.unpack_from('<H',t,index*2)[0]==65535
        struct.pack_into('<H',t,index*2,1421+i-32)
    for i in range(4):
        index=struct.unpack_from('<H',b,MAP+2*(0x7a0+i))[0]-256
        assert struct.unpack_from('<H',t,index*2)[0]==65535
        struct.pack_into('<H',t,index*2,1421+94+i)
    import keyboard
    keyboard.patch(b)
    # Reuse a duplicate literal by redirecting its sole reader.
    assert b[0x71f6a:0x71f6c]==bytes.fromhex('0bd3')
    b[0x71f6a]=(0x7209c-0x71f6c)//4
    hook=MAP+0x800
    struct.pack_into('<I',b,0x71f98,BASE+hook)
    assert b[0x71ee6:0x71eec]==bytes.fromhex('b262017a2c3e')
    struct.pack_into('<3H',b,0x71ee6,0xd200+(0x71f98-0x71ee8)//4,0x420b,0x7a01)
    # r12 = SJIS, r11 = &size, r14 = pen. Invalid SJIS low-byte slots.
    words=[
        0x62b2, # mov.l @r11,r2
        0xd107, # mov.l @(32,pc base),r1 (literal at +32)
        0x60c3,0x3018, # r0 = r12 - 8540
        0xe160,0x3012, # unsigned >= 96
        0x8906, # bt +28
        0xd105, # +36, widths24
        0xe318,0x3230, # size == 24
        0x8900, # bt +24
        0xd104, # +40, widths16
        0x021c, # mov.b @(r0,r1),r2
        0x0009,
        0x000b,0x3e2c] # rts / add r2,r14
    assert not any(b[hook:hook+44])
    struct.pack_into('<16H3I',b,hook,*words,0x8540,BASE+MAP+0xa00,BASE+MAP+0xc00)
    # Speaker and previous-speaker buffers (16 bytes originally).
    for pos,old,offset in [(0x71f88,0x8c2813c0,0xe00),(0x72430,0x8c2813c0,0xe00),(0x71f8c,0x8c2813d0,0x1000)]:
        assert not any(b[MAP+offset:MAP+offset+64])
        assert struct.unpack_from('<I',b,pos)[0]==old
        struct.pack_into('<I',b,pos,BASE+MAP+offset)
    assert b[0x723ac]==16 and b[0x71f24]==14
    b[0x723ac]=b[0x71f24]=64
    return out
if __name__=='__main__':
    print({f:len(v) for f,v in patch().items()})
    from capstone import Cs,CS_ARCH_SH,CS_MODE_SH4
    b=patch()[EXE]
    for p,n in [(MAP+2048,32),(0x71ee6,6),(0x71f6a,2)]:
        for i in Cs(CS_ARCH_SH,CS_MODE_SH4).disasm(bytes(b[p:p+n]),p):print(hex(i.address),i.mnemonic,i.op_str)
