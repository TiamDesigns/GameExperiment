"""Score the top and bottom views. They have no ground line, so the one free choice is where to put them and at what size."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
import score as sc
from score import S, VIEWS, compare, ref
from wolf import build
from pose import ABOVE, TAIL_DOWN, apply, solve

def draw(parts, n, k, oy, sx):
    b = VIEWS[n]['box']; w, h = Image.open(f'ref/mask_{n}.png').size
    im = Image.new('L', (w, h)); dr = ImageDraw.Draw(im); cy = 880.5
    for p in parts:
        X = (p.v[:, 1] * k + oy - b[0]) * S; Y = (cy + sx * p.v[:, 0] * k - b[1]) * S
        for f in p.f: dr.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(im) > 127

def fit(parts, n):
    r = ref(n); best = (0,)
    nose = 341 if n == 'top' else 1079
    for k in (.92, .935, .95):
        for o in (-8, -4, 0, 4, 8):
            oy = nose + 322 * k + o
            m = draw(parts, n, k, oy, 1 if n == 'top' else -1)
            i = (r & m).sum() / (r | m).sum()
            if i > best[0]: best = (i, k, oy, m)
    return best

if __name__ == '__main__':
    parts = build(); res = {}
    for name, P in (('standing', None), ('posed', ABOVE)):
        q = apply(parts, *solve(**P)) if P else parts
        ds = {}
        for n in ('top', 'bottom'):
            i, k, oy, m = fit(q, n); ds[n] = m; print(name, n, 'size', round(k, 2))
        r = sc.run(q, f'rev/{sys.argv[1]}_above_{name}.png', ('top', 'bottom'), ds); print(r); res[name] = r
    q = apply(parts, *solve(**TAIL_DOWN)); r = sc.run(q, f'rev/{sys.argv[1]}_taildown.png', ('front', 'back')); print('tail down', r); res['tail_down'] = r
    json.dump(res, open(f'rev/{sys.argv[1]}_above.json', 'w'), indent=1)
