# Делает картинки колоды для сайта из вырезанных карт.
# python3 make_deck.py ПАПКА_САЙТА рубашка.png карта1.png карта2.png ...
# Для каждой карты: NN.webp (маленькая, для стола) и NN-big.webp (большая, для увеличения)
import sys, os
from PIL import Image, ImageDraw, ImageFilter
out, back, *cards = sys.argv[1:]
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.endswith('.webp'): os.remove(os.path.join(out, f))
def prep(src, top=0):
    im = Image.open(src).convert('RGB'); w,h = im.size
    k = max(4, round(w*0.006))                       # срезаем полоску фона по краю
    im = im.crop((k, k+top, w-k, h-k))
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2))
    w,h = im.size
    m = Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1), radius=int(w*2*0.06), fill=255)
    im.putalpha(m.resize((w,h), Image.LANCZOS)); return im
def small(im, name):
    w,h = im.size; im.resize((500, round(500*h/w)), Image.LANCZOS).save(f'{out}/{name}.webp', quality=88, method=6)
small(prep(back), 'back')
for i, src in enumerate(cards, 1):
    top = 0
    if '@top' in src: src, top = src.split('@top'); top = int(top)
    im = prep(src, top); n = f'{i:02d}'
    small(im, n); im.save(f'{out}/{n}-big.webp', quality=90, method=6)
print(len(cards), 'cards')
