# Делает картинки колоды для сайта из вырезанных карт (см. cut_cards.py).
#
#   python3 make_deck.py ПАПКА_САЙТА СПИСОК.txt
#
# В СПИСКЕ каждая строка: файл-карты  имя  поворот
#   поворот: left (на 90° против часовой), right (по часовой), none
#   например:  cut/s1_1.png  7-kresti  left
#
# Для каждой карты получится:
#   имя.webp      — маленькая, для стола (500 точек в ширину)
#   имя-big.webp  — большая, для увеличения (в полном размере скана)
# Рубашку называйте rubashka.
import sys, os
from PIL import Image, ImageDraw, ImageFilter

out, listfile = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.endswith('.webp'): os.remove(os.path.join(out, f))

ROT = {'left': Image.Transpose.ROTATE_90, 'right': Image.Transpose.ROTATE_270}

def prep(src, rot):
    im = Image.open(src).convert('RGB')
    if rot in ROT: im = im.transpose(ROT[rot])
    w, h = im.size
    k = max(4, round(w * 0.006))                      # срезаем полоску фона по краю
    im = im.crop((k, k, w - k, h - k))
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2))
    w, h = im.size
    m = Image.new('L', (w * 2, h * 2), 0)             # скруглённые уголки
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=int(w * 2 * 0.06), fill=255)
    im.putalpha(m.resize((w, h), Image.LANCZOS))
    return im

n = 0
for line in open(listfile, encoding='utf-8'):
    line = line.split('#')[0].strip()
    if not line: continue
    src, name, rot = line.split()
    im = prep(src, rot)
    w, h = im.size
    im.resize((500, round(500 * h / w)), Image.LANCZOS).save(f'{out}/{name}.webp', quality=88, method=6)
    if name != 'rubashka':
        im.save(f'{out}/{name}-big.webp', quality=90, method=6)
    n += 1
print(n, 'картинок')
