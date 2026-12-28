"""Compare the model's outline with the sheet, view by view. Same scale and same ground line: nothing is stretched or re-centred."""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_erosion, distance_transform_edt
VIEWS = json.load(open('ref/views.json'))
CM = 300 / 1705     # centimetres per u at 3.0 m tall
AXIS = dict(front=0, side=1)


def ref(n):
    return np.asarray(Image.open(f'ref/mask_{n}.png')) > 127


def draw(parts, n):
    im = Image.new('L', Image.open(f'ref/mask_{n}.png').size)
    d = ImageDraw.Draw(im)
    for p in parts:
        X, Y = p.v[:, AXIS[n]] + VIEWS[n]['axis'], VIEWS[n]['ground'] - p.v[:, 2]
        for f in p.f:
            d.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(im) > 127


def edge(m):
    return m & ~binary_erosion(m)


def compare(r, m):
    er, em = edge(r), edge(m)
    d = np.r_[distance_transform_edt(~er)[em], distance_transform_edt(~em)[er]]
    return dict(iou=round(float((r & m).sum() / (r | m).sum()), 4), missing=round(float((r & ~m).sum() / r.sum()), 4), extra=round(float((m & ~r).sum() / r.sum()), 4),
                edge_mean_u=round(float(d.mean()), 2), edge_mean_cm=round(float(d.mean()) * CM, 2), edge_p95_cm=round(float(np.percentile(d, 95)) * CM, 1), within_2cm=round(float((d * CM <= 2).mean()), 3))


def picture(r, m, n):
    base = np.asarray(Image.open(f'ref/{n}.png').convert('L')).astype(np.float32) * .35 + 160
    o = np.stack([base] * 3, -1)
    o[r & m] = o[r & m] * .55 + np.array([120, 120, 125]) * .45
    o[r & ~m] = (225, 60, 50)
    o[m & ~r] = (50, 110, 235)
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))


def run(parts, out, views=('front', 'side'), draws=None):
    res, ims = {}, []
    for n in views:
        r = ref(n)
        m = draw(parts, n) if draws is None else draws[n]
        res[n] = compare(r, m)
        ims.append(picture(r, m, n))
    W = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims) + 40), 'white')
    x = 0
    for n, i in zip(views, ims):
        W.paste(i, (x, 40))
        ImageDraw.Draw(W).text((x + 8, 4), f"{n}: overlap {res[n]['iou']:.1%}, outline off by {res[n]['edge_mean_cm']} cm   red = missing, blue = extra", fill='black', font=ImageFont.load_default(24))
        x += i.width
    W.save(out)
    return res


if __name__ == '__main__':
    sys.path.insert(0, 'build')
    from strider import build
    parts = build(None if '--raw' in sys.argv else 'build/snap.json')
    r = run(parts, f'rev/{sys.argv[1]}_outline.png')
    json.dump(r, open(f'rev/{sys.argv[1]}.json', 'w'), indent=1)
    for k, v in r.items():
        print(k, v)
    print('tris', sum(len(p.f) for p in parts))
