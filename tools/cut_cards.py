import cv2, numpy as np, sys, os, math
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for f in sys.argv[2:]:
    tag = os.path.splitext(os.path.basename(f))[0]
    img = cv2.imread(f); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = (g > 185).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15,15),np.uint8))
    m = cv2.dilate(cv2.erode(m, np.ones((25,25),np.uint8)), np.ones((25,25),np.uint8))
    cs,_ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cards = []
    for c in cs:
        (cx,cy),(w,h),a = cv2.minAreaRect(c)
        if w*h < 1500000: continue
        ar = max(w,h)/min(w,h); fill = cv2.contourArea(c)/(w*h)
        if not (1.4 < ar < 1.65 and fill > 0.93): print('skip',tag,int(cx),int(cy),round(ar,2),round(fill,2)); continue
        box = cv2.boxPoints(((cx,cy),(w,h),a))
        # angle of the long edge vs horizontal, folded to (-45,45]
        best=None
        for i in range(4):
            p,q = box[i], box[(i+1)%4]; L = np.hypot(*(q-p))
            if best is None or L>best[0]: best=(L, math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])))
        ang = best[1]
        while ang > 90: ang -= 180
        while ang <= -90: ang += 180
        L, S = max(w,h), min(w,h)
        if abs(ang) > 45:   # card stands upright in the scan
            ang = ang - 90 if ang > 0 else ang + 90; L, S = S, L
        M = cv2.getRotationMatrix2D((cx,cy), ang, 1.0)
        M[0,2] += L/2 - cx; M[1,2] += S/2 - cy
        crop = cv2.warpAffine(img, M, (int(round(L)), int(round(S))), flags=cv2.INTER_LANCZOS4, borderValue=(0,0,0))
        cards.append((round(cy/700), cx, crop))
    cards.sort(key=lambda t:(t[0],t[1]))
    for k,(_,_,crop) in enumerate(cards,1):
        cv2.imwrite(f'{out}/{tag}_{k}.png', crop)
    print(tag, len(cards))
