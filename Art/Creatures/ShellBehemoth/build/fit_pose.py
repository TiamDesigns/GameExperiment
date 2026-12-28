"""Find the joint angles of the sheet's top view: a random search over claw and leg directions, on the left half only."""
import json
import sys
import time
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
from behemoth import JOINTS, build
from pose import m, solve
from score import VIEWS

b = VIEWS['top']['box']; ax = VIEWS['top']['axis'] - b[0]
R = np.asarray(Image.open('ref/mask_top.png')) > 127
R = R[:, ax:]
parts = [p for p in build() if not p.name.endswith('.R')]
names = list(JOINTS)
X0 = np.concatenate([p.v for p in parts]); W = np.zeros((len(X0), len(names))); F = []; o = 0
for p in parts:
    for i, w in enumerate(p.w):
        for q, k in w.items(): W[o + i, names.index(q)] = k / sum(w.values())
    F += [[o + i for i in f] for f in p.f]; o += len(p.v)
F = np.array(F); H0 = np.array([JOINTS[q][0] for q in names], float)
KEYS = ['upper_arm', 'claw', 'finger', 'thumb'] + [f'{a}_{n}' for n in ('front', 'mid', 'rear') for a in ('thigh', 'shin', 'foot')]
START = dict(upper_arm=(.8, -.6, .1), claw=(.2, -1, .1), finger=(-.4, -.9, 0), thumb=(-.6, -.8, 0), thigh_front=(1, -.1, -.3), shin_front=(1, -.1, -.4), foot_front=(1, -.1, -.4), thigh_mid=(.9, .4, -.3), shin_mid=(.9, .5, -.4), foot_mid=(.8, .5, -.4),
             thigh_rear=(.6, .8, -.3), shin_rear=(.5, .8, -.4), foot_rear=(.4, .9, -.4))
N = len(KEYS)


def spec(x):
    aim, roll = {}, {}
    for i, k in enumerate(KEYS):
        v = x[4 * i:4 * i + 3]; aim[k + '.L'] = v; aim[k + '.R'] = v * m; roll[k + '.L'] = x[4 * i + 3]; roll[k + '.R'] = -x[4 * i + 3]
    return aim, roll


def cost(x):
    G, H = solve(*spec(x))
    g = np.array([G[q] for q in names]); h = np.array([H[q] for q in names])
    v = np.einsum('vb,vbi->vi', W, h[None] + np.einsum('bij,vbj->vbi', g, X0[:, None] - H0[None]))
    k, oy = x[-2], x[-1]
    P = np.stack([v[:, 0] * k, v[:, 1] * k + oy], 1)[F].reshape(len(F), 6).tolist()
    im = Image.new('L', (R.shape[1], R.shape[0])); d = ImageDraw.Draw(im)
    for f in P: d.polygon(f, fill=1)
    a = np.asarray(im) > 0
    return (a & R).sum() / (a | R).sum() - max(0, -40 - v[:, 2].min()) / 800


rng = np.random.default_rng(int(sys.argv[1]))
if len(sys.argv) > 2:
    x = np.array(json.load(open(sys.argv[2]))['x'])
else:
    x = np.array(sum([list(np.array(START[k]) / np.linalg.norm(START[k])) + [(rng.uniform(-120, 120) if k == 'claw' else 0)] for k in KEYS], []) + [.79, 238.])
best = cost(x); step = .3 if len(sys.argv) < 3 else .15; t0 = time.time(); n = 0
while time.time() - t0 < 50:
    y = x.copy(); n += 1
    if rng.random() < .1:
        y[-2] += rng.normal(0, .01); y[-1] += rng.normal(0, 2)
    else:
        i = rng.integers(N); y[4 * i:4 * i + 3] += rng.normal(0, step, 3); y[4 * i:4 * i + 3] /= np.linalg.norm(y[4 * i:4 * i + 3])
        lim = 170 if KEYS[i] in ('claw', 'upper_arm') else 25
        if rng.random() < .5: y[4 * i + 3] = np.clip(y[4 * i + 3] + rng.normal(0, step * 90), -lim, lim)
    c = cost(y)
    if c > best: x, best = y, c
    step = max(.05, step * .9985)
aim, roll = spec(x)
print(sys.argv[1], n, round(best, 4), x[-2:].round(3))
json.dump(dict(score=best, k=x[-2], oy=x[-1], x=list(x), aim={k: [round(float(c), 3) for c in v] for k, v in aim.items()}, roll={k: round(float(v), 1) for k, v in roll.items()}), open(f'rev/pose{sys.argv[1]}.json', 'w'))
