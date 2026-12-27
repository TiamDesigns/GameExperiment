"""Compare the model's outline with the sheet, view by view. Same scale and same ground line: nothing is stretched or re-centred.
The front view is scored with the tail swung aside, the way the drawing holds it."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, 'build')
Z = 3
VIEWS = json.load(open('ref/views.json'))
PROJ = dict(front=lambda v: (v[:, 0], v[:, 2]), side=lambda v: (v[:, 1], v[:, 2]))


def ref(n):
    return np.asarray(Image.open(f'ref/mask_{n}.png')) > 127


def to_px(v, n):
    a, c = PROJ[n](v)
    b = VIEWS[n]['box']
    return np.stack([(a + VIEWS[n]['axis'] - b[0]) * Z, (VIEWS[n]['ground'] - c - b[1]) * Z], 1)


def fill(polys, size):
    im = Image.new('L', size)
    d = ImageDraw.Draw(im)
    for X, faces in polys:
        P = [tuple(p) for p in X]
        for f in faces:
            d.polygon([P[i] for i in f], fill=255)
    return np.asarray(im) > 127


def draw(parts, n):
    return fill([(to_px(p.v, n), p.f) for p in parts], Image.open(f'ref/mask_{n}.png').size)


def edge(m):
    return m & ~ndimage.binary_erosion(m, border_value=1)


def compare(r, m):
    er, em = edge(r), edge(m)
    d = np.r_[ndimage.distance_transform_edt(~er)[em], ndimage.distance_transform_edt(~em)[er]] / Z
    return dict(iou=round(float((r & m).sum() / (r | m).sum()), 4), missing=round(float((r & ~m).sum() / r.sum()), 4), extra=round(float((m & ~r).sum() / r.sum()), 4),
                edge_mean_u=round(float(d.mean()), 2), edge_p95_u=round(float(np.percentile(d, 95)), 1))


def picture(r, m, n):
    base = np.asarray(Image.open(f'ref/{n}.png').convert('L')).astype(np.float32) * .35 + 160
    o = np.stack([base] * 3, -1)
    o[r & m] = o[r & m] * .55 + np.array([120, 120, 125]) * .45
    o[r & ~m] = (225, 60, 50)
    o[m & ~r] = (50, 110, 235)
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))


def posed(parts):
    from pose import apply, solve
    from poses import TAIL_SWUNG
    return dict(front=apply(parts, *solve(**TAIL_SWUNG)), side=parts)


def run(parts, out):
    res, ims = {}, []
    P = posed(parts)
    for n in ('front', 'side'):
        r, m = ref(n), draw(P[n], n)
        res[n] = compare(r, m)
        ims.append(picture(r, m, n))
    W = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims) + 40), 'white')
    x = 0
    for n, i in zip(res, ims):
        W.paste(i, (x, 40))
        ImageDraw.Draw(W).text((x + 8, 6), f"{n}: overlap {res[n]['iou']:.1%}, outline off by {res[n]['edge_mean_u']}u   red = missing, blue = extra", fill='black', font=ImageFont.load_default(24))
        x += i.width
    W.save(out)
    return res


if __name__ == '__main__':
    from wyvern import build
    name = sys.argv[1]
    parts = build(None if '--raw' in sys.argv else 'build/snap.json')
    r = run(parts, f'rev/{name}_outline.png')
    json.dump(r, open(f'rev/{name}.json', 'w'), indent=1)
    for k, v in r.items():
        print(k, v)
    print('tris', sum(len(p.f) for p in parts))
