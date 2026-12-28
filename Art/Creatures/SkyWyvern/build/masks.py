"""Cut the wyvern's three views out of the sheet as clean mattes, three times the sheet's own size."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

Z = 3
VIEWS = dict(       # box and axis in sheet pixels; ground is the row where the claws stand
    front=dict(box=(1385, 1005, 1805, 1405), axis=1594.5, ground=1396),
    side=dict(box=(1800, 1005, 2340, 1405), axis=1958, ground=1396),
    top=dict(box=(2166, 1014, 2622, 1400), axis=2394.5, ground=None))
# The faded far wing in the side view, in sheet pixels. It is drawn further forward and lower than the near wing,
# so no symmetrical animal can match both; it is left out of the comparison.
FAR_WING = [(2012, 1180), (2040, 1118), (2098, 1074), (2106, 1110), (2087, 1147), (2083, 1121), (2078, 1124), (2071, 1148), (2040, 1181), (2032, 1169.5), (2024, 1184)]
sheet = Image.open(sys.argv[1]).convert('RGB')
for n, v in VIEWS.items():
    c = sheet.crop(v['box'])
    c = c.resize((c.width * Z, c.height * Z), Image.LANCZOS)
    c.save(f'ref/{n}.png')
    a = np.asarray(c).astype(np.int16)
    paper = np.median(a[:12].reshape(-1, 3), 0)
    ink = np.abs(a - paper).max(-1) > 62
    lab, k = ndimage.label(~ink)
    edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    m = ~np.isin(lab, edge[edge > 0])
    m = ndimage.binary_opening(m, iterations=2)
    for i in range(1, k + 1):       # gaps closed off by the outline still show bare paper; body colours are darker
        if i in edge:
            continue
        r = lab == i
        if r.sum() > 60 and np.abs(np.median(a[r], 0) - paper).max() < 7:
            m[r] = False
    im = Image.fromarray((m * 255).astype(np.uint8))
    if n == 'side':
        ImageDraw.Draw(im).polygon([((x - v['box'][0]) * Z, (y - v['box'][1]) * Z) for x, y in FAR_WING], fill=0)
    m = np.asarray(im) > 0
    lab, k = ndimage.label(m)
    big = 1 + np.argmax(ndimage.sum(m, lab, range(1, k + 1)))
    m = lab == big
    Image.fromarray((m * 255).astype(np.uint8)).save(f'ref/mask_{n}.png')
json.dump(VIEWS, open('ref/views.json', 'w'))
