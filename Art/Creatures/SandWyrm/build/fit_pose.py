"""Find the joint angles that put the model in the pose of one sheet view. Only bones turn; the mesh is not changed.
Usage: fit_pose.py <front|top> <seconds> [fresh]. Starts from build/poses.json when it has the view, unless told to start fresh"""
import json
import sys
import time
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
from pose import FILE, NAMES, load, move, solve, weights
from score import S, VIEWS
from wyrm import C, CHAIN, TIP, build

view, secs = sys.argv[1], float(sys.argv[2])
Q = 1.5
full = Image.open(f'ref/mask_{view}.png')
size = (round(full.width / Q), round(full.height / Q))
R = np.asarray(full.resize(size, Image.BOX)) > 127
parts = build()
V0 = np.concatenate([p.v for p in parts])
W = weights(parts)
F, o = [], 0
for p in parts:
    if not p.name.startswith(('eye', 'nostril', 'brow')):
        F += [[o + i for i in f] for f in p.f]
    o += len(p.v)
QF = [np.array([f for f in F if len(f) == n]) for n in (3, 4)]
b = VIEWS[view]['box']
FEET = [i for i, n in enumerate(NAMES) if n.startswith(('finger', 'toe'))]
SOLES = [i for i, n in enumerate(NAMES) if n.split('.')[0] in ('hand', 'foot')]
CH = [c[0] for c in CHAIN]
LIMB = [n for n in NAMES if n.split('.')[0] in ('upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'ankle', 'foot')]
TOES = [NAMES[i] for i in FEET]
FREE = dict(front=CH + ['head'] + LIMB, top=CH + ['head'] + LIMB, side=['head'] + [n for n in LIMB if n.endswith('.R')])[view]


def start():
    P = load().get(view)
    if P and 'fresh' not in sys.argv:
        return P
    P = {'move': [0, 0, 0], 'ax': VIEWS[view]['axis'] or 780, 'gr': VIEWS[view]['ground'] or 400, 'k': 1.0}
    if view == 'side':
        return P
    if view == 'front':
        P.update(spine_3=[25, -12], spine_2=[0, -14], spine_1=[-25, 0], hips=[-10, 6], tail_1=[0, 5])
        for i, t in enumerate(('tail_4', 'tail_5', 'tail_6', 'tail_7')):
            P[t] = [[-10, -40, -20, 40][i], [55, 70, 60, 20][i]]
        P['tail_3'] = [0, 15]
        P['head'] = [0, -8]
        return P
    # Seen from above the sheet's body line was read off by eye, (along, up the page). Walk each bone along it, keeping its own slope.
    fwd = [(-62, 8), (-86, 16), (-76, 36), (-60, 52), (-108, 54), (-140, 50)]
    back = [(-62, 8), (-35, 14), (-5, 32), (25, 62), (62, 82), (93, 78), (125, 65), (150, 40), (156, 10), (140, -25), (126, -50), (138, -76), (158, -96), (170, -125), (172, -150)]
    def walk(line, bones, flip):
        line = np.array(line, float)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        at = lambda s: np.array([np.interp(s, seg, line[:, 0]), np.interp(s, seg, line[:, 1])])
        s = 0
        for n in bones:
            i, j = [(c[1], c[2]) for c in CHAIN if c[0] == n][0]
            d = (C[j] if n != 'tail_7' else TIP) - C[i]
            ln = np.hypot(d[0], d[1])
            a, e = at(s), at(s + ln)
            t = np.array([-(e - a)[1], (e - a)[0]]) * (-1 if flip else 1)      # page up is the wyrm's right, -x
            ang = np.degrees(np.arctan2(t[1], t[0]) - np.arctan2(d[1], d[0]))
            P[n] = [(ang + 180) % 360 - 180, 0.0]
            s += ln
    walk(fwd, ['neck_1', 'neck_2', 'neck_3', 'neck_4'], False)
    walk(back, ['chest', 'spine_3', 'spine_2', 'spine_1', 'hips'], True)
    # tail continues from ring 19 on
    walk(back[5:], ['tail_1', 'tail_2', 'tail_3', 'tail_4', 'tail_5', 'tail_6', 'tail_7'], False)
    P['neck_4'][1], P['neck_3'][1] = -35, -20
    P['head'] = [-P['neck_4'][0] - 8, 30]
    G, H = solve(P)
    h = H[NAMES.index('neck_1')]
    P['move'] = [-8 - h[0], -62 - h[1], 0]
    return P


def raster(P):
    v = move(V0, W, P)
    h, c = (v[:, 0], v[:, 2]) if view == 'front' else ((v[:, 1], v[:, 2]) if view == 'side' else (v[:, 1], -v[:, 0]))
    X = np.stack([(h * P['k'] + P['ax'] - b[0]) * S / Q, (P['gr'] - c * P['k'] - b[1]) * S / Q], 1)
    im = Image.new('L', size)
    d = ImageDraw.Draw(im)
    for f in QF:
        for q in X[f].reshape(len(f), -1).tolist():
            d.polygon(q, fill=1)
    return np.asarray(im) > 0, v


def cost(P, P0):
    a, v = raster(P)
    G, H = solve(P)
    iou = (a & R).sum() / (a | R).sum()
    toes = H[FEET][:, 2]
    low = np.maximum(0, -v[:, 2].min() - 2) + np.abs(toes - 5).clip(4, None).mean() - 4      # feet stay near the ground, nothing sinks into it
    wild = sum((P.get(n, (0, 0))[0] - P0.get(n, (0, 0))[0]) ** 2 + 1.5 * P.get(n, (0, 0))[1] ** 2 for n in FREE) / len(FREE)
    bend = 0        # neighbours in the body should not kink
    for n, i, j, p in CHAIN:
        if p != 'root':
            q = P.get(p, (0, 0)); m = P.get(n, (0, 0))
            bend += max(0, abs(m[0] - q[0]) - 36) ** 2 + max(0, abs(m[1] - q[1]) - 36) ** 2
    for n, i, j, p in CHAIN:        # and should bend evenly from bone to bone
        if p != 'root':
            q = P.get(p, (0, 0)); m = P.get(n, (0, 0))
            bend += .12 * ((m[0] - q[0]) ** 2 + (m[1] - q[1]) ** 2)
    low += 25 * (1 - G[SOLES][:, 2, 2]).mean()      # soles stay flat
    limb = sum(P.get(n, (0, 0))[0] ** 2 + P.get(n, (0, 0))[1] ** 2 for n in LIMB) * 5e-7        # and limbs should not twist far
    if view == 'side':
        low = 0
    return iou - low * .0025 - wild * 2e-6 - bend * 1e-5 - limb


def search(seed):
    rng = np.random.default_rng(seed)
    P0 = start()
    if view == 'side':
        P0['move'] = [0, 0, 0]
    x, best, t0 = json.loads(json.dumps(P0)), None, time.time()
    best = now = cost(x, P0)
    top = x
    while (el := (time.time() - t0) / secs) < 1:
        y = json.loads(json.dumps(x))
        st = 14 * (1 - el) + 1.5
        r = rng.random()
        if r < .12 and view != 'side':
            for a in range(3 if view == 'front' else 2):
                y['move'][a] += rng.normal(0, st / 4)
        elif r < .16 and view == 'top':
            y['k'] = float(np.clip(y['k'] + rng.normal(0, .01), .85, 1.15))
        else:
            for n in rng.choice(FREE, rng.integers(1, 4), replace=False):
                c = list(y.get(n, [0, 0]))
                c[0] += rng.normal(0, st); c[1] += rng.normal(0, st * (.7 if view == 'front' else .4))
                y[str(n)] = c
        c = cost(y, P0)
        if c > now or rng.random() < np.exp((c - now) / (.004 * (1 - el) ** 2 + 1e-6)):
            x, now = y, c
        if c > best:
            top, best = y, c
    return best, top


if __name__ == '__main__':
    P0 = start()
    a, _ = raster(P0)
    print('start', round((a & R).sum() / (a | R).sum(), 4))
    if secs:
        with Pool(2) as pool:
            r = sorted(pool.map(search, range(2)), key=lambda t: -t[0])
        P0 = r[0][1]
        a, _ = raster(P0)
        print([round(t[0], 4) for t in r], 'overlap', round((a & R).sum() / (a | R).sum(), 4), 'k', P0['k'])
        A = load()
        A[view] = {k: ([round(float(x), 2) for x in v] if isinstance(v, (list, tuple)) else round(float(v), 4)) for k, v in P0.items()}
        json.dump(A, open(FILE, 'w'), indent=1)
    o = np.zeros((*R.shape, 3), np.uint8) + 235
    o[a & R] = 150; o[R & ~a] = (225, 60, 50); o[a & ~R] = (50, 110, 235)
    Image.fromarray(o).resize((size[0] * 3, size[1] * 3), 0).save(f'rev/fit_{view}.png')
