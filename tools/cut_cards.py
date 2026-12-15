# Вырезает карты из сканов без потерь: один пересчёт, без промежуточного JPEG
import cv2, numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True); n = 0
for f in sys.argv[2:]:
    img = cv2.imread(f); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = (g > 110).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9,9),np.uint8))
    m = cv2.dilate(cv2.erode(m, np.ones((15,15),np.uint8)), np.ones((15,15),np.uint8))
    cs,_ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:
        rect = cv2.minAreaRect(c); (cx,cy),(w,h),a = rect
        if w*h < 400000: continue
        ar = max(w,h)/min(w,h); fill = cv2.contourArea(c)/(w*h)
        if not (1.4 < ar < 1.65 and fill > 0.93): continue
        W,H = int(round(w)), int(round(h))
        dst = np.array([[0,H],[0,0],[W,0],[W,H]],np.float32)
        M = cv2.getPerspectiveTransform(cv2.boxPoints(rect).astype(np.float32), dst)
        card = cv2.warpPerspective(img, M, (W,H), flags=cv2.INTER_LANCZOS4)
        if W > H: card = cv2.rotate(card, cv2.ROTATE_90_CLOCKWISE)
        n += 1
        im = Image.fromarray(cv2.cvtColor(card, cv2.COLOR_BGR2RGB))
        im.save(f"{out}/c{n:02d}.png")
print(n)
