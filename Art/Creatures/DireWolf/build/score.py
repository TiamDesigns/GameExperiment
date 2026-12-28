"""Compare the model's outline with the sheet, view by view. Same scale and same ground line: nothing is stretched or re-centred."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
S = 2688 / 2000
VIEWS = json.load(open('ref/views.json'))
PROJ = dict(front=lambda v: (v[:, 0], v[:, 2]), back=lambda v: (-v[:, 0], v[:, 2]), side=lambda v: (v[:, 1], v[:, 2]))


def ref(n):
    m = np.asarray(Image.open(f'ref/mask_{n}.png')) > 127
    m = m.copy()
    b = VIEWS[n]['box']
    if n == 'side':     # erase the "LOW-POLYGON MESH" caption beside the drawing
        m[int((235 - b[1]) * S):int((320 - b[1]) * S), int((1165 - b[0]) * S):] = 0
    if n == 'back':
        m[int((235 - b[1]) * S):int((320 - b[1]) * S), :int((1430 - b[0]) * S)] = 0
    return m


def draw(parts, n, proj=None, size=None, org=None):
    b = VIEWS[n]['box']
    w, h = Image.open(f'ref/mask_{n}.png').size
    im = Image.new('L', (w, h))
    d = ImageDraw.Draw(im)
    for p in parts:
        a, c = PROJ[n](p.v)
        X = (a + VIEWS[n]['axis'] - b[0]) * S
        Y = (VIEWS[n]['ground'] - c - b[1]) * S
        for f in p.f:
            d.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(im) > 127


def edge(m):
    e = m.copy()
    e[1:-1, 1:-1] = m[1:-1, 1:-1] & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
    return e


def dist_to(m):
    """Distance in pixels from every pixel to the nearest true pixel (exact, by scanning rows then columns)."""
    h, w = m.shape
    INF = 1e6
    g = np.where(m, 0, INF).astype(np.float32)
    for i in range(1, h):
        g[i] = np.minimum(g[i], g[i - 1] + 1)
    for i in range(h - 2, -1, -1):
        g[i] = np.minimum(g[i], g[i + 1] + 1)
    out = np.full_like(g, INF)
    g2 = g * g
    for k in range(-60, 61):
        a, b = max(0, k), min(w, w + k)
        out[:, a - k if k > 0 else -k:(b - k)] = np.minimum(out[:, a - k if k > 0 else -k:(b - k)], g2[:, a:b] + k * k)
    return np.sqrt(out)


def compare(r, m):
    iou = (r & m).sum() / (r | m).sum()
    er, em = edge(r), edge(m)
    a, b = dist_to(er)[em] / S, dist_to(em)[er] / S
    d = np.r_[a, b]
    return dict(iou=round(float(iou), 4), missing=round(float((r & ~m).sum() / r.sum()), 4), extra=round(float((m & ~r).sum() / r.sum()), 4),
                edge_mean_u=round(float(d.mean()), 2), edge_p95_u=round(float(np.percentile(d, 95)), 1), within_4u=round(float((d <= 4).mean()), 3))


def picture(r, m, n):
    base = np.asarray(Image.open(f'ref/{n}.png').convert('L')).astype(np.float32) * .35 + 160
    o = np.stack([base] * 3, -1)
    o[r & m] = o[r & m] * .55 + np.array([120, 120, 125]) * .45
    o[r & ~m] = (225, 60, 50)
    o[m & ~r] = (50, 110, 235)
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))


def run(parts, out, views=('front', 'side', 'back'), draws=None):
    res, ims = {}, []
    for n in views:
        r = ref(n)
        m = draw(parts, n) if draws is None else draws[n]
        res[n] = compare(r, m)
        ims.append(picture(r, m, n))
    W = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims) + 30), 'white')
    x = 0
    f = ImageFont.load_default(18)
    for n, i in zip(views, ims):
        W.paste(i, (x, 30))
        ImageDraw.Draw(W).text((x + 8, 4), f"{n}: overlap {res[n]['iou']:.1%}, outline off by {res[n]['edge_mean_u']}u on average   red = missing, blue = extra", fill='black', font=f)
        x += i.width
    W.save(out)
    return res


if __name__ == '__main__':
    import sys
    sys.path.insert(0, 'build')
    from wolf import build
    parts = build(None if '--raw' in sys.argv else 'build/snap.json')
    name = sys.argv[1]
    r = run(parts, f'rev/{name}_outline.png')
    json.dump(r, open(f'rev/{name}.json', 'w'), indent=1)
    for k, v in r.items():
        print(k, v)
    print('tris', sum(len(p.f) for p in parts))
