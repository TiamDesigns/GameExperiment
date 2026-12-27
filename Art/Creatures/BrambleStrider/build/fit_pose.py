"""Find the joint angles of the overhead view: a random search over limb directions, mirrored left to right. Usage: fit_pose.py <seed> [seconds] [start.json]"""
import json
import sys
import time
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
from pose import m, solve
from strider import JOINTS, build
q = 6
R = np.asarray(Image.open('ref/mask_top.png').resize((1680 // q, 1680 // q), Image.BOX)) > 127
parts = build()
names = list(JOINTS)
V = np.concatenate([p.v for p in parts])
W = np.zeros((len(V), len(names)))
F, o = [], 0
for p in parts:
    for i, w in enumerate(p.w):
        for b, k in w.items():
            W[o + i, names.index(b)] = k / sum(w.values())
    F += [[o + i for i in f] for f in p.f]
    o += len(p.v)
F = np.array(F)
H0 = np.array([JOINTS[b][0] for b in names], float)
OFF = np.einsum('vb,vbj->vbj', W, V[:, None] - H0[None])
START = {'upper_arm': (70, -200, -120), 'forearm': (-10, -240, -180), 'hand': (5, -60, -30), 'index_1': (-20, -60, -30), 'index_2': (-70, -30, -30), 'middle_1': (-20, -60, -30), 'middle_2': (-70, -30, -30),
         'ring_1': (20, -60, -30), 'ring_2': (-60, -50, -30), 'thumb_1': (-50, -20, 0), 'thumb_2': (-30, -70, 0),
         'front_thigh': (260, -270, 40), 'front_shin': (140, -240, -120), 'front_foot': (110, -90, -60), 'front_toes': (150, -85, -30), 'front_spur': (40, -180, -20),
         'rear_thigh': (170, 300, 40), 'rear_shin': (180, 140, -120), 'rear_foot': (100, 100, -60), 'rear_toes': (140, 145, -30), 'rear_spur': (-10, 115, -20)}
KEYS = list(START)
N = 4 * len(KEYS)


def spec(x):
    aim, roll = {}, {}
    for i, k in enumerate(KEYS):
        v = x[4 * i:4 * i + 3]
        aim[k + '.L'], aim[k + '.R'] = v, v * m
        roll[k + '.L'], roll[k + '.R'] = x[4 * i + 3], -x[4 * i + 3]
    return aim, roll


def cost(x):
    G, H = solve(*spec(x))
    v = np.einsum('vbj,bij->vi', OFF, np.array([G[b] for b in names])) + W @ np.array([H[b] for b in names])
    k, cy = x[N], x[N + 1]
    P_ = np.stack([(v[:, 0] * k + 840) / q, (cy - v[:, 1] * k) / q], 1)[F].reshape(len(F), 6).tolist()
    im = Image.new('L', R.shape[::-1])
    d = ImageDraw.Draw(im)
    for f in P_:
        d.polygon(f, fill=1)
    a = np.asarray(im) > 0
    # all four feet should end on one level, below the body, so it stays a pose that can stand
    z = [H[b + '_toes.L'][2] for b in ('front', 'rear')]
    return (a & R).sum() / (a | R).sum() - abs(z[0] - z[1]) / 8000 - max(0, max(z) - 820) / 2000


if __name__ == '__main__':
    x = []
    for k in KEYS:
        x += [*(np.array(START[k]) / np.linalg.norm(START[k])), 0]
    x = np.array(x + [.9, 690.])
    if len(sys.argv) > 3:
        j = json.load(open(sys.argv[3]))
        x = np.array(sum([j['aim'][k + '.L'] + [j['roll'][k + '.L']] for k in KEYS], []) + [j['k'], j['cy']])
    best, rng, step, t0, n = cost(x), np.random.default_rng(int(sys.argv[1])), .35, time.time(), 0
    first = best
    while time.time() - t0 < float(sys.argv[2] if len(sys.argv) > 2 else 45):
        y = x.copy()
        if rng.random() < .1:
            y[N] = np.clip(y[N] + rng.normal(0, .02), .84, .97); y[N + 1] += rng.normal(0, 12)
        else:
            i = rng.integers(len(KEYS))
            y[4 * i:4 * i + 3] += rng.normal(0, step, 3); y[4 * i:4 * i + 3] /= np.linalg.norm(y[4 * i:4 * i + 3])
            if rng.random() < .3:
                y[4 * i + 3] = np.clip(y[4 * i + 3] + rng.normal(0, step * 90), -90, 90)
        c = cost(y); n += 1
        if c > best:
            x, best = y, c
        step = max(.05, step * .9985)
    print(f'{first:.3f} -> {best:.3f} in {n} tries, size {x[N]:.3f}')
    aim, roll = spec(x)
    json.dump(dict(score=best, k=x[N], cy=x[N + 1], aim={k: [round(float(c), 3) for c in v] for k, v in aim.items()}, roll={k: round(float(v), 1) for k, v in roll.items()}), open(f'rev/pose{sys.argv[1]}.json', 'w'))
