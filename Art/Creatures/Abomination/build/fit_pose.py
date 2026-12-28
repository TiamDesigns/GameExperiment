"""Find the joint angles each view was drawn in: a random search over the skeleton, scored on outline overlap.
With 'arms' as a fourth word, only the arms and fingers move and only that part of the picture is scored.
Usage: fit_pose.py <hover|glide|above> <seed> <seconds> [arms]. Writes rev/fit_<pose>_<seed>.json"""
import json
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, 'build')
import score as sc
from pose import VIEW_POSE, load, rot
from wraith import JOINTS, build
import pose as ps

which, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
Q = 3
views = [n for n in VIEW_POSE if VIEW_POSE[n] == which]
parts = [p for p in build() if not sc.is_smoke(p)]
names = ps.ORDER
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
R = {n: np.asarray(Image.fromarray((sc.ref(n) * 255).astype(np.uint8)).resize((sc.ref(n).shape[1] // Q, sc.ref(n).shape[0] // Q), Image.BOX)) > 127 for n in views}
H0 = np.array([JOINTS[b][0] for b in names], float)

# Which bones may move, how (0 = tilt nose up/down, 1 = roll, 2 = yaw), and the limit in degrees. Pairs move as mirror images except in the side view.
FREE = {'hips': (0, 25), 'chest': (0, 25), 'neck': (0, 30), 'head': (0, 35), 'jaw': (0, 12), 'shoulder.L': (3, 20), 'upper_arm.L': (3, 60), 'forearm.L': (3, 60), 'hand.L': (3, 50),
        'tail_1': (0, 40), 'tail_2': (0, 50), 'tail_3': (3, 60), 'long_1': (3, 60), 'long_2': (3, 60), 'long_3': (3, 60), 'plume_1': (0, 75), 'plume_2': (0, 75), 'back_1': (0, 40),
        'under_1': (3, 50), 'under_2': (3, 50)}
for n in ('horn', 'side', 'mid', 'low', 'rag', 'fin', 'front_rag', 'rag_arm', 'spike_a', 'spike_b'):
    FREE[n + '_1.L'] = (3, 50)
    FREE[n + '_2.L'] = (3, 50)
for f in ('index', 'middle', 'ring', 'pinky', 'thumb'):
    FREE[f + '_1.L'] = (3, 40)
    FREE[f + '_2.L'] = (3, 40)
SPLIT = ('mid', 'low', 'rag', 'fin')       # torn cloth hangs differently left and right
if which == 'glide':        # the model was built in this pose: only the far arm is elsewhere
    FREE = {k: (a, (60 if '.L' not in k or 'rm' in k or 'hand' in k else 40)) for k, (a, l) in FREE.items() if k.split('_')[0] in ('shoulder.L', 'upper', 'forearm.L', 'hand.L', 'index', 'middle', 'ring', 'pinky', 'thumb')}
if which == 'above':
    FREE = {k: (a, 95 if k.split('_')[0] in ('upper', 'forearm.L', 'hand.L') else 75 if k.split('_')[0] in ('index', 'middle', 'ring', 'pinky', 'thumb') else l) for k, (a, l) in FREE.items()}
ARMS = "arms" in sys.argv[4:]
if ARMS:
    FREE = {k: v for k, v in FREE.items() if k.split('_')[0] in ('shoulder.L', 'upper', 'forearm.L', 'hand.L', 'spike', 'index', 'middle', 'ring', 'pinky', 'thumb')}
    FREE.update({f + '_1.L': (3, 60) for f in ('index', 'middle', 'ring', 'pinky', 'thumb')}, **{f + '_2.L': (3, 45) for f in ('index', 'middle', 'ring', 'pinky', 'thumb')})
KEYS = []
for b, (ax, lim) in FREE.items():
    axes = (0,) if ax == 0 else (0, 1, 2)
    if which == 'glide':
        KEYS += [(b[:-2] + '.R', None, a, lim) for a in axes]
    elif b.endswith('.L') and b.startswith(SPLIT):
        KEYS += [(b, None, a, lim) for a in axes] + [(b[:-2] + '.R', None, a, lim) for a in axes]
    elif b.endswith('.L'):
        KEYS += [(b, b[:-2] + '.R', a, lim) for a in axes]
    else:
        KEYS += [(b, None, a, lim) for a in axes]
MOVE = () if ARMS else {'hover': (1, 2), 'above': (1,), 'glide': ()}[which]


# Points that can be named on the sheet: (point on the model, its bone, where the sheet has it). front: x, z; side: y, z; top: y, x
T = lambda b: JOINTS[b][1]
MARKS = dict(
    front=[((20, -303, 287), 'head', (20, 333)), ((0, -279, 209), 'jaw', (0, 242)), ((168, -72, 190), 'forearm.L', (178, 224)), ((200, -152, 111), 'hand.L', (204, 130))]
    + [(T(b), b, t) for b, t in (('index_2.L', (170, 16)), ('middle_2.L', (194, 1)), ('ring_2.L', (218, 11)), ('pinky_2.L', (226, 20)), ('thumb_2.L', (159, 53)), ('spike_a_2.L', (192, 278)), ('spike_b_2.L', (216, 215)),
                                ('long_3', (-17, -12)), ('plume_1', (0, 385)), ('plume_2', (0, 385)), ('back_2', (0, 380)), ('low_2.R', (-130, 37)), ('fin_2.R', (-93, 117)), ('low_2.L', (43, 36)), ('rag_2.L', (12, 28)), ('rag_2.R', (-70, 52)), ('fin_2.L', (72, 80)), ('front_rag_2.L', (85, 182)), ('rag_arm_2.L', (117, 190)), ('horn_2.L', (78, 404)))],
    side=[((-200, -152, 111), 'hand.R', (-260, 118)), ((-168, -72, 190), 'forearm.R', (-185, 185))]
    + [(T(b), b, t) for b, t in (('index_2.R', (-322, 29)), ('middle_2.R', (-284, 20)), ('ring_2.R', (-257, 37)), ('pinky_2.R', (-257, 37)), ('thumb_2.R', (-262, 52)))],
    top=[((0, -325, 323), 'head', (-325, 0)), ((168, -72, 190), 'forearm.L', (-115, 137)), ((200, -152, 111), 'hand.L', (-215, 133))]
    + [(T(b), b, t) for b, t in (('index_2.L', (-315, 96)), ('middle_2.L', (-325, 123)), ('ring_2.L', (-310, 142)), ('pinky_2.L', (-290, 158)), ('thumb_2.L', (-270, 84)), ('spike_a_2.L', (-70, 134)), ('spike_b_2.L', (-123, 163)),
                                ('long_3', (273, 0)), ('side_2.L', (-26, 92)), ('fin_2.L', (58, 90)), ('fin_2.R', (58, -90)), ('low_2.L', (115, 64)), ('low_2.R', (115, -64)))])

if ARMS:        # knuckle, first joint, start of the claw and claw tip of every finger that the view shows
    from wraith import FINGERS
    J = dict(
        front=dict(index=((199, 82), (198, 56), (187, 31), (166, 16)), middle=((214, 79), (219, 50), (213, 28), (192, 1)), ring=((224, 80), (230, 53), (227, 33), (218, 10)), pinky=((230, 80), (238, 54), (235, 34), (224, 16)), thumb=((172, 102), (160, 88), (156, 69), (158, 51))),
        side=dict(index=((-300, 98), (-316, 80), (-325, 59), (-322, 29)), middle=((-298, 84), (-303, 63), (-300, 41), (-284, 19)), ring=((-282, 82), (-283, 62), (-274, 43), (-255, 36)), thumb=((-258, 103), (-257, 84), (-257, 70), (-262, 50))),
        top=dict(index=((-261, 118), (-278, 115), (-290, 113), (-315, 95)), middle=((-263, 135), (-280, 136), (-292, 138), (-324, 124)), ring=((-257, 148), (-274, 152), (-285, 154), (-311, 147)), pinky=((-249, 156), (-262, 163), (-270, 166), (-287, 166)), thumb=((-238, 108), (-243, 96), (-250, 88), (-271, 85))))
    keep = dict(front=[((168, -72, 190), 'forearm.L', (178, 224)), ((200, -152, 111), 'hand.L', (204, 125))], side=MARKS['side'][:2], top=MARKS['top'][1:3])
    for n in MARKS:
        L = '.R' if n == 'side' else '.L'
        MARKS[n] = keep[n] * 2 + [((p if L == '.L' else (-p[0], *p[1:])), f + ('_1' if i < 1 else '_2') + L, t) for f, ts in J[n].items() for i, (p, t) in enumerate(zip(FINGERS[f][:4], ts))] + ([m for m in MARKS[n] if m[1].startswith('spike')] if n != 'side' else [])
    for n in views:     # everything that is not an arm is cut out of the picture, on the sheet and on the model
        h, w = R[n].shape
        px = lambda x, y, z: [int(q[0] / Q) for q in sc.project(np.array([[x, y, z]], float), n)]
        cut = np.zeros((h, w), bool)
        if n in ('front', 'back'):
            z0, c0, c1 = px(0, 0, 235)[1], px(-138, 0, 0)[0], px(138, 0, 0)[0]
            cut[z0:, :min(c0, c1)] = cut[z0:, max(c0, c1):] = True
        elif n == 'side':
            cut[px(0, 0, 190)[1]:, :px(0, -160, 0)[0]] = True
        else:
            r0, r1 = px(-82, 0, 0)[1], px(82, 0, 0)[1]
            c = px(0, -95, 0)[0]
            cut[:min(r0, r1), :c] = cut[max(r0, r1):, :c] = True
        R[n] = (R[n] & cut, cut)


def off(g, of):
    """Average distance from the named points, 0 to 2 (2 = 50 u or more away)."""
    e = []
    for n, a, b in (('front', 0, 2), ('side', 1, 2), ('top', 1, 0)):
        if n in views:
            for p, bone, t in MARKS[n]:
                i = names.index(bone)
                q = g[i] @ np.array(p, float) + of[i]
                e.append(min(2, np.hypot(q[a] - t[0], q[b] - t[1]) / 25))
    return np.mean(e)


def to_pose(x):
    P = {k: list(v) for k, v in load()[which].items()} if ARMS else {}
    for (b, m, a, _), v in zip(KEYS, x):
        P.setdefault(b, [0., 0., 0.])[a] = float(v)
        if m:
            P.setdefault(m, [0., 0., 0.])[a] = float(v if a == 0 else -v)
    mv = [0., 0., 0.]
    for i, a in enumerate(MOVE):
        mv[a] = float(x[len(KEYS) + i])
    if MOVE:
        P['move'] = mv
    return P


def shape(x, n):
    G, H = ps.solve(to_pose(x))
    g = np.array([G[b] for b in names])
    of = np.array([H[b] for b in names]) - np.einsum('bij,bj->bi', g, H0)
    v = np.einsum('vb,bij,vj->vi', W, g, V, optimize=True) + W @ of
    return v, off(g, of)


def cost(x):
    v, away = shape(x, None)
    t = 0
    for n in views:
        P = np.stack(sc.project(v, n), 1) / Q
        ref_, cut = R[n] if ARMS else (R[n], True)
        h, w = ref_.shape
        im = Image.new('L', (w, h))
        d = ImageDraw.Draw(im)
        for f in P[F].reshape(len(F), 6).tolist():
            d.polygon(f, fill=1)
        a = (np.asarray(im) > 0) & cut
        t += (a & ref_).sum() / (a | ref_).sum()
    lim = np.array([k[3] for k in KEYS])
    return t / len(views) - (.35 if ARMS else .05) * away - .010 * np.mean((x[:len(KEYS)] / lim) ** 2)


def main():
    lim = np.array([k[3] for k in KEYS] + [40] * len(MOVE), float)
    x = np.zeros(len(lim))
    old = load()[which]
    for i, (b, _, a, _) in enumerate(KEYS):
        x[i] = old.get(b, (0, 0, 0))[a]
    for i, a in enumerate(MOVE):
        x[len(KEYS) + i] = old.get('move', (0, 0, 0))[a]
    rng = np.random.default_rng(seed)
    best = cost(x)
    first = best
    if ARMS and "--fresh" in sys.argv:        # first run only: forget the old finger turns: the new fingers rest elsewhere
        y = np.where([k[0].split('_')[0] in ('index', 'middle', 'ring', 'pinky', 'thumb') for k in KEYS], 0, x)
        if which == 'above':    # the flat palm is a long way from the resting hand, so every search starts from another roll of the wrist
            i = [j for j, k in enumerate(KEYS) if k[0] == 'hand.L'][0]
            y[i:i + 3] = [(0, 45, 0), (0, -45, 0), (30, 30, -30), (-30, -60, 30)][seed % 4]
        x, best = y, cost(y)
        old = None
    t0, big = time.time(), .3 if ARMS else .5 if not old else .18
    n = 0
    while time.time() - t0 < secs:
        s = big * (1 - (time.time() - t0) / secs) + .03
        k = rng.integers(1, 4)
        i = rng.integers(0, len(x))
        j = np.unique(np.clip(i + rng.integers(-2, 3, k), 0, len(x) - 1))
        y = x.copy()
        y[j] = np.clip(y[j] + rng.normal(0, 1, len(j)) * s * lim[j], -lim[j], lim[j])
        c = cost(y)
        n += 1
        if c > best:
            x, best = y, c
    print(which, seed, 'from', round(first, 4), 'to', round(best, 4), n, 'tries')
    json.dump(dict(score=best, pose={k: [round(c, 2) for c in v] for k, v in to_pose(x).items()}), open(f'rev/fit_{which}_{seed}.json', 'w'))


main()
