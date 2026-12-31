from disc import *
from capstone import *
import sys
b=get('/1ST_READ.BIN')
md=Cs(CS_ARCH_SH,CS_MODE_SH4)
md.skipdata=True
start,end=[int(x,16) for x in sys.argv[1:3]]
for i in md.disasm(b[start:end],start):
    w=int.from_bytes(i.bytes,'little')
    extra=''
    if w>>12 in (9,13):
        n=4 if w>>12==13 else 2
        p=(i.address&-n)+4+n*(w&255)
        extra=hex(int.from_bytes(b[p:p+n],'little'))
    print('%05x'%i.address,i.mnemonic,i.op_str,extra)
