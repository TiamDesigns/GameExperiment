"""Find the joint angles of the sheet's top and bottom views: a small random search over arm and leg directions, mirrored left to right."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'build')
from wolf import build, JOINTS
from pose import ABOVE, solve, m
q = 3
R = {n: np.asarray(Image.open(f'ref/mask_{n}.png').resize((853 // q, 486 // q), Image.BOX)) > 127 for n in ('top', 'bottom')}
parts = build(); names = list(JOINTS)
V = np.concatenate([p.v for p in parts]); W = np.zeros((len(V), len(names))); F = []; o = 0
for p in parts:
    for i, w in enumerate(p.w):
        for b, k in w.items(): W[o + i, names.index(b)] = k / sum(w.values())
    F += [[o + i for i in f] for f in p.f]; o += len(p.v)
F = np.array(F); H0 = np.array([JOINTS[b][0] for b in names], float)
S = 1.344 / q
def posed(aim, roll):
    G, H = solve(aim, roll)
    g = np.array([G[b] for b in names]); h = np.array([H[b] for b in names])
    return np.einsum('vb,vbi->vi', W, h[None] + np.einsum('bij,vbj->vbi', g, V[:, None] - H0[None]))
KEYS = ['upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toes']
def yaw(b, deg):        # feet only turn on the ground, so their soles stay down
    a = np.radians(deg); v = np.array(JOINTS[b][1], float) - np.array(JOINTS[b][0], float); v /= np.linalg.norm(v)
    return np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a), v[2]])
def spec(x):
    aim = {k: ABOVE['aim'][k] for k in ABOVE['aim'] if k.startswith('tail')}; roll = {}
    for i, k in enumerate(KEYS):
        v = x[4 * i:4 * i + 3]
        if k in ('foot', 'toes'): v = yaw(k + '.L', x[4 * KEYS.index('foot') + 3])
        aim[k + '.L'] = v; aim[k + '.R'] = v * m
        r = 0 if k in ('foot', 'toes', 'thigh', 'shin') else x[4 * i + 3]; roll[k + '.L'] = r; roll[k + '.R'] = -r
    return aim, roll
def cost(x):
    v = posed(*spec(x)); t = 0
    for n, ox, bx in (('top', 341, 330), ('bottom', 1079, 1070)):
        k = x[-1]; X = (v[:, 1] * k + ox + 322 * k - bx) * S; Y = (880.5 + (1 if n == 'top' else -1) * v[:, 0] * k - 700) * S
        im = Image.new('L', (853 // q, 486 // q)); d = ImageDraw.Draw(im)
        P = np.stack([X, Y], 1)[F].reshape(len(F), 6).tolist()
        for f in P: d.polygon(f, fill=1)
        a = np.asarray(im) > 0; t += (a & R[n]).sum() / (a | R[n]).sum()
    low = min(0, v[:, 2].min() + 60) / 400      # keep it a pose that could stand
    return t / 2 + low
aim0 = ABOVE['aim']; x = []
for k in KEYS:
    d = np.array(aim0.get(k + '.L', np.array(JOINTS[k + '.L'][1], float) - np.array(JOINTS[k + '.L'][0], float)), float); d /= np.linalg.norm(d); x += [*d, 0]
x = np.array(x + [.935])
if len(sys.argv) > 2:
    J = json.load(open(sys.argv[2])); x = np.array(sum([J['aim'][k + '.L'] + [J['roll'][k + '.L'] if k in ('upper_arm', 'forearm', 'hand') else 0] for k in KEYS], []) + [.935])
best = cost(x); print(best)
rng = np.random.default_rng(int(sys.argv[1])); step = .35; import time; t0 = time.time()
while time.time() - t0 < 40:
    y = x.copy(); i = rng.integers(len(KEYS)); y[4 * i:4 * i + 3] += rng.normal(0, step, 3); y[4 * i:4 * i + 3] /= np.linalg.norm(y[4 * i:4 * i + 3])
    if rng.random() < .5: y[4 * i + 3] += rng.normal(0, step * 90)
    y[4 * i + 3] = np.clip(y[4 * i + 3], -100, 100)

    c = cost(y)
    if c > best: x, best = y, c
    step = max(.06, step * .9985)
print(best, x[-1]); aim, roll = spec(x)
json.dump(dict(score=best, k=x[-1], aim={k: [round(float(c), 3) for c in v] for k, v in aim.items()}, roll={k: round(float(v), 1) for k, v in roll.items()}), open(f'rev/pose{sys.argv[1]}.json', 'w'))
