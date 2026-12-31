"""Check the 640x480 BB repair screen against the packed panel on disc."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from disc import files, work
from pvr import rgba


def check(path):
    lba, size = files['/BB.PVR']
    with (work/'output/English-track03.iso').open('rb') as disc:
        disc.seek((lba-45000)*2048)
        panel = np.asarray(rgba(disc.read(size)).convert('RGB'))
    shot = np.asarray(Image.open(path).convert('RGB'))
    assert shot.shape == (480,640,3)
    # The native panel begins at (188,92). The duration is a second sprite.
    def lettering(rgb):
        return (rgb[:,:,1] > 110) & (rgb[:,:,2] > 110)
    reference = lettering(panel[186:204,210:293])
    actual = lettering(shot[278:296,398:481])
    assert reference.any() and actual.any()
    x = int(np.where(reference)[1].max())
    last = int(np.where(actual)[1].max())
    print('Last source and displayed columns',398+x,398+last)
    assert abs(last-x) <= 1 and last+398 < 474
    tail = reference[:,x-5:x+1]
    visible = actual[:,x-5:x+1]
    score = (tail & visible).sum() / tail.sum()
    print('Terminal glyph coverage',round(score,3))
    assert score > .8
    # Durations are white. Repairing uses amber instead.
    duration = shot[278:296,485:586]
    assert ((duration[:,:,0]>170) & (duration[:,:,1]>110)).sum() > 60


if __name__ == '__main__':
    check(Path(sys.argv[1]))
