"""Build an isolated, disposable VMU prompt probe. Never use it for a patch."""
import shutil
import struct
import sys
import build
from script import DAT, SIZE, files, work, tracks, directories, directory_index

def prepare(movie=None):
    source=build.out
    if movie:
        assert movie in files and movie.endswith('.SFD')
    tag=movie.split('/')[-1][:-4] if movie else 'save'
    target=work/'source'/(tag+'-probe-'+build.version)
    target.mkdir(exist_ok=False)
    for t in tracks[:2]:
        (target/t.name).hardlink_to(t)
    shutil.copyfile(source/('English-'+build.version+'.gdi'),target/'Probe.gdi')
    iso=target/'English-track03.iso'
    shutil.copyfile(source/iso.name,iso)
    assert not iso.samefile(source/iso.name)
    if movie:
        redirect(target,movie)
        print(target/'Probe.gdi')
        return target
    pos=(files[DAT][0]-45000)*2048+SIZE
    with iso.open('r+b') as f:
        f.seek(pos+0x10a)
        assert f.read(2)==b'\x1e\x40'
        f.seek(pos+0xee)
        assert struct.unpack('<8H',f.read(16))==(0x100b,0,2,0x26,0,0x1001,0,238)
        # Call the existing question as in block 025, then continue to block 002.
        f.seek(pos+0xee)
        f.write(struct.pack('<8H',0x1002,0,0x104,0x2f,0,0x100b,0,2))
    print(target/'Probe.gdi')

def redirect(target,movie):
    # Alias the introductory movie in this test copy's ISO directory only.
    assert target.resolve().parent==(work/'source').resolve()
    assert target.name.endswith('-probe-'+build.version) and movie.endswith('.SFD')
    iso=target/'English-track03.iso'
    assert not iso.samefile(build.out/iso.name)
    lba,size=directories['/CH01']
    pos=(lba-45000)*2048
    with iso.open('r+b') as f:
        f.seek(pos)
        index=directory_index(f.read(size))
        base=pos+index['PE01.SFD']
        for offset,value in zip((2,10),files[movie]):
            f.seek(base+offset)
            f.write(struct.pack('<I',value)+struct.pack('>I',value))

if __name__=='__main__':
    prepare(*sys.argv[1:])
