"""Cut the three Bramble Strider views out of the four-monster sheet as clean mattes.
Units: "u" is a quarter of a pixel of the 2688 px sheet, so every view is worked on at four times its drawn size."""
import json
import numpy as np
from PIL import Image
from scipy import ndimage
im = Image.open('ref/sheet_full.jpg').convert('RGB')
# view: box in sheet pixels, axis column (u inside the box), ground row (u inside the box)
V = dict(front=((130, 950, 400, 1410), 534, 1775), side=((510, 950, 800, 1410), 640, 1775), top=((860, 970, 1280, 1390), 840, None))
for n, (b, ax, g) in V.items():
    a = np.asarray(im.crop(b)).astype(np.float32).copy()
    h, w = a.shape[:2]
    # The sheet's horizontal guide lines run behind the figure: find them at the crop's edges and bridge those rows
    e = np.r_['1', a[:, :12], a[:, -12:]].mean((1, 2))
    rows = [y for y in range(3, h - 3) if e[y] < np.median(e[max(0, y - 12):y + 13]) - 5]
    for y0 in sorted(rows):
        lo, hi = y0, y0
        while lo in rows: lo -= 1
        while hi in rows: hi += 1
        t = (y0 - lo) / (hi - lo)
        fill = a[lo] * (1 - t) + a[hi] * t
        faint = np.abs(a[y0] - fill).max(-1) < 75       # leave the figure's own dark lines alone
        a[y0][faint] = fill[faint]
    c = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    c4 = c.resize((w * 4, h * 4), 3)
    A = np.asarray(c4).astype(np.float32)
    yy, xx = np.mgrid[0:h * 4, 0:w * 4]
    bd = np.zeros((h * 4, w * 4), bool); bd[:20] = bd[-20:] = 1; bd[:, :20] = bd[:, -20:] = 1
    K = np.c_[np.ones(bd.sum()), xx[bd], yy[bd]]
    bg = np.stack([(lambda k: k[0] + k[1] * xx + k[2] * yy)(np.linalg.lstsq(K, A[bd][:, i], rcond=None)[0]) for i in range(3)], -1)
    d = np.abs(A - bg).max(-1)
    m = d > 45
    # Paper is what connects to the edge, plus enclosed paper-coloured pockets of a real size (gaps between bones)
    L, k = ndimage.label(~m)
    ids = np.arange(k + 1)
    area, tone = ndimage.sum(~m, L, ids), ndimage.mean(d, L, ids)
    paper = (area > 150) & (tone < 32); paper[0] = False; paper[L[0, 0]] = True
    M = ~paper[L]
    # keep only the figure, not stray marks
    L, k = ndimage.label(M); M = L == ndimage.sum(M, L, np.arange(k + 1)).argmax()
    Image.fromarray((M * 255).astype(np.uint8)).save(f'ref/mask_{n}.png'); c4.save(f'ref/{n}.png')
    ys, xs = np.nonzero(M); print(n, c4.size, 'rows', rows, 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
json.dump({n: dict(axis=ax, ground=g) for n, (b, ax, g) in V.items()}, open('ref/views.json', 'w'))
