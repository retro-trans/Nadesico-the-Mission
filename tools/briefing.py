"""Emit muted Flycast replay commands, starting at auto.txt slot 3."""


def press(delay, button='A', count=1, interval=1):
    for i in range(count):
        print(f'press {button} 5\nadvance {delay}')
        if (i+1) % interval == 0:
            print('shot')


def dialogue(pages):
    press(53, count=pages, interval=6)


if __name__ == '__main__':
    print('advance 80\nload 3\nadvance 1300\nshot')
    press(180, count=9)
    dialogue(90)
    print('advance 160\nshot')
    press(95)
    dialogue(132)
    for key, wait in [('LEFT',35), ('A',65), ('UP',45), ('A',160), ('B',120), ('A',160)]:
        press(wait, key)
    dialogue(360)
    press(90, 'B')
    for delay, count in [(85,14), (140,11), (80,10), (120,1)]:
        press(delay, count=count)
    print('advance 180')
    press(125, 'B')
    print('press DOWN 5\nadvance 30')
    press(175)
    dialogue(36)
    print('advance 210\nshot')
    press(30, 'DOWN', count=2, interval=2)
    press(160)
    dialogue(120)
    print('save 8')
    dialogue(54)
    print('press B 5\nadvance 50\npress RIGHT 5\nadvance 35')
    press(80)
    press(60)
    print('press UP 5\nadvance 30\npress UP 5\nadvance 30')
    press(30,'RIGHT')
    press(180)
    dialogue(138)
    print('advance 290\nshot')
    press(135, count=3)
    print('save 9')
    press(135, count=10)
