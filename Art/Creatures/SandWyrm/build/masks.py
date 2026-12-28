"""Cut monster 01's three views out of the sheet as clean mattes. "u" is one pixel of the sheet scaled to 2000 px wide."""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as nd

S = 2688 / 2000
im = Image.open('ref/sheet.jpg').convert('RGB')
# box, column that is x = 0 (front) or y = 0 (side), ground row. The top view has neither, so it is fitted later.
V = dict(front=((64, 285, 292, 548), 166, 538), side=((272, 285, 856, 548), 480, 538), top=((592, 262, 962, 540), None, None))
A = np.asarray(im).astype(np.float32).copy()
for row in (298, 421, 532.5):        # the sheet's guide lines: replace each with a blend of the rows above and below
    r = round(row * S)
    a, b = r - 4, r + 4
    x0, x1 = round(60 * S), round(965 * S)
    old = A[a:b + 1, x0:x1].copy()
    for i in range(a + 1, b):
        t = (i - a) / (b - a)
        fill = A[a, x0:x1] * (1 - t) + A[b, x0:x1] * t
        pale = old[i - a].min(-1) > 135     # keep the drawing's own ink and body colour
        ends = (A[a, x0:x1].min(-1) > 205) | (A[b, x0:x1].min(-1) > 205)
        A[i, x0:x1][pale & ends] = fill[pale & ends]
for n, (b, ax, g) in V.items():
    q = [round(v * S) for v in b]
    a = A[q[1]:q[3], q[0]:q[2]]
    paper = np.median(a[:8].reshape(-1, 3), 0)
    d = np.abs(a - paper).max(-1)
    solid = d > 30
    lab, _ = nd.label(~solid)
    edge = set(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]) - {0}
    size = np.bincount(lab.ravel())
    out = np.isin(lab, list(edge))
    # gaps closed off by the drawing (between horns, legs or coils) are paper coloured too
    for k in range(1, size.size):
        if k not in edge and size[k] > 14 and np.median(d[lab == k]) < 13:
            out |= lab == k
            print(n, 'gap', size[k], np.round(np.array(nd.center_of_mass(lab == k))[::-1] / S + b[:2]))
    solid = ~out
    if n == 'top':          # leftovers of the guide line along the top of the back
        r0, c0, c1 = round((299.5 - b[1]) * S), round((818 - b[0]) * S), round((880 - b[0]) * S)
        solid[:r0, c0:c1] &= nd.binary_opening(solid, np.ones((9, 3)))[:r0, c0:c1] & (np.arange(c0, c1) / S + b[0] > 866)
    m = nd.binary_opening(solid, np.ones((2, 2)))
    lab, _ = nd.label(m)
    keep = np.bincount(lab.ravel())[1:].argmax() + 1
    m = lab == keep
    Image.fromarray((m * 255).astype(np.uint8)).save(f'ref/mask_{n}.png')
    im.crop(q).save(f'ref/{n}.png')
    ys, xs = np.nonzero(m)
    print(n, m.shape, 'x', xs.min() / S + b[0], xs.max() / S + b[0], 'y', ys.min() / S + b[1], ys.max() / S + b[1])
json.dump({n: dict(box=b, axis=ax, ground=g) for n, (b, ax, g) in V.items()}, open('ref/views.json', 'w'))
