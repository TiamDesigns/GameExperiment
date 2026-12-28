"""Cut the five views out of the sheet. Two mattes per view: the solid body, and body plus the see-through smoke wisps.
Units: "u" = one pixel of the sheet scaled to 2000 wide."""
import json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
S = 2688 / 2000
im = Image.open('ref/sheet.jpg').convert('RGB')
# view: box (u), axis column (u), ground row (u)
V = dict(front=((70, 165, 605, 655), 337.5, 636), side=((672, 165, 1372, 655), 1020, 641), back=((1405, 165, 1932, 655), 1667.5, 636),
         top=((330, 700, 985, 1062), None, None), bottom=((1070, 700, 1725, 1062), None, None))
GRID_Y, GRID_X = (182, 432, 636), (656, 1312)


def fill(line):
    """Close only the holes that never reach the paper outside. Paper seen between fingers or strands is handled by the colour test."""
    return ndimage.binary_fill_holes(line)


def drop_small(m, least):
    lab, k = ndimage.label(m)
    size = np.bincount(lab.ravel()); size[0] = 0
    return (size >= least)[lab], sorted(size)[::-1]


if __name__ == '__main__':
    for n, (b, ax, g) in V.items():
        c = im.crop([round(v * S) for v in b]); a = np.asarray(c).astype(np.int16); h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]; bd = np.zeros((h, w), bool); bd[:6] = bd[-6:] = 1; bd[:, :6] = bd[:, -6:] = 1
        A = np.c_[np.ones(bd.sum()), xx[bd], yy[bd]]
        bg = np.stack([(lambda k: k[0] + k[1] * xx + k[2] * yy)(np.linalg.lstsq(A, a[bd][:, i], rcond=None)[0]) for i in range(3)], -1)
        d = np.abs(a - bg).max(-1); lum = a.mean(-1)
        for lim, tag in ((26, 'all'), (105, 'solid')):
            m = d > lim
            for q in GRID_Y:        # the sheet's thin grid lines are not part of the drawing
                r = round((q - b[1]) * S)
                if 6 < r < h - 6:
                    up, dn = m[r - 5], m[r + 5]
                    for k in range(-4, 5): m[r + k] &= (up | dn) if tag == 'solid' else (up & dn)
            for q in GRID_X:
                r = round((q - b[0]) * S)
                if 6 < r < w - 6:
                    up, dn = m[:, r - 5].copy(), m[:, r + 5].copy()
                    for k in range(-4, 5): m[:, r + k] &= up & dn
            if n == 'side': m[int((235 - b[1]) * S):int((320 - b[1]) * S), int((1135 - b[0]) * S):] = 0       # caption
            if n == 'back': m[int((235 - b[1]) * S):int((320 - b[1]) * S), :int((1442 - b[0]) * S)] = 0
            if tag == 'solid':      # eyes and glowing slits are brighter than the ink but sit inside it; gaps showing paper stay open
                m = m | (fill(m) & (d > 40))
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 0
            m, p = drop_small(m, 3000 if tag == 'solid' else 60)
            Image.fromarray((m * 255).astype(np.uint8)).save(f'ref/{"mask" if tag == "solid" else "all"}_{n}.png'); print(n, tag, p[:12])
        c.save(f'ref/{n}.png')
    json.dump({n: dict(box=b, axis=ax, ground=g) for n, (b, ax, g) in V.items()}, open('ref/views.json', 'w'))
    W = Image.new('RGB', (2660, 1200), 'white'); x = y = 0
    for n in V:
        r = np.asarray(Image.open(f'ref/{n}.png')); s = np.asarray(Image.open(f'ref/mask_{n}.png')) > 0; t = np.asarray(Image.open(f'ref/all_{n}.png')) > 0
        o = np.full(r.shape, 255, np.uint8); o[t] = (90, 200, 120); o[s] = (r[s] * .5 + 60).astype(np.uint8)
        q = Image.fromarray(o)
        if x + q.width > 2660: x, y = 0, 670
        W.paste(q, (x, y)); x += q.width
    W.save('rev/masks.png')
