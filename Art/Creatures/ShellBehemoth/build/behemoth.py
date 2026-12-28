"""Crustacean Shell-Behemoth (monster 02). Every number is read off the sheet's front, side and top views, in u.

u = one pixel of the 2688 px wide sheet. +X is the monster's left, -Y is forward, z = 0 is the ground, y = 0 is the middle of the shell.
"""
import json
import os

import numpy as np
from kit import Part, V, hull, mirror, poly, tube, unit

SCALE = 2.4 / 283.0     # the shell peak is 283 u above the ground and stands 2.4 m tall (a guess: the sheet gives no size)

JOINTS = {
    'root': ((0, 0, 0), (0, 0, 40), None),
    'body': ((0, 60, 125), (0, -80, 135), 'root'),
    'shell': ((0, 40, 170), (0, 40, 250), 'body'),
    'neck': ((0, -95, 145), (0, -148, 155), 'body'),
    'head': ((0, -148, 155), (0, -215, 150), 'neck'),
    'jaw': ((0, -148, 140), (0, -200, 112), 'head'),
    'tail': ((0, 122, 112), (0, 146, 107), 'body'),
    'tail_2': ((0, 146, 107), (0, 182, 101), 'tail'),
    'shoulder.L': ((60, -78, 138), (88, -79, 139), 'body'),
    'upper_arm.L': ((88, -79, 139), (146, -78, 124), 'shoulder.L'),
    'claw.L': ((146, -78, 124), (142, -150, 58), 'upper_arm.L'),
    'finger.L': ((142, -150, 50), (92, -210, 3), 'claw.L'),
    'thumb.L': ((114, -160, 72), (89, -210, 17), 'claw.L'),
}
LEGS = {        # y of the thigh, shin and foot, and the way the foot points (x, y)
    'front': (-41, -41, -39, (.55, -.85)),
    'mid': (5, 5, 4, (.6, -.8)),
    'rear': (90, 119, 123, (.6, -.8)),
}
KNEE = {'front': -41, 'mid': 2, 'rear': 98}
LEG_X = {'front': 84, 'mid': 98, 'rear': 91}
for n, (a, b, c, d) in LEGS.items():
    JOINTS[f'thigh_{n}.L'] = ((LEG_X[n] - 10, a, 112), (LEG_X[n] + 2, KNEE[n], 66), 'body')
    JOINTS[f'shin_{n}.L'] = ((LEG_X[n] + 2, KNEE[n], 66), (LEG_X[n], c, 22), f'thigh_{n}.L')
    JOINTS[f'foot_{n}.L'] = ((LEG_X[n], c, 22), (LEG_X[n] + 26 * d[0], c + 26 * d[1], 6), f'shin_{n}.L')
for b, (h, t, p) in list(JOINTS.items()):
    if b.endswith('.L'):
        q = lambda v: (-v[0], v[1], v[2])
        JOINTS[b[:-2] + '.R'] = (q(h), q(t), p[:-2] + '.R' if p.endswith('.L') else p)

# ---------------------------------------------------------------- shell
KX, KY = 163.4 / 493, .2963      # top view pixels to u: width follows the front view, length the side view
RIM = [(784, 418), (970, 470), (1115, 575), (1220, 710), (1250, 800), (1277, 960), (1255, 1080), (1215, 1195), (1150, 1300), (960, 1432), (784, 1498)]
RIM_Z = [223, 208, 181, 166, 157, 151, 143, 139, 138, 141, 147]
INNER = [(784, 485), (948, 523), (1075, 630), (1168, 738), (1178, 845), (1208, 960), (1178, 1080), (1165, 1178), (1065, 1280), (940, 1375), (784, 1425)]
PLATES = [      # corners read from the top view, right half; the ones touching the middle line are completed by mirroring
    [(784, 780), (900, 815), (972, 962), (905, 1110), (784, 1147)],
    [(784, 590), (893, 617), (968, 702), (900, 815), (784, 780)],
    [(784, 1147), (905, 1110), (968, 1214), (890, 1300), (784, 1322)],
    [(784, 485), (948, 523), (893, 617), (784, 590)],
    [(784, 1322), (890, 1300), (940, 1375), (784, 1425)],
    [(968, 702), (1020, 706), (1093, 848), (1070, 965), (972, 962), (900, 815)],
    [(972, 962), (1070, 965), (1090, 1070), (1022, 1210), (968, 1214), (905, 1110)],
    [(948, 523), (1075, 630), (1020, 706), (968, 702), (893, 617)],
    [(1075, 630), (1168, 738), (1178, 845), (1093, 848), (1020, 706)],
    [(1178, 845), (1208, 960), (1178, 1080), (1090, 1070), (1070, 965), (1093, 848)],
    [(1178, 1080), (1165, 1178), (1065, 1280), (1022, 1210), (1090, 1070)],
    [(1065, 1280), (940, 1375), (890, 1300), (968, 1214), (1022, 1210)],
]
APEX = 282.5
# Height along the dome from the peak (0) to the rim (1): forward, backward, sideways
DOME = dict(f=([0, .331, .6875, .88, 1], [281, 273, 248, 230, 223]), b=([0, .344, .67, .86, 1], [281, 263, 216, 167, 147]),
            s=([0, .38, .58, .78, .885, 1], [281, 268, 243, 212, 180, 151]))


def dome(px, py):
    x, y = (px - 784) * KX, (py - 960) * KY
    R = np.array([((a - 784) * KX, (b - 960) * KY) for a, b in RIM])
    ang = np.arctan2(R[:, 0], -R[:, 1]); t = np.arctan2(abs(x), -y)
    # distance to the rim along this direction
    r = 1.0
    d = np.array([abs(x), y])
    if np.hypot(*d) > 1e-6:
        for a, b in zip(R[:-1], R[1:]):
            m = np.array([d, a - b]).T
            if abs(np.linalg.det(m)) > 1e-9:
                k, s = np.linalg.solve(m, a)
                if k > 0 and -1e-6 <= s <= 1 + 1e-6:
                    r = 1 / k; break
    else:
        r = 0
    rz = np.interp(t, ang, RIM_Z)
    g = lambda k: (np.interp(r, *DOME[k]) - DOME[k][1][-1]) / (APEX - DOME[k][1][-1])
    w = np.sin(t) ** 2
    s = w * g('s') + (1 - w) * g('f' if y < 0 else 'b')
    return V(x, y, rz + (APEX - rz) * s)


def shell():
    vs, fs, ts, key = [], [], [], {}

    def vert(p, k=None):
        if k is not None and k in key:
            return key[k]
        vs.append(np.array(p, float))
        if k is not None:
            key[k] = len(vs) - 1
        return len(vs) - 1

    def plate(ring, P, tag, keep, lift, peak, edge):
        """A plate: a thin darker border, then a raised face that rises to a point in the middle."""
        P = [np.array(p, float) for p in P]
        c = sum(P) / len(P)
        n = unit(sum(np.cross(P[i] - c, P[(i + 1) % len(P)] - c) for i in range(len(P))))
        if n[2] < 0:
            n = -n
        ins = [vert(c + (p - c) * keep + n * lift) for p in P]
        m = vert(c + n * peak)
        for i in range(len(P)):
            j = (i + 1) % len(P)
            for f, t in (((ring[i], ring[j], ins[j]), edge), ((ring[i], ins[j], ins[i]), edge), ((ins[i], ins[j], m), tag)):
                fs.append(f); ts.append(t)

    flip = lambda p: (1568 - p[0], p[1])
    alls = []
    for k, p in enumerate(PLATES):
        if p[0][0] == 784:
            tail = [flip(q) for q in reversed(p) if q[0] != 784]
            alls.append((k, p + tail))
        else:
            alls += [(k, p), (k, [flip(q) for q in reversed(p)])]
    for k, p in alls:
        # plate faces are flat-ish, so the peak has to make up for the dome's bulge across the plate
        P = [dome(*q) for q in p]
        c = np.mean(p, 0)
        bulge = max(0, dome(*c)[2] - np.mean(P, 0)[2])
        plate([vert(dome(*q), q) for q in p], P, 'shell_top' if k in (0, 1, 2) else 'shell', .925, 1.4 + bulge * .25, 2 + bulge, 'groove')
    n = len(RIM)
    loop = list(range(n)) + [-i for i in range(n - 2, 0, -1)]
    at = lambda L, i: L[i] if i >= 0 else flip(L[-i])
    top = {}
    low = {}
    for i in loop:
        q = at(RIM, i); x, y = (q[0] - 784) * KX, (q[1] - 960) * KY
        top[i] = vert((x, y, RIM_Z[abs(i)]))
        low[i] = (vert((x * .985, y * .985, RIM_Z[abs(i)] - (13 if abs(i) < 2 else 9))), vert((x * .84, y * .84, RIM_Z[abs(i)] - (10 if abs(i) < 3 else 2))))
    mid = vert((0, 0, 185))
    for a, b in zip(loop, loop[1:] + loop[:1]):
        r = [vert(None, at(INNER, a)), top[a], top[b], vert(None, at(INNER, b))]
        plate(r, [vs[i] for i in r], 'rim', .92, .9, 1.6, 'groove')
        for q, t in (((top[a], low[a][0], low[b][0], top[b]), 'rim_edge'), ((low[a][0], low[a][1], low[b][1], low[b][0]), 'under'), ((low[a][1], mid, low[b][1]), 'under')):
            for j in range(1, len(q) - 1):
                fs.append((q[0], q[j], q[j + 1])); ts.append(t)
    return Part('shell', vs, fs, ts, [{'shell': 1.0}] * len(vs))


# ---------------------------------------------------------------- body, neck, tail
def body():
    ring = lambda y, w, lo, hi, b: ((0, y, (lo + hi) / 2), w, (hi - lo) / 2, b, (0, 1, 0))
    out = [tube('body', [ring(-104, 74, 92, 190, 'body'), ring(-78, 98, 76, 188, 'body'), ring(-28, 112, 60, 180, 'body'), ring(22, 112, 59, 176, 'body'),
                         ring(62, 106, 66, 168, 'body'), ring(108, 84, 86, 162, 'body'), ring(134, 44, 98, 152, 'body')],
                (1, 0, 0), lambda i, k: 'skin', n=12, jitter=.015, seed=4, stagger=.12)]
    # Belly plate: the wide V under the head in the front view, with a raised inner panel
    E = [(0, -112, 102), (52, -106, 118), (104, -84, 105), (96, -76, 88), (64, -72, 70), (0, -76, 57)]
    I = [(0, -118, 91), (50, -112, 110), (80, -98, 97), (43, -92, 76), (0, -94, 74)]
    vs = E + I + [(0, -60, 100), (52, -60, 110), (90, -60, 100), (88, -56, 88), (55, -50, 72), (0, -50, 60)]
    f = [((0, 1, 7, 6), 'belly_edge'), ((1, 2, 8, 7), 'belly_edge'), ((2, 3, 8), 'belly_edge'), ((3, 4, 9, 8), 'belly_edge'), ((4, 5, 10, 9), 'belly_edge'), ((6, 7, 8, 9, 10), 'belly')]
    f += [((i + 1, i, 11 + i, 12 + i), 'belly_edge') for i in range(5)] + [((11, 16, 15, 14, 13, 12), 'under')]
    out.append(half('plastron', vs, f, 'body'))
    # Neck: three folds of loose skin with dark creases, so it can stretch and pull back
    N = lambda y, z, w, h, b: ((0, y, z), w, h, b, (0, 1, 0))
    out.append(tube('neck', [N(-86, 146, 75, 46, 'body'), N(-99, 148, 67, 43, {'body': .8, 'neck': .2}), N(-103, 148, 60, 38, {'body': .6, 'neck': .4}), N(-108, 149, 62, 41, {'body': .5, 'neck': .5}),
                             N(-119, 151, 57, 40, {'body': .2, 'neck': .8}), N(-123, 151, 50, 35, 'neck'), N(-128, 152, 52, 38, 'neck'), N(-138, 153, 48, 38, 'neck'), N(-142, 153, 43, 34, {'neck': .6, 'head': .4}),
                             N(-152, 154, 43, 38, {'neck': .4, 'head': .6})], (1, 0, 0), lambda i, k: 'skin_dark' if i in (1, 2, 4, 5, 7, 8) and i not in (2, 5, 8) else 'skin', n=10, jitter=0))
    # Tail: armour rings that overlap like a crayfish's, ending in a flattened spike
    T = lambda y, z, w, h, b: ((0, y, z), w, h, b, (0, 1, -.18))
    out.append(tube('tail', [T(104, 116, 33, 28, 'body'), T(127, 112, 33, 28, {'body': .5, 'tail': .5}), T(129, 111.5, 25, 21, {'body': .3, 'tail': .7})], (1, 0, 0), lambda i, k: 'under' if i == 1 else 'plate', n=8, jitter=0, spin=0))
    out.append(tube('tail_mid', [T(118, 113, 24, 20, 'tail'), T(140, 108.5, 27.5, 22.5, 'tail'), T(149, 106.5, 24, 20, {'tail': .6, 'tail_2': .4}), T(151, 106, 17, 14, {'tail': .4, 'tail_2': .6})], (1, 0, 0), lambda i, k: 'under' if i == 2 else 'plate', n=8, jitter=0, spin=0))
    out.append(tube('tail_tip', [T(143, 108, 16, 14, 'tail_2'), T(158, 105, 18.5, 14.5, 'tail_2'), T(171, 102.5, 9.5, 8, 'tail_2')], (1, 0, 0), 'horn', n=8, jitter=0, spin=0, tip=(0, 184, 100.5), tip_bone='tail_2'))
    return out


def half(name, P, faces, bone):
    """A symmetrical mesh from its left half. Points with x = 0 are shared."""
    vs, idx = [], []
    for p in P:
        i = len(vs); vs.append(p)
        if p[0]:
            vs.append((-p[0], *p[1:])); idx.append((i, i + 1))
        else:
            idx.append((i, i))
    fs, ts = [], []
    for f, t in faces:
        for j in range(1, len(f) - 1):      # split here, so both sides use the same diagonals
            q = (f[0], f[j], f[j + 1])
            fs += [[idx[i][0] for i in q], [idx[i][1] for i in q][::-1]]; ts += [t, t]
    return poly(name, vs, fs, ts, bone)


# ---------------------------------------------------------------- head
MOUTH = [(0, -213, 124), (12, -208, 137), (20.5, -200, 130.5), (26, -193, 142), (34, -181, 138.5), (39, -173, 147), (45, -151, 148.5)]


def head():
    out = []
    # Skull: everything below the brow. H = under the brow, Q = lower lid and muzzle, m = upper teeth, n = inside of the mouth
    P = dict(H0=(0, -212, 151), H1=(13, -205, 156), H2=(20, -197, 161), H3=(31, -183, 166), H4=(41, -169, 170), H5=(44, -149, 172),
             Q0=(0, -217, 142), Q1=(14, -207, 145), Q2=(21, -200, 146.5), Q3=(32, -184, 153), Q4=(39, -175, 156), K=(47, -166, 157), K2=(46, -148, 158), hub=(0, -163, 176), hub2=(0, -146, 160))
    k = list(P); vs = list(P.values()); m = len(vs); vs += MOUTH; o = len(vs); vs += [(x * .8, y * .97 - 4.5, z + 4) for x, y, z in MOUTH]
    K = lambda s: [k.index(w) if w in k else (m + int(w[1:]) if w[0] == 'm' else o + int(w[1:])) for w in s.split()]
    f = [('H0 H1 Q1 Q0', 'plate_light'), ('Q0 Q1 m1 m0', 'plate_light'), ('Q1 Q2 m2 m1', 'plate'), ('Q2 Q3 m3 m2', 'plate'), ('Q3 Q4 m4 m3', 'plate'), ('Q4 K m5 m4', 'plate'), ('K K2 m6 m5', 'plate'),
         ('H1 H2 Q2 Q1', 'socket'), ('H2 H3 Q3 Q2', 'socket'), ('H3 H4 Q4 Q3', 'plate'), ('H4 K Q4', 'plate'), ('H4 H5 K2 K', 'plate')]
    f += [(f'hub H{i + 1} H{i}', 'under') for i in range(5)] + [('hub hub2 H5', 'under'), ('hub2 n0 n1 n2 n3 n4 n5 n6 m6 K2 H5', 'mouth')]
    f = [(K(a), t) for a, t in f] + [((m + i, m + i + 1, o + i + 1, o + i), 'mouth') for i in range(6)]
    out.append(half('skull', vs, f, 'head'))

    # Helmet: forehead shield and brow ridges in one thick plate that overhangs the eyes. L = lower edge, B = back edge
    h = dict(L0=(0, -219, 146), L1=(11, -214, 149.5), L2=(19, -204, 157), L3=(30, -189, 164), L4=(43, -170, 166), L5=(48, -152, 169), B2=(43, -148, 180), B1=(27, -147, 190), B0=(0, -147, 194),
             nb=(0, -214, 162), r1=(10, -210, 162), r2=(22, -201, 169), r3=(34, -185, 174), f0=(0, -200, 178), c1=(15, -187, 184), t1=(0, -181, 186), t0=(0, -163, 198), c2=(28, -165, 189), c3=(41, -161, 180))
    rim = ['L0', 'L1', 'L2', 'L3', 'L4', 'L5', 'B2', 'B1', 'B0']
    k = list(h); vs = list(h.values()); hub = V(0, -166, 170); o = len(vs); vs += [tuple(hub + (V(*h[r]) - hub) * .86) for r in rim]; mid = len(vs); vs.append((0, -170, 172))
    f = [('L0 L1 r1 nb', 'plate_light'), ('L1 L2 r2 r1', 'plate_light'), ('L2 L3 r3 r2', 'plate_light'), ('L3 L4 r3', 'plate_light'), ('nb r1 f0', 'plate'), ('r1 r2 c1 f0', 'plate'), ('r2 r3 c2 c1', 'plate'),
         ('f0 c1 t1', 'plate_light'), ('t1 c1 c2 t0', 'plate'), ('t0 c2 B1 B0', 'plate_light'), ('c2 c3 B2 B1', 'plate_light'), ('r3 c3 c2', 'plate'), ('r3 L4 c3', 'plate'), ('L4 L5 B2 c3', 'plate')]
    f = [([k.index(w) for w in a.split()], t) for a, t in f]
    for i in range(8):
        f += [((k.index(rim[i + 1]), k.index(rim[i]), o + i, o + i + 1), 'socket' if i < 5 else 'under'), ((mid, o + i + 1, o + i), 'under')]
    out.append(half('helmet', vs, f, 'head'))

    # Jaw: the same saw-tooth line 2.2 u lower, so a dark gap shows as the mouth. J = middle row, C = chin line
    T = [(x * .99, y + .6, z - 2.2) for x, y, z in MOUTH]
    J = [(0, -208, 116), (14, -201, 121), (26, -189, 126), (36, -172, 129), (42, -150, 136)]
    C = [(0, -198, 104), (12, -192, 111), (23, -184, 118), (33, -164, 117), (37, -148, 122)]
    I = [(x * .8, y * .97 - 4.5, z - 3) for x, y, z in MOUTH]
    vs = T + J + C + I + [(0, -146, 120)]       # 0-6 teeth, 7-11 J, 12-16 C, 17-23 inside, 24 the hinge
    f = [((0, 1, 8, 7), 'plate_light'), ((1, 2, 8), 'plate_light'), ((2, 3, 9, 8), 'plate'), ((3, 4, 9), 'plate'), ((4, 5, 10, 9), 'plate'), ((5, 6, 11, 10), 'plate')]
    f += [((7 + i, 8 + i, 13 + i, 12 + i), 'plate' if i else 'plate_light') for i in range(4)] + [((24, 16, 15, 14, 13, 12), 'skin_dark')]
    f += [((i + 1, i, 17 + i, 18 + i), 'mouth') for i in range(6)] + [((24, 17, 18, 19, 20, 21, 22, 23, 6, 11, 16), 'mouth')]
    out.append(half('jaw', vs, f, 'jaw'))
    # Dark core behind the teeth
    out.append(hull('gum', [(s * x * .82, y * .93 - 5, z + d) for s in (1, -1) for x, y, z in MOUTH for d in (5, -8)], 'mouth', 'head'))

    # Horn: a crescent that leaves the brow sideways and curls up to a point
    horn = tube('horn.L', [((15, -187, 173), 7, 8, 'head', (.7, -.7, 0)), ((27, -203, 171.5), 9, 10, 'head', (.75, -.65, .1)), ((33.5, -210.5, 175), 8, 9, 'head', (.6, -.5, .6)), ((37.5, -215.5, 182), 6, 7, 'head', (.25, -.3, .9)),
                           ((38, -218, 190), 3.6, 4.2, 'head', (-.1, -.15, 1))], (.7, .7, 0), lambda i, q: 'horn', n=7, jitter=0, spin=.25, tip=(35.5, -219, 200.5), tip_bone='head')

    # Eye: laid on the socket, a little in front of whichever socket face it crosses
    S = [[np.array(P[w], float) for w in t.split()] for t in ('H1 H2 Q2', 'H1 Q2 Q1', 'H2 H3 Q3', 'H2 Q3 Q2')]

    def on(x, z, lift):
        best = None
        for a, b, c in S:
            nrm = np.cross(b - a, c - a); y = a[1] - (nrm[0] * (x - a[0]) + nrm[2] * (z - a[2])) / nrm[1]
            uv = np.linalg.solve(np.array([[b[0] - a[0], c[0] - a[0]], [b[2] - a[2], c[2] - a[2]]]), np.array([x - a[0], z - a[2]]))
            miss = max(0, -uv[0], -uv[1], uv.sum() - 1)
            if best is None or miss < best[0]:
                best = (miss, y)
        return np.array([x + .35 * lift, best[1] - lift, z])
    eye = poly('eye.L', [on(x, z, 1.6) for x, z in ((16.5, 150.5), (17.8, 154.5), (22, 158.5), (28, 161), (29.5, 157.5), (26.3, 152.5), (21, 149.3))], [(0, 1, 2, 3, 4, 5, 6)], 'eye', 'head')
    pup = poly('eye_pupil.L', [on(x, z, 3) for x, z in ((21, 154.6), (22.8, 157.4), (24.8, 155), (22.9, 152))], [(0, 1, 2, 3)], 'pupil', 'head')
    side = [horn, eye, pup]
    return out + side + [mirror(p) for p in side]


# ---------------------------------------------------------------- claws
def arm():
    X = (1, 0, 0)
    out = [tube('collar.L', [((44, -74, 136), 38, 36, 'body', X), ((70, -80, 134), 33, 31, 'body', X), ((76, -81, 134), 33, 31, 'body', X), ((77, -81, 134), 26, 24, 'body', X)], (0, 1, 0),
                lambda i, k: ('skin', 'plate_dark', 'under')[i], n=10, jitter=0),
           # Upper arm: a six-sided armour block with its ridge towards the front
           tube('upper_arm.L', [((66, -81, 134), 23, 23, 'shoulder.L', X), ((84, -82, 134), 27, 27, {'shoulder.L': .5, 'upper_arm.L': .5}, X), ((112, -82, 133), 28, 27, 'upper_arm.L', (1, 0, .05)),
                                ((136, -80, 134), 23, 22, 'upper_arm.L', (1, 0, -.2)), ((139, -80, 133), 17, 16, 'upper_arm.L', (1, 0, -.2))], (0, 1, 0), lambda i, k: 'under' if i == 3 else 'plate', n=6, jitter=0, spin=0),
           # Soft joint skin between the armour blocks, then the wrist block (a crab's carpus) that turns the claw forward
           tube('wrist_skin.L', [((128, -80, 135), 16, 15, 'upper_arm.L', (1, 0, -.3)), ((146, -79, 128), 15, 15, {'upper_arm.L': .5, 'claw.L': .5}, (.7, 0, -.7)), ((156, -82, 104), 14, 14, 'claw.L', (.1, -.2, -1)), ((152, -98, 84), 13, 13, 'claw.L', (-.1, -.6, -.8))],
                (0, 1, 0), 'skin_dark', n=7, jitter=0),
           tube('wrist.L', [((139, -79, 134), 15, 14, {'upper_arm.L': .7, 'claw.L': .3}, (.8, 0, -.6)), ((146, -78.5, 130), 20.5, 19, {'upper_arm.L': .5, 'claw.L': .5}, (.75, 0, -.65)), ((154, -78, 117), 22, 20, {'upper_arm.L': .3, 'claw.L': .7}, (.4, 0, -.9)),
                            ((157, -78, 101), 19, 17, {'upper_arm.L': .15, 'claw.L': .85}, (.05, 0, -1)), ((156, -78, 90), 11, 10, 'claw.L', (0, 0, -1))], (0, 1, 0), 'plate', n=6, jitter=0, spin=0)]
    palm = [(180, -94, 142), (193, -92, 114), (195, -108, 75), (177, -118, 37), (162, -124, 23), (134, -140, 20), (102, -150, 84), (106, -110, 82), (118, -134, 119), (122, -98, 116), (133, -168, 98),
            (170, -163, 99), (121, -174, 62), (161, -166, 58), (110, -154, 60), (165, -90, 50), (150, -71, 92), (143, -149, 123), (192, -128, 92), (172, -138, 122)]
    out.append(hull('palm.L', palm, lambda c, n: 'plate_light' if n[1] < -.62 else 'plate', 'claw.L'))
    # Spine on the outer edge of the palm, as the front view shows
    out.append(tube('palm_spine.L', [((184, -98, 92), 10, 8, 'claw.L'), ((192.5, -97, 104), 7.5, 6, 'claw.L')], (0, 1, 0), 'plate_light', n=5, jitter=0, tip=(198, -95, 123), tip_bone='claw.L'))
    # Lip at the end of the palm
    ring = np.array([(119, -178, 64), (163, -169, 60), (172, -144, 38), (163, -127, 26), (131, -143, 22), (108, -156, 42), (105, -160, 60)], float)
    ax = unit(V(.12, .62, .77)); c = ring.mean(0)
    out.append(hull('palm_lip.L', [c + (q - c) * k + ax * h for q in ring for k, h in ((1.0, 0), (1.03, 5), (.9, 10))], 'plate_light', 'claw.L'))
    # A crab's claw has one fixed finger that grows out of the palm and one that swings on a hinge.
    # Both have a keel on the outside and a biting edge on the inside: `bite` points from one finger to the other.
    bite = unit(V(-22, -4, 26))
    fixed = [((146, -152, 47), 21, 22, {'claw.L': .8, 'finger.L': .2}, (-.1, -.5, -.9)), ((144, -165, 32), 22, 19, {'claw.L': .5, 'finger.L': .5}, (-.25, -.6, -.75)), ((136, -180, 17), 18, 15.5, 'finger.L', (-.6, -.65, -.5)),
             ((123, -193, 8.5), 12.5, 11.5, 'finger.L', (-.8, -.6, -.2)), ((107, -203, 5), 7, 7, 'finger.L', (-.85, -.5, .05))]
    swing = [((117, -161, 66), 14, 15, {'claw.L': .3, 'thumb.L': .7}, (-.75, -.6, -.1)), ((106, -177, 64), 15.5, 15, 'thumb.L', (-.6, -.7, -.35)), ((96, -192, 57), 13.5, 13, 'thumb.L', (-.4, -.6, -.7)),
             ((90.5, -202, 43), 9.5, 10, 'thumb.L', (-.1, -.4, -.9)), ((89.5, -207, 29), 5.5, 6, 'thumb.L', (.1, -.2, -1))]
    out.append(tube('finger.L', fixed, bite, 'horn', n=6, jitter=0, spin=0, tip=(90.5, -211, 5), tip_bone='finger.L'))
    out.append(tube('thumb.L', swing, -bite, 'horn', n=6, jitter=0, spin=0, tip=(91, -210, 14.5), tip_bone='thumb.L'))
    # Hinge: a round knuckle on each side of the swinging finger, sitting in the end of the palm
    pin = unit(np.cross(bite, V(-.7, -.65, -.2)))
    h0 = V(114, -161, 65)
    for i, s_ in enumerate((1, -1)):
        e1, e2 = bite, np.cross(pin, bite)
        out.append(hull(f'hinge_{i}.L', [h0 + pin * s_ * d + (e1 * np.cos(t) + e2 * np.sin(t)) * r for d, r in ((6, 11.5), (17, 10.5), (20.5, 5.5)) for t in np.arange(6) * np.pi / 3], 'plate_light', 'claw.L'))
    # Blunt crushing teeth: largest near the hinge, smaller to the tip
    for nm, R_, sd in (('finger', fixed, bite), ('thumb', swing, -bite)):
        E, D_ = [], []
        for r in R_:
            t = unit(np.array(r[4], float)); u = unit(sd - t * sd.dot(t)); E.append(np.array(r[0], float) + u * r[1]); D_.append(u)
        for i, pos in enumerate((1.25, 1.85, 2.45, 3.05)):
            j = int(pos); w = pos - j; q = E[j] * (1 - w) + E[j + 1] * w; u = unit(D_[j] * (1 - w) + D_[j + 1] * w); d = unit(E[j + 1] - E[j]); r = np.cross(d, u); z = 5.6 - i * 1.1
            out.append(hull(f'{nm}_tooth_{i}.L', [q + d * z * a + r * z * b_ - u * 3 for a, b_ in ((1.05, 0), (-1.05, 0), (0, .9), (0, -.9))] + [q + d * z * a + u * z * .55 for a in (.45, -.35)], 'plate_light', nm + '.L'))
    return out


# ---------------------------------------------------------------- legs
def leg(n):
    a, b, c, d = LEGS[n]; k = KNEE[n]
    T, S, F = f'thigh_{n}.L', f'shin_{n}.L', f'foot_{n}.L'
    x0 = LEG_X[n]
    g = .88 if n == 'front' else 1.0        # the front pair is slimmer, so the legs don't merge from the side
    D = (.45, 0, -.9)
    H = (.8, 0, -.6)
    r = lambda x, y, z, w, h, bone, t=(0, 0, -1): ((x, y, z), w * g, h * g, bone, t)
    out = [tube(f'socket_{n}.L', [r(x0 - 34, a, 118, 34, 30, 'body', H), r(x0 + 9, a, 97, 34, 26, 'body', H), r(x0 + 14, a, 94, 33, 25, 'body', H), r(x0 + 13, a, 94, 27, 20, 'body', H)], (0, 1, 0),
                lambda i, q: ('skin', 'plate_dark', 'under')[i], n=10, jitter=0),
           # Thigh armour ends in an open cuff that overlaps the shin
           tube(f'thigh_{n}.L', [r(x0 - 16, a, 119, 24, 21, T, D), r(x0 - 2, a, 104, 28, 25, T, (.3, 0, -1)), r(x0 + 3, (a + k) / 2, 85, 29, 26, T), r(x0 + 3, k, 69, 28, 25, T), r(x0 + 3, k, 71, 20, 18, T)], (0, 1, 0),
                lambda i, q: 'under' if i == 3 else 'plate', n=8, jitter=0),
           tube(f'shin_{n}.L', [r(x0 + 2, k, 80, 18, 16, {T: .5, S: .5}), r(x0 + 2, k, 64, 22, 20, S, (0, .15, -1)), r(x0 + .5, (k + 2 * c) / 3 + 2, 51, 28.5, 24, S, (0, .1, -1)), r(x0, (k + 4 * c) / 5 + 1, 38, 26, 22, S, (0, .05, -1)), r(x0, c, 27, 25, 21, {S: .6, F: .4})], (0, 1, 0), 'plate_dark', n=8, jitter=0),
           tube(f'foot_{n}.L', [r(x0, c, 30, 22, 18, {S: .5, F: .5}), r(x0, c, 26, 26.5, 22.5, F), r(x0 + 1, c, 11, 29, 25, F), r(x0 + 1, c + 2, 0, 30.5, 25, F)], (0, 1, 0), 'plate_dark', n=8, jitter=0)]
    # Pointed knee guard, tucked under the cuff
    q = V(.92, -.39, 0); w_ = V(.39, .92, 0); o = V(x0 + 2, k, 0)
    cuff = out[1]
    for i in range(24, 40):     # the lower edge of the cuff rises to a point above the knee guard
        e = cuff.v[i] - (o + V(1, 0, 0)); e[2] = 0
        cuff.v[i][2] += 14 * max(0, unit(e).dot(q)) ** 2 - 4
    out.append(hull(f'knee_{n}.L', [o + q * u * g + w_ * w * g + V(0, 0, z) for u, w, z in ((17, -15, 73), (17, 15, 73), (24, 0, 84), (31, 0, 63), (24, -14, 59), (24, 14, 59), (26, 0, 43), (8, 0, 60))], 'plate_light', S))
    dv = unit(V(*d, 0))
    for i, deg in enumerate((-55, 0, 55)):
        t = np.radians(deg); u = V(dv[0] * np.cos(t) - dv[1] * np.sin(t), dv[0] * np.sin(t) + dv[1] * np.cos(t), 0); s_ = V(-u[1], u[0], 0); o = V(x0 + 1, c, 0) + u * 19 * g
        out.append(hull(f'toe_{n}_{i}.L', [o + s_ * x * g + u * y * g + V(0, 0, z) for x, y, z in ((11, 0, 0), (-11, 0, 0), (9.5, 1, 12), (-9.5, 1, 12), (0, 1, 21), (0, 12, 15), (6.5, 11, 0), (-6.5, 11, 0), (0, 23, -1))], 'horn', F))
    return out


def build(snap='build/snap.json'):
    left = arm() + leg('front') + leg('mid') + leg('rear')
    parts = [shell()] + body() + head() + left + [mirror(p) for p in left]
    if snap and os.path.exists(snap):       # small corrections found by snap_outline.py
        S_ = json.load(open(snap))
        for p in parts:
            if p.name in S_ and len(S_[p.name]) == len(p.v):
                p.v = p.v + np.array(S_[p.name])
    return parts
