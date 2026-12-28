"""Compare the model's outline with the sheet, view by view, in the pose that view is drawn in.
Two scores: the solid body alone, and body plus see-through smoke. Same scale and same ground line in front, side and back: nothing is stretched.
Usage: score.py <name> [--raw]"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, 'build')
from pose import VIEW_POSE, apply, load
from wraith import build

S = 2688 / 2000
PAD = 60          # pixels of empty paper added around each view, so parts that stick out are counted
VIEWS = json.load(open('ref/views.json'))
ALL = ('front', 'side', 'back', 'top', 'bottom')
# The top and bottom views have no ground line, so their size and position were fitted once: scale, column, row (u on the sheet)
ABOVE = dict(top=(1.0, 700, 881), bottom=(1.0, 1430, 881))
if __import__('os').path.exists('build/above_fit.json'):
    ABOVE = json.load(open('build/above_fit.json'))


def project(v, n):
    b = VIEWS[n]['box']
    if n in ABOVE:
        k, ox, oy = ABOVE[n]
        return (v[:, 1] * k + ox - b[0]) * S + PAD, (oy + (1 if n == 'bottom' else -1) * v[:, 0] * k * -1 - b[1]) * S + PAD
    a = dict(front=v[:, 0], back=-v[:, 0], side=v[:, 1])[n]
    return (a + VIEWS[n]['axis'] - b[0]) * S + PAD, (VIEWS[n]['ground'] - v[:, 2] - b[1]) * S + PAD


def is_smoke(p):
    return p.name.startswith(('smoke', 'fleck'))


REF = {}


def ref(n, solid=True):
    k = (n, solid)
    if k not in REF:
        REF[k] = np.pad(np.asarray(Image.open(f'ref/{"mask" if solid else "all"}_{n}.png')) > 127, PAD)
    return REF[k]


def draw(parts, n, solid=True):
    h, w = ref(n).shape
    im = Image.new('L', (w, h))
    d = ImageDraw.Draw(im)
    for p in parts:
        if solid and is_smoke(p):
            continue
        P = np.stack(project(p.v, n), 1)
        for f in p.f:
            d.polygon([tuple(P[i]) for i in f], fill=255)
    return np.asarray(im) > 127


def edge(m):
    return m & ~ndimage.binary_erosion(m, border_value=1)


def compare(r, m):
    a, b = ndimage.distance_transform_edt(~edge(r))[edge(m)] / S, ndimage.distance_transform_edt(~edge(m))[edge(r)] / S
    d = np.r_[a, b]
    return dict(iou=round(float((r & m).sum() / (r | m).sum()), 4), missing=round(float((r & ~m).sum() / r.sum()), 4), extra=round(float((m & ~r).sum() / r.sum()), 4),
                edge_mean_u=round(float(d.mean()), 2), within_4u=round(float((d <= 4).mean()), 3))


def picture(r, m, n):
    base = np.pad(np.asarray(Image.open(f'ref/{n}.png').convert('L')), PAD, mode='edge').astype(np.float32) * .35 + 160
    o = np.stack([base] * 3, -1)
    o[r & m] = o[r & m] * .55 + np.array([120, 120, 125]) * .45
    o[r & ~m] = (225, 60, 50)
    o[m & ~r] = (50, 110, 235)
    return Image.fromarray(o[PAD - 24:24 - PAD, PAD - 24:24 - PAD].clip(0, 255).astype(np.uint8))


def run(parts, poses, out, views=ALL):
    res, ims = {}, []
    posed = {k: apply(parts, p) for k, p in poses.items()}
    for n in views:
        q = posed[VIEW_POSE[n]]
        r, m = ref(n), draw(q, n)
        res[n] = compare(r, m)
        res[n]['iou_with_smoke'] = compare(ref(n, False), draw(q, n, False))['iou']
        ims.append(picture(r, m, n))
    if out:
        W = Image.new('RGB', (sum(i.width for i in ims[:3]), 30 + ims[0].height + 30 + max([i.height for i in ims[3:]] or [0])), 'white')
        x, y = 0, 30
        f = ImageFont.load_default(18)
        for j, (n, i) in enumerate(zip(views, ims)):
            if j == 3:
                x, y = 0, 60 + ims[0].height
            W.paste(i, (x, y))
            ImageDraw.Draw(W).text((x + 8, y - 26), f"{n}: body {res[n]['iou']:.1%}, with smoke {res[n]['iou_with_smoke']:.1%}, off by {res[n]['edge_mean_u']}u   red = missing, blue = extra", fill='black', font=f)
            x += i.width
        W.save(out)
    return res


if __name__ == '__main__':
    parts = build(None if '--raw' in sys.argv else 'build/snap.json')
    r = run(parts, load(), f'rev/{sys.argv[1]}_outline.png')
    json.dump(r, open(f'rev/{sys.argv[1]}.json', 'w'), indent=1)
    for k, v in r.items():
        print(k, v)
    print('tris', sum(len(p.f) for p in parts), 'bones used', len({b for p in parts for w in p.w for b in w}))
