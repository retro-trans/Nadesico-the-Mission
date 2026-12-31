"""Emit commands for muted Flycast from the first Earth VMU save."""
from pathlib import Path
import sys
from briefing import dialogue, press


def earth():
    for route in ('continue.txt', 'map-save.txt'):
        print(Path(__file__).with_name(route).read_text().strip())
    print('advance 80')
    press(60)
    print('press UP 5\nadvance 30\npress UP 5\nadvance 30')
    press(30, 'RIGHT')
    press(180)
    dialogue(138)
    print('advance 290\nshot')
    press(135, count=3)
    print('save 3')
    dialogue(84)
    print('save 4')
    for _ in range(10):
        print('advance 210\nshot')
    print('save 5')
    dialogue(120)
    print('advance 260\nshot\nsave 6')


def signal():
    """Load the save at Point 816, then approach the Tulip from the east."""
    print(Path(__file__).with_name('continue.txt').read_text().strip())
    press(220, count=6)
    print('save 1')
    for delay in (200,160,90):
        press(delay)
    print('press UP 5\nadvance 40\npress UP 5\nadvance 40\npress UP 5\nadvance 40')
    press(40, 'RIGHT', 2, 2)
    press(250)
    print('advance 300\nshot\nsave 2')
    press(85)
    press(40, 'UP', 3, 3)
    press(240)
    print('advance 360\nshot\nsave 3')
    dialogue(84)
    print('save 4\npress A 5\nadvance 70')
    press(40,'UP',2,2)
    press(240)
    print('advance 270\nshot\nsave 5')
    dialogue(132)
    print('advance 210\nshot\nsave 6')


def repair():
    """Load the Earth save after the Tulip battle, then repair the Nadesico-B."""
    print(Path(__file__).with_name('continue.txt').read_text().strip())
    press(220, count=6)
    print('save 1\npress A 5\nadvance 210\npress A 5\nadvance 180')
    press(60,'DOWN')
    press(130)
    press(280)
    print('advance 240\nshot')
    press(210,count=2)
    print('save 2')
    press(200,count=6)
    print('advance 450\nshot\nsave 3')


def leave():
    """From test132, request repairs and take leave to find Hikaru."""
    repair()
    press(200)
    press(130,'B')
    press(60,'DOWN',2,2)
    press(330)
    press(540)
    print('save 4')
    press(180,count=9)
    print('advance 600\nshot')
    dialogue(72)
    print('advance 300\nshot\nsave 5')
    # Leave the Talk carousel, call Hikaru and open the ship map.
    press(85,'B')
    press(50,'DOWN')
    press(420)
    press(210)
    press(50,'DOWN')
    press(410)
    print('save 6')
    press(40,'DOWN',5,5)
    press(570)
    press(500)
    press(470)
    # Crew Quarters, Saburota's room, Talk.
    press(40,'DOWN',3,3)
    press(530)
    press(250,count=3)
    press(240,count=3)
    print('save 7')
    press(65,'DOWN')
    press(240)
    press(60,'DOWN')
    press(180)
    press(55,'UP')
    press(620)
    press(210)
    press(250)
    print('save 8')
    dialogue(108)
    print('advance 310\nshot')
    dialogue(36)
    print('save 9')
    press(53,count=18)


if __name__ == '__main__':
    if '--leave' in sys.argv:
        leave()
    elif '--repair' in sys.argv:
        repair()
    elif '--signal' in sys.argv:
        signal()
    else:
        earth()
