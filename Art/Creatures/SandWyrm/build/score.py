"""Compare the model's outline with the sheet. In the front and side views scale and ground line are fixed: nothing is stretched or re-centred.
Usage: score.py <name>. Writes rev/<name>_outline.png and rev/<name>.json."""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
sys.path.insert(0, 'build')
S = 2688 / 2000
VIEWS = json.load(open('ref/views.json'))
AXES = dict(front=lambda v: (v[:, 0], v[:, 2]), side=lambda v: (v[:, 1], v[:, 2]), top=lambda v: (v[:, 1], -v[:, 0]))


def ref(n):
    return np.asarray(Image.open(f'ref/mask_{n}.png')) > 127


def draw(parts, n, axis=None, ground=None, k=1.0):
    """Filled outline of the model. The top view has no ground line, so its position is passed in."""
    b = VIEWS[n]['box']
    ax, g = axis if axis is not None else VIEWS[n]['axis'], ground if ground is not None else VIEWS[n]['ground']
    h, w = ref(n).shape
    Q = 3       # draw at three times the size, so sub-pixel steps count
    im = Image.new('L', (w * Q, h * Q))
    d = ImageDraw.Draw(im)
    for p in parts:
        a, c = AXES[n](p.v)
        X = (a * k + ax - b[0]) * S * Q
        Y = (g - c * k - b[1]) * S * Q
        for f in p.f:
            d.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX)) > 127


def compare(r, m):
    er, em = r & ~nd.binary_erosion(r), m & ~nd.binary_erosion(m)
    d = np.r_[nd.distance_transform_edt(~er)[em], nd.distance_transform_edt(~em)[er]] / S
    return dict(iou=round(float((r & m).sum() / (r | m).sum()), 4), missing=round(float((r & ~m).sum() / r.sum()), 4), extra=round(float((m & ~r).sum() / r.sum()), 4),
                edge_mean_u=round(float(d.mean()), 2), edge_p95_u=round(float(np.percentile(d, 95)), 1), within_3u=round(float((d <= 3).mean()), 3))


def picture(r, m, n, z=2):
    base = np.asarray(Image.open(f'ref/{n}.png').convert('L')).astype(np.float32) * .35 + 160
    o = np.stack([base] * 3, -1)
    o[r & m] = o[r & m] * .55 + np.array([120, 120, 125]) * .45
    o[r & ~m] = (225, 60, 50)
    o[m & ~r] = (50, 110, 235)
    im = Image.fromarray(o.clip(0, 255).astype(np.uint8))
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def run(sets, out):
    """sets: list of (label, view, parts, extra draw arguments)"""
    res, ims = {}, []
    for lab, n, parts, kw in sets:
        r, m = ref(n), draw(parts, n, **kw)
        res[lab] = compare(r, m)
        ims.append(picture(r, m, n))
    W = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims) + 30), 'white')
    x = 0
    for (lab, *_), i in zip(sets, ims):
        W.paste(i, (x, 30))
        ImageDraw.Draw(W).text((x + 8, 4), f"{lab}: {res[lab]['iou']:.1%}, off by {res[lab]['edge_mean_u']}u   red missing, blue extra", fill='black', font=ImageFont.load_default(18))
        x += i.width
    W.save(out)
    return res


if __name__ == '__main__':
    from pose import apply, load
    from wyrm import build
    parts = build()
    name = sys.argv[1]
    sets = [('front', 'front', parts, {}), ('side', 'side', parts, {})]
    for n, P in load().items():
        sets.append((n + ' re-posed', n, apply(parts, P), dict(axis=P['ax'], ground=P['gr'], k=P['k'])))
    r = run(sets, f'rev/{name}_outline.png')
    json.dump(r, open(f'rev/{name}.json', 'w'), indent=1)
    for k, v in r.items():
        print(k, v)
    print('tris', sum(len(f) - 2 for p in parts for f in p.f))
