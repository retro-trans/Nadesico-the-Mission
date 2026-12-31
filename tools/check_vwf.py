"""Compare native 640x480 Flycast captures from battle.txt + auto.txt with the font."""
import sys
from pathlib import Path
from PIL import Image
import font


def columns(text, size, left):
    advances, packed = font.font(size)
    result = set()
    stride = size * size // 2
    for c in text:
        start = (ord(c) - 32) * stride
        for i in range(size * size):
            alpha = packed[start + i // 2] >> (0 if i % 2 else 4)
            if (alpha & 15) >= 8:
                result.add(left + i % size)
        left += advances[font.code(c) - 64]
    return result


def check(folder,offset=0,attack=False,team=False):
    samples = [
        (22, 'Explain Captain Mode', 24, 116, 130, 520),
        (25, 'Raising Distortion Field.', 24, 138, 375, 530),
        (26, 'Impact Laser', 16, 324, 305, 511),
    ]
    if attack:
        # Some boots enter combat directly before the Captain Mode menu.
        samples = [
            (20, 'It looks like just one Katonbo.', 24, 138, 347, 520),
            (21, 'Impact Laser', 16, 124, 59, 270),
            (21, 'Drone', 16, 60, 140, 155),
            (21, 'Katonbo', 16, 52, 160, 155),
        ]
    if team:
        samples = [
            (15, 'Shoulder Missile', 16, 124, 59, 285),
            (22, 'Arm Punch', 16, 124, 59, 285),
            (26, 'Rapid Rifle', 16, 124, 59, 285),
            (26, 'Air Frame', 16, 52, 160, 182),
            (26, 'Impact Laser', 16, 324, 305, 511),
            (26, 'Katonbo', 16, 296, 408, 400),
        ]
    for frame, text, size, x, y, end in samples:
        image = Image.open(folder / f'frame-{frame+offset:04d}.png').convert('RGB')
        assert image.size == (640, 480)
        expected = columns(text, size, x)
        observed = {a for a in range(x, end)
                    if any(min(image.getpixel((a, b))[:2]) > 155
                           for b in range(y, y + size - 1))}
        assert observed, text
        difference = len(expected ^ observed) / len(expected)
        print(frame, text, 'right edge', max(expected), max(observed),
              'column difference', f'{difference:.1%}')
        # Allow filtered edges on the 4-bit alpha glyphs.
        assert abs(max(observed) - max(expected)) <= 2 and difference <= .2, text


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('offset',type=int,nargs='?',default=0)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--attack',action='store_true')
    group.add_argument('--team',action='store_true')
    check(**vars(parser.parse_args()))
