from pathlib import Path
import struct,collections
root=Path(__file__).resolve().parents[1]
work=root/'work'
tracks=[next((work/'output').glob(f'*Track {i}).bin')) for i in range(1,4)]
disc=tracks[-1].open('rb')
def read(lba,size):
    disc.seek((lba-45000)*2352)
    data=disc.read((size+2047)//2048*2352)
    return b''.join(data[i+16:i+2064] for i in range(0,len(data),2352))[:size]
files={}
directories={}
def directory_index(data):
    offsets={}
    i=0
    while i<len(data):
        length=data[i]
        if not length:
            i+=2048-i%2048
            continue
        assert length>=34 and i+length<=len(data)
        size=data[i+32]
        assert 33+size<=length
        name=data[i+33:i+33+size].decode('cp932').split(';')[0]
        if not data[i+25]&2:
            assert name not in offsets
            offsets[name]=i
        i+=length
    return offsets
def walk(entry,path=''):
    lba,size=struct.unpack_from('<I4xI',entry,2)
    if not entry[25]&2:
        files[path]=(lba,size)
        return
    directories[path]=(lba,size)
    d=read(lba,size)
    i=0
    while i<size:
        if not d[i]:
            i+=2048-i%2048
            continue
        e=d[i:i+d[i]]
        i+=len(e)
        if e[33]>1:
            walk(e,path+'/'+e[33:33+e[32]].decode('cp932').split(';')[0])
walk(read(45016,2048)[156:190])
def get(name):return read(*files[name])
if __name__=='__main__':
    print(read(45000,256),len(files),collections.Counter(Path(x).suffix for x in files).most_common(30))
    print(list(files.items())[:25])
