"""Cut the three views of monster 02 out of the four-monster sheet. One u = one pixel of the 2688 px wide sheet."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

V = dict(front=dict(box=[1385, 420, 1805, 738], axis=1594.25, ground=720.5), side=dict(box=[1810, 420, 2245, 738], axis=2045, ground=720.5),
         top=dict(box=[2235, 322, 2608, 724], axis=2426, ground=560))


def grow(m, r):
    out = m.copy()
    for k in range(1, r + 1):
        out[k:] |= m[:-k]; out[:-k] |= m[k:]
    return out


def region(free, seeds):
    im = Image.fromarray((free * 255).astype(np.uint8)).convert('L')
    for s in seeds:
        if im.getpixel(s) == 255:
            ImageDraw.floodfill(im, s, 128)
    return np.asarray(im) == 128


if __name__ == '__main__':
    sheet = Image.open('ref/sheet.jpg').convert('RGB')
    tiles = []
    for n, v in V.items():
        c = sheet.crop(v['box']); a = np.asarray(c).astype(int); h, w = a.shape[:2]
        paper = np.median(np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3)]), 0)
        ink = np.abs(a - paper).max(-1) > 24
        # The guide lines are 1 to 2 px tall: drop anything thinner than 4 px vertically unless it touches solid drawing
        core = ~grow(~ink, 2)
        solid = grow(core, 2) & ink
        out = region(~solid, [(x, y) for x in range(0, w, 7) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 7) for x in (0, w - 1)])
        m = ~out
        # Paper showing through gaps that the outline closes off, such as inside a pincer
        hole = m & ~solid & (np.abs(a - paper).max(-1) < 14)
        done = np.zeros_like(hole)
        for y, x in np.argwhere(hole):
            if hole[y, x] and not done[y, x]:
                r = region(hole & ~done, [(int(x), int(y))]); done |= r
                if r.sum() > 25:
                    m = m & ~(grow(r, 3) & (np.abs(a - paper).max(-1) < 60)); print(n, 'gap', int(x), int(y), int(r.sum()))
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127     # smooths the comb left by the guide lines
        Image.fromarray((m * 255).astype(np.uint8)).save(f'ref/mask_{n}.png'); c.save(f'ref/{n}.png'); tiles.append(Image.fromarray((m * 255).astype(np.uint8)))
        yy, xx = np.nonzero(m); print(n, w, h, 'x', xx.min(), xx.max(), 'y', yy.min(), yy.max())
    json.dump(V, open('ref/views.json', 'w'))
    s = Image.new('L', (sum(t.width for t in tiles), 402), 90); x = 0
    for t in tiles: s.paste(t, (x, 0)); x += t.width
    s.save('rev/masks.png')
