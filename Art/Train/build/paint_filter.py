"""Turns the raw bake into brush work with a Kuwahara filter: flat dabs with crisp borders, and no bake noise."""
import sys, os, cv2, numpy as np
work, out, s, r = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.makedirs(out, exist_ok=True)
for tag in ("D", "E", "ORM"):
    p = f"{work}/{s}_{tag}_raw.png"
    if not os.path.exists(p): continue
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED); im, al = a[..., :3], a[..., 3]
    if tag == "ORM":
        im[al < 8] = (0, 230, 255)
        cv2.imwrite(f"{out}/T_Train_{s}_ORM.png", cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); continue
    if tag == "E":
        im[al < 8] = 0
        cv2.imwrite(f"{out}/T_Train_{s}_E.png", cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); continue
    im = cv2.medianBlur(im, 3)
    H = im.shape[0]; res = np.empty_like(im); band = 512; pad = 2 * r + 2
    for y in range(0, H, band):
        y0, y1 = max(0, y - pad), min(H, y + band + pad)
        f = im[y0:y1].astype(np.float32); g = f @ np.float32([.11, .59, .3])
        m, v = cv2.blur(f, (r + 1, r + 1)), cv2.blur(g * g, (r + 1, r + 1)) - cv2.blur(g, (r + 1, r + 1)) ** 2
        best = np.full(g.shape, 1e9, np.float32); o = f.copy(); h = r // 2 + r % 2
        for dy in (-h, h):
            for dx in (-h, h):
                mv, vv = np.roll(m, (dy, dx), (0, 1)), np.roll(v, (dy, dx), (0, 1))
                k = vv < best; best[k] = vv[k]; o[k] = mv[k]
        res[y:y + band] = np.clip(o[y - y0:y - y0 + min(band, H - y)], 0, 255).astype(np.uint8)
    res[al < 8] = (0x30, 0x22, 0x2c)
    cv2.imwrite(f"{out}/T_Train_{s}_D.png", res)
print(s, "ok")
