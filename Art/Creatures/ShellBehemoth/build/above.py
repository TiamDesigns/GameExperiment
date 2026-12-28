"""Score the top view. It has no scale line of its own, so size and position along the body are fitted; the pose comes from fit_pose.py."""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
import score as sc
from score import VIEWS, ref
from behemoth import build
from pose import ABOVE, apply, solve


def draw(parts, k, oy):
    b = VIEWS['top']['box']; w, h = Image.open('ref/mask_top.png').size
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for p in parts:
        X, Y = p.v[:, 0] * k + VIEWS['top']['axis'] - b[0], p.v[:, 1] * k + oy
        for f in p.f: d.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(im) > 127


def fit(parts):
    r = ref('top'); best = (0,)
    for k in np.arange(.72, .86, .01):
        for oy in range(226, 252, 2):
            m = draw(parts, k, oy); i = (r & m).sum() / (r | m).sum()
            if i > best[0]: best = (i, round(float(k), 3), oy, m)
    return best


if __name__ == '__main__':
    parts = build(); res = {}
    for name, P in (('standing', dict(aim={})), ('posed', ABOVE)):
        q = apply(parts, *solve(**P)); i, k, oy, m = fit(q)
        r = sc.run(q, f'rev/{sys.argv[1]}_above_{name}.png', ('top',), {'top': m}); r['top'].update(size=k, oy=oy); print(name, r); res[name] = r
    json.dump(res, open(f'rev/{sys.argv[1]}_above.json', 'w'), indent=1)
