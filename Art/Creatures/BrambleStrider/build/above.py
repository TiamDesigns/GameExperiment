"""Score the overhead view with the legs sprawled, and look at the model from above. The view has no ground line, so size and place are fitted.
Usage: above.py <name>"""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
import score as sc
from pose import ABOVE, apply, solve
from strider import build


def draw(parts, k, cy):
    im = Image.new('L', Image.open('ref/mask_top.png').size)
    d = ImageDraw.Draw(im)
    for p in parts:
        X, Y = p.v[:, 0] * k + 840, cy - p.v[:, 1] * k
        for f in p.f:
            d.polygon([(X[i], Y[i]) for i in f], fill=255)
    return np.asarray(im) > 127


if __name__ == '__main__':
    parts, res = build(), {}
    posed = apply(parts, *solve(ABOVE['aim'], ABOVE['roll']))
    for name, q in (('standing', parts), ('posed', posed)):
        res[name] = sc.run(q, f'rev/{sys.argv[1]}_above_{name}.png', ('top',), {'top': draw(q, ABOVE['k'], ABOVE['cy'])})['top']
        print(name, res[name])
    json.dump(res, open(f'rev/{sys.argv[1]}_above.json', 'w'), indent=1)
    from look import scene, workbench, cam, shot, SCALE
    scene(posed); workbench()
    low = min(p.v[:, 2].min() for p in posed) * SCALE
    ims = []
    for n, az, el, c, o in (('t', 0, 89.9, (0, (ABOVE['cy'] - 840) / ABOVE['k'] * SCALE, 0), 1680 / ABOVE['k'] * SCALE), ('b', 0, 89.9, (0, -.35, 0), 1.5), ('p', 35, 25, (0, -.1, low + .8), 3.6)):
        cam(n, az, el, c, o); shot(f'/tmp/{n}.png'); ims.append(Image.open(f'/tmp/{n}.png').convert('RGB'))
    W = Image.new('RGB', (2700, 900))
    for i, a in enumerate(ims): W.paste(a, (900 * i, 0))
    W.save(f'rev/{sys.argv[1]}_above_look.png')
