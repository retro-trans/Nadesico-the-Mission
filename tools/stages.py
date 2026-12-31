"""Inspect battle maps as tiled in the game using the original stage index."""
from disc import files, get, work
import struct
from PIL import Image
from pvr import rgba


def layouts():
    for path in files:
        if '/STAGE' not in path or not path.endswith('.DAT'):
            continue
        data = get(path)
        _, w, h, side, columns, rows = struct.unpack_from('<6I', data)
        assert (side, columns, rows) == (48, 21, 10)
        assert len(data) == 24 + w*h*5
        indices = struct.unpack_from(f'<{w*h}I', data, 24)
        assert max(indices) < columns*rows
        yield path[:-4], w, h, side, columns, indices


def assemble(layout, texture):
    _, w, h, side, columns, indices = layout
    sheet = rgba(texture)
    result = Image.new('RGB', (w*side, h*side))
    for i, tile in enumerate(indices):
        x, y = tile % columns * side, tile // columns * side
        result.paste(sheet.crop((x, y, x+side, y+side)),
                     (i % w * side, i // w * side))
    return result


if __name__ == '__main__':
    with (work/'output/English-track03.iso').open('rb') as disc:
        for layout in layouts():
            name = layout[0]
            lba, size = files[name+'.PVR']
            disc.seek((lba-45000)*2048)
            texture = disc.read(size)
            assert len(texture) == size
            out = work/'source'/(name[1:].replace('/', '_')+'-map.png')
            assemble(layout, texture).save(out)
            print(out.name)
