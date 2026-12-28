"""Sky-crested wyvern: every number is read off the reference sheet, in u (one sheet pixel). See kit.py for axes.

`S(x, y)` turns a point of side.png-at-3.571x into (y, z), and `F(x, y)` a point of front.png-at-4x into (x, z); those are the
enlargements the drawing was measured on.
"""
import json
import os

import numpy as np
from kit import Part, V, as_w, fur, hull, mirror, poly, tube, unit

SCALE = 3.0 / 378.0     # the horn tips are 378 u above the ground and the wyvern stands 3.0 m tall

S = lambda x, y: ((x - 600) / 3.5714, (1450 - y) / 3.5714)
F = lambda x, y: (abs(898 - x) / 4, (1624 - y) / 4)

JOINTS = {
    'root': ((0, 40, 0), (0, 40, 40), None),
    'hips': ((0, 96, 118), (0, 60, 140), 'root'),
    'spine': ((0, 60, 140), (0, 18, 178), 'hips'),
    'chest': ((0, 18, 178), (0, -26, 215), 'spine'),
    'neck_1': ((0, -26, 215), (0, -37, 252), 'chest'),
    'neck_2': ((0, -37, 252), (0, -45, 290), 'neck_1'),
    'head': ((0, -45, 295), (0, -140, 288), 'neck_2'),
    'jaw': ((0, -72, 294), (0, -136, 275), 'head'),
    'upper_arm.L': ((46, -10, 204), (97, 20, 155), 'chest'),
    'forearm.L': ((97, 20, 155), (100, -54, 32), 'upper_arm.L'),
    'hand.L': ((100, -54, 32), (116, -80, 8), 'forearm.L'),
    'claw_1.L': ((112, -76, 16), (114, -108, 0), 'hand.L'),
    'claw_2.L': ((126, -66, 16), (139, -88, 0), 'hand.L'),
    'digit1_1.L': ((106, -44, 27), (175, 99, 108), 'forearm.L'),
    'digit1_2.L': ((175, 99, 108), (193.5, 162, 192), 'digit1_1.L'),
    'digit1_3.L': ((193.5, 162, 192), (163, 198, 290), 'digit1_2.L'),
    'digit2_1.L': ((104, -47, 36), (137, 67, 146), 'forearm.L'),
    'digit2_2.L': ((137, 67, 146), (119, 118, 250), 'digit2_1.L'),
    'digit3_1.L': ((101, -49, 42), (112, 36, 152), 'forearm.L'),
    'digit3_2.L': ((112, 36, 152), (105, 73, 220), 'digit3_1.L'),
    'thigh.L': ((28, 88, 128), (47, 60, 76), 'hips'),
    'shin.L': ((47, 60, 76), (35, 98, 56), 'thigh.L'),
    'foot.L': ((35, 98, 56), (41, 84, 20), 'shin.L'),
    'toes.L': ((41, 84, 20), (52, 52, 8), 'foot.L'),
    'tail_1': ((0, 112, 110), (0, 150, 88), 'hips'),
    'tail_2': ((0, 150, 88), (0, 186, 69), 'tail_1'),
    'tail_3': ((0, 186, 69), (0, 222, 53), 'tail_2'),
    'tail_4': ((0, 222, 53), (0, 262, 50), 'tail_3'),
    'tail_5': ((0, 262, 50), (0, 308, 52), 'tail_4'),
    'tail_6': ((0, 308, 52), (0, 366, 55), 'tail_5'),
}
for b, (h, t, p) in list(JOINTS.items()):
    if b.endswith('.L'):
        q = lambda v: (-v[0], v[1], v[2])
        JOINTS[b[:-2] + '.R'] = (q(h), q(t), p[:-2] + '.R' if p.endswith('.L') else p)


def ring(top, bottom, w, bone):
    """Cross-section from its highest and lowest point in the side view and its half width in the front view."""
    a, b = np.array(S(*top)), np.array(S(*bottom))
    c, d = (a + b) / 2, a - b
    t = unit(V(0, d[1], -d[0]))     # the way along the body, tail to head reversed
    return ((0, *c), w / .95, np.linalg.norm(d) / 2, bone, tuple(t))


def limb(front, back, x, w, bone):
    """Limb section from its front and back edge in the side view, and its centre and half width in the front view."""
    f, b = np.array(S(*front)), np.array(S(*back))
    c, d = (f + b) / 2, b - f
    return ((x, *c), w / .95, np.linalg.norm(d) / 2 / .95, bone, tuple(unit(V(0, d[1], -d[0]))))


def body():
    mix = lambda a, b, k=.5: {a: k, b: 1 - k}
    rings = [
        ring((440, 290), (340, 440), 19, 'head'),
        ring((495, 330), (380, 482), 20.5, mix('head', 'neck_2')),
        ring((527, 415), (400, 530), 21, 'neck_2'),
        ring((540, 500), (388, 585), 21, mix('neck_2', 'neck_1')),
        ring((550, 575), (370, 650), 22.5, 'neck_1'),
        ring((610, 607), (384, 712), 26, mix('neck_1', 'chest')),
        ring((700, 640), (412, 800), 39, 'chest'),
        ring((790, 680), (452, 880), 40, mix('chest', 'spine')),
        ring((880, 740), (570, 950), 34, 'spine'),
        ring((960, 840), (700, 1030), 32, mix('spine', 'hips')),
        ring((1040, 958), (840, 1110), 25, 'hips'),
        ring((1100, 1025), (955, 1125), 21, mix('hips', 'tail_1')),
        ring((1200, 1130), (1100, 1182), 16, mix('tail_1', 'tail_2')),
        ring((1300, 1197), (1200, 1243), 13, mix('tail_2', 'tail_3')),
        ring((1420, 1240), (1330, 1290), 9.5, mix('tail_3', 'tail_4')),
        ring((1560, 1250), (1520, 1297), 7, mix('tail_4', 'tail_5')),
        ring((1690, 1252), (1690, 1278), 4.5, mix('tail_5', 'tail_6')),
    ]

    def tag(i, k):
        # ten columns; the two either side of the keel carry the pale belly plates
        if i >= 13:
            return 'body'
        return (('belly', 'belly_2')[i % 2] if i < 8 else 'belly_low') if k in KEEL else ('belly_dark' if k in KEEL2 and i < 10 else 'body')
    p = tube('body', rings, (1, 0, 0), tag, n=10, jitter=0, seed=4, sym=True, tip=(0, *S(1908, 1256)), tip_bone='tail_6')
    # Chest plates: the keel points of each ring slide towards the tail, so the plates read as chevrons from the front
    for i in range(3, 11):
        k = [j for j in range(10 * i, 10 * i + 10)]
        low = max(k, key=lambda j: np.dot(p.v[j] - p.v[k].mean(0), np.array([0, *S(*BELOW[i])]) - p.v[k].mean(0)))
        nxt = p.v[low + 10] - p.v[low]
        p.v[low] = p.v[low] + nxt * .3
    return p


KEEL, KEEL2 = (1, 2), (0, 3)      # the columns of the belly
BELOW = {3: (388, 585), 4: (370, 650), 5: (384, 712), 6: (412, 800), 7: (452, 880), 8: (570, 950), 9: (700, 1030), 10: (840, 1110)}


def curve(a, b, c, t):
    a, b, c = V(*a), V(*b), V(*c)
    return a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t ** 2


def claw(name, root, bend, tip, half, side, bone, tag='claw', n=5):
    """A hooked claw: thick at the root, bending through `bend` to a point."""
    rings = [((curve(root, bend, tip, t)), half * k, half * k * 1.15, bone) for t, k in ((0, 1), (.38, .86), (.72, .5))]
    return tube(name, rings, side, tag, n=n, jitter=0, seed=1, tip=tip)


def digit(name, talon, root, tip, w, bone, high=13.0):
    """A finger or toe: a shaft from the foot to a raised knuckle, then a short end joint with the claw growing out of it."""
    r, t = V(*root), V(*tip)
    flat = (t - r) * V(1, 1, 0)
    f, side = unit(flat), unit(V(-flat[1], flat[0], 0))
    at = lambda k, h: r * V(1, 1, 0) + flat * k + V(0, 0, h)
    return [tube(name, [(at(-.1, 9), w * .95, 6.5, bone, f), (at(.16, 8.5), w * .85, 5.8, bone, f), (at(.36, high - 3), w * 1.08, 7.4, bone, f), (at(.6, high - 5.5), w * .8, 5, bone, unit(f + V(0, 0, -.5)))],
                 side, 'light', n=6, jitter=0, seed=1, spin=0),
            claw(talon, at(.5, high - 3), at(.86, high + 1.5), t, w * .74, side, bone)]


def feather(name, root, tip, width, normal, tag, bone, arc=0.0, thick=2.2):
    """A leaf-shaped feather with a ridge. `arc` bows its middle outwards along the normal."""
    root, tip = V(*root), V(*tip)
    d = unit(tip - root)
    q = unit(V(*normal) - d * V(*normal).dot(d))
    mid = (root + tip) / 2 + q * arc
    rings = [(curve(root, mid, tip, t), width * k, thick * h, bone) for t, k, h in ((0, .55, 1.3), (.4, 1, 1.2), (.74, .62, .8))]
    return tube(name, rings, np.cross(q, d), tag, n=4, jitter=0, seed=1, tip=tip, spin=0)


def shoulders():
    a = hull('trap.L', [(0, *S(560, 600)), (8, *S(520, 560)), (20, *S(430, 640)), (25, -14, 236), (45, -13, 221), (45, 0, 213), (27, 12, 226),
                        (0, *S(640, 625)), (36, -32, 200), (30, 30, 205), (0, 20, 200)], 'body', 'chest')
    # The chest muscle runs from the breastbone out to the upper arm
    U = 'upper_arm.L'
    d = tube('pec.L', [((2, -30, 188), 5, 11, 'chest'), ((20, -35, 190), 11, 15, 'chest'), ((40, -23, 191), 10.5, 13.5, mix2('chest', U, .6)), ((58, -10, 184), 7, 8, U), ((72, 0, 174), 4, 5, U)], (0, -1, .2), 'body', n=6, jitter=0, seed=2)
    # Muscle from the shoulder blade back along the ribs, over the root of the wing
    c = hull('back.L', [(20, *S(620, 620)), (14, *S(740, 655)), (12, *S(835, 700)), (30, *S(748, 757)), (36, *S(628, 725)), (38, *S(620, 670)), (26, *S(835, 712)), (0, *S(700, 720))],
             'dark', 'chest')
    return [a, c, d]


def mix2(a, b, k=.5):
    return {a: k, b: 1 - k}


def arm():
    U, A, H = 'upper_arm.L', 'forearm.L', 'hand.L'
    # The shoulder muscle is part of the arm: a rounded cap, paler on its outer side, that narrows to a point halfway down
    muscle = lambda i, k: 'light' if (i < 3 and k in (0, 1, 7, 6)) or (i == 3 and k in (0, 7)) else 'body'
    a = tube('arm.L', [
        ((32, -13, 208), 11, 15, 'chest'),
        ((45, -12, 206), 18.5, 24, mix2('chest', U, .4)),
        ((61, -4, 191), 18, 22.5, U),
        ((80, 9, 172), 13, 15, U),
        ((93, 13, 161), 12.8, 13.5, mix2(U, A, .75)),
        ((99, 14.5, 147), 12, 14.5, mix2(U, A, .25)),
        ((101, 2, 125), 12, 15, A),
        ((101, -18, 92), 11, 14, A),
        ((100, -38, 60), 10.5, 13, A),
        ((100, -54, 33), 11, 13, mix2(A, H)),
        ((104, -58, 17), 13, 14, H)], (1, .1, 0), muscle, n=8, jitter=.02, seed=9, stagger=.12)
    out = [a]
    # Wrist: where the wing fingers fan out of the forearm
    out.append(hull('wrist.L', [(93, -53, 40), (90, -48, 26), (108, -57, 40), (115, -40, 21), (115, -36, 31), (108, -37, 44), (100, -43, 48), (110, -52, 14), (91, -52, 16), (93, -62, 28), (109, -63, 24)], 'body', mix2(A, H, .7)))
    out.append(hull('palm.L', [(95, -44, 2), (95, -64, 2), (89, -62, 20), (88, -48, 22), (104, -80, 14), (107, -80, 3), (121, -73, 3), (123, -71, 14), (119, -58, 22), (114, -46, 14),
                               (110, -46, 2), (106, -70, 25)], 'body', H))
    for i, (r, m, t, w, b) in enumerate([((104, -72, 9), (112, -98, 16), (115, -108.5, -1), 5.8, 'claw_1.L'), ((117, -64, 9), (132, -81, 16), (139.5, -89, 0), 5.8, 'claw_2.L')]):
        out += digit(f'finger_{i}.L', f'talon_{i}.L', r, t, w, b)
    # Thumb: two joints and a claw, pointing back
    out.append(tube('thumb.L', [((102, -60, 13), 6.2, 6.5, H), ((102, -49, 14), 4.8, 5, H), ((102, -42, 15), 5.6, 5.6, H), ((102, -36, 14), 4, 4.2, H)], (1, 0, 0), 'light', n=6, jitter=0, seed=1))
    out.append(claw('spur.L', (102, -41, 15), (102, -29, 18), (102, *S(516, 1398)), 3.8, (1, 0, 0), H))
    return out


def bone_path(name, pts, side, tip, tip_bone):
    """A wing finger: square rod with a claw. pts: (centre, half width, half depth, bone)."""
    rod = tube(name, pts, side, 'bone', n=4, jitter=0, seed=3)
    c, t = V(*pts[-1][0]), V(*tip)
    d = unit(t - c)
    hook = claw(name.replace('.L', '_claw.L'), c - d * 3, c * .45 + t * .55 + V(*CURL.get(name, (0, 0, 0))), tip, 3.2 if '3' in name else 4.9, side, tip_bone)
    return [rod, hook]


CURL = {'digit1.L': (6, 9, 0), 'digit2.L': (7, 6, 0)}


def digits():
    out = []
    d = lambda n, k: f'digit{n}_{k}.L'
    # Thin shafts between swollen joints, as in a bat's hand
    out += bone_path('digit1.L', [((108, -47, 22), 5.4, 6.6, 'forearm.L'), ((130, 4, 54), 4, 5.4, d(1, 1)), ((160, 71, 90), 3.8, 5.2, d(1, 1)), ((174.5, 98.5, 108), 5, 6.4, mix2(d(1, 1), d(1, 2))), ((180, 117, 133), 3.8, 5.1, d(1, 2)),
                                  ((188, 144, 169), 3.6, 5, d(1, 2)), ((193, 161.5, 192), 4.8, 6.2, mix2(d(1, 2), d(1, 3))), ((186, 170, 215), 3.6, 5, d(1, 3)), ((163, 197, 288), 4, 5, d(1, 3))], (1, 0, -.4), (148, 202, 327), d(1, 3))
    out += bone_path('digit2.L', [((103, -49, 32), 4.6, 5.4, 'forearm.L'), ((129, 38, 118), 3.5, 4.2, d(2, 1)), ((137, 66, 146), 4.9, 5.7, mix2(d(2, 1), d(2, 2))), ((132.5, 80, 175), 3.4, 4.2, d(2, 2)), ((119, 117, 249), 3.7, 4.5, d(2, 2))],
                     (1, 0, 0), (106, 125, 275), d(2, 2))
    out += bone_path('digit3.L', [((100, -50, 40), 4.2, 4.8, 'forearm.L'), ((109, 17, 126), 2.9, 3.5, d(3, 1)), ((111, 36, 151), 4.2, 4.8, mix2(d(3, 1), d(3, 2))), ((109.5, 45, 169), 2.8, 3.4, d(3, 2)), ((106, 69, 213), 3, 3.4, d(3, 2))],
                     (1, 0, 0), (104.5, 74, 229), d(3, 2))
    return out


def wadd(a, b, k=.5):
    a, b = as_w(a), as_w(b)
    return {n: a.get(n, 0) * k + b.get(n, 0) * (1 - k) for n in {*a, *b}}


def shell(name, grid, weights, tag, thick=.9):
    """A sheet of membrane given as rows of points, turned into a thin closed skin so that it shows from both sides."""
    R, C = len(grid), len(grid[0])
    P = np.array(grid, float).reshape(-1, 3)
    W = [as_w(w) for row in weights for w in row]
    tri, tg = [], []
    for i in range(R - 1):
        for j in range(C - 1):
            a, b, c, d = i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j
            for t in ([(a, b, c), (a, c, d)] if (j % 2 == 0) else [(a, b, d), (b, c, d)]):
                if np.linalg.norm(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])) > 1e-3:
                    tri.append(t)
                    tg.append(tag)
    nrm = np.zeros_like(P)
    for t in tri:
        nrm[list(t)] += np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    n = len(P)
    faces = tri + [(c + n, b + n, a + n) for a, b, c in tri]
    count = {}
    for t in tri:
        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            count[e] = 1
    rim = [e for e in count if (e[1], e[0]) not in count]
    faces += [f for a, b in rim for f in ((b, a, a + n), (b, a + n, b + n))]
    return Part(name, np.r_[P + nrm * thick, P - nrm * thick], faces, tg * 2 + [tag] * (2 * len(rim)), W * 2)


def membrane():
    d = lambda n, k: f'digit{n}_{k}.L'

    def col(path):
        """Seven points along a finger: (points, bone per stretch, how the seven are shared out)."""
        out, w = [], []
        for (a, b, bone, nxt), ks in path:
            for k in ks:
                out.append(V(*a) * (1 - k) + V(*b) * k)
                w.append(bone if k < 1 or not nxt else mix2(bone, nxt))
        return out, w
    J = JOINTS
    seg = lambda n, k, nxt=None: (J[d(n, k)][0], J[d(n, k)][1], d(n, k), nxt)
    D1 = col([(seg(1, 1, d(1, 2)), (.05, .5, 1)), (seg(1, 2, d(1, 3)), (.5, 1)), (seg(1, 3), (.5, .97))])
    D2 = col([(seg(2, 1, d(2, 2)), (.05, .35, .68, 1)), (seg(2, 2), (.33, .66, .97))])
    D3 = col([(seg(3, 1, d(3, 2)), (.05, .35, .68, 1)), (seg(3, 2), (.33, .66, .97))])
    A = ([(100, -46, 44), (101, -24, 88), (101, 2, 128), (97, 24, 156), (72, 12, 186), (40, 18, 200), (24, 64, 205)],
         ['forearm.L', 'forearm.L', 'forearm.L', mix2('forearm.L', 'upper_arm.L'), 'upper_arm.L', 'chest', mix2('chest', 'spine')])

    def between(P, Q, end, bulge, k=.5):
        pts = [np.array(a) * k + np.array(b) * (1 - k) for a, b in zip(P[0], Q[0])]
        w = [wadd(a, b, k) for a, b in zip(P[1], Q[1])]
        for i in range(1, 6):
            t = np.cross(np.array(P[0][i]) - Q[0][i], pts[i + 1] - pts[i - 1])
            pts[i] = pts[i] + unit(t) * bulge * (1 if i % 2 else .3)
        pts[6] = V(*end)
        return pts, w
    # Free edge of each panel, read off both views: it hangs in a curve between the claws
    m12 = [between(D1, D2, e, b, k) for e, b, k in (((154, 168, 263), 3, .75), ((143, *S(1140, 571)), 4.5, .5), ((131, 134, 247), 3, .25))]
    m23 = [between(D2, D3, (111, 86, *S(0, 677)[1:]), 4)]
    m3a = [between(D3, A, e, b, k) for e, b, k in (((99, 68, 208), 2, .8), ((92, 62, 197.5), 4, .55), ((62, 60, 202), 2, .25))]
    cols = [D1, *m12, D2, *m23, D3, *m3a, A]
    out = [shell('membrane.L', [c[0] for c in cols], [c[1] for c in cols], 'skin')]
    U, B, X = 'upper_arm.L', 'forearm.L', 'chest'
    out.append(shell('web.L', [[(18, -12, 154), (50, -14, 160), (64, -19, 152), (74, -24, 146), (87, -40, 90), (97, -56, 42)], [(42, -8, 188), (70, 2, 176), (82, 8, 164), (92, 12, 152), (98, -16, 95), (100, -50, 38)]],
                     [[X, mix2(X, U, .4), U, mix2(U, B), B, B], [X, U, U, mix2(U, B), B, B]], 'skin_dark'))
    return out


def leg():
    T, H, O, G = 'thigh.L', 'shin.L', 'foot.L', 'toes.L'
    out = [tube('leg.L', [
        ((20, 84, 136), 14, 26, 'hips', (.2, -.2, -1)),
        ((32, 80, 121), 19, 30, mix2('hips', T), (.3, -.3, -1)),
        ((41, 71, 100), 18.5, 27, T, (.3, -.4, -1)),
        ((46, 62, 79), 14.5, 19, mix2(T, H), (0, .3, -1)),
        limb((812, 1219), (882, 1160), 42, 12.5, H),
        limb((868, 1253), (930, 1218), 37, 9, H),
        limb((900, 1274), (984, 1262), 36, 7.8, mix2(H, O)),
        limb((884, 1322), (954, 1320), 38, 7.6, O),
        limb((856, 1362), (928, 1374), 40.5, 9.5, mix2(O, G)),
        limb((838, 1398), (924, 1408), 42, 11, G)], (1, 0, 0), 'body', n=8, jitter=.02, seed=12, stagger=.06)]
    out.append(hull('hock.L', [(30, *S(925, 1225)), (41, *S(925, 1225)), (29, *S(968, 1268)), (42, *S(968, 1268)), (35, *S(988, 1264)), (33, *S(977, 1227)), (35, *S(945, 1236))], 'light', H))
    # Instep: the long foot bones run down from the ankle to the ball of the foot, with an arch under them
    out.append(tube('foot.L', [((36.5, 94, 9), 6.8, 6.5, G, (.12, -1, 0)), ((39, 83, 12), 8.5, 10, G, (.2, -1, -.1)), ((44, 70, 11.5), 11, 7.5, G, (.25, -1, -.2)), ((48, 59, 8.5), 12, 6.5, G, (.25, -1, -.1))],
                    (1, .2, 0), 'body', n=8, jitter=0, seed=2))
    # The back toe has a short knuckle of its own
    out.append(tube('hind_toe.L', [((38, 88, 13), 5.6, 6, G), ((36, 95, 14), 4.3, 4.8, G), ((33.5, 100, 14.5), 4.8, 5, G), ((32.5, 104, 12.5), 3.6, 3.8, G)], (1, .2, 0), 'light', n=6, jitter=0, seed=1))
    out.append(claw('heel.L', (33.5, 100, 14), (31, 108, 17.5), (30, *S(982, 1432)), 3.5, (1, 0, 0), G))
    for i, (r, t, w) in enumerate([((40, 67), (39, 30), 5), ((48.5, 64), (60, 33), 5.2), ((53, 69), (77, 45), 5)]):
        out += digit(f'toe_{i}.L', f'toeclaw_{i}.L', (*r, 8), (*t, .5), w, G)
    return out


def head():
    # Stations from beak to skull: y, top, brow edge (x, z), widest (x, z), upper lip (x, z)
    st = [(-140, 296, (1.8, 292), (3.5, 285), (2.5, 276)),
          (-129, 303, (3.2, 298), (8, 290), (6, 279)),
          (-113, 312, (4.8, 306), (12.5, 297), (11, 284)),
          (-99, 325, (7, 317.5), (18, 304), (16, 289.5)),
          (-84, 335, (12, 327), (25, 310), (22, 296.5)),
          (-66, 335, (17, 327), (27, 310), (22, 298)),
          (-48, 326, (14, 318), (19, 306), (14, 290))]
    vs, fs, ts = [(0, -143.5, 270)], [], []
    row = []
    for y, t, a, b, c in st:
        i = len(vs)
        vs += [(0, y, t), (a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]), (0, y + 3, c[1] + 2), (-c[0], y, c[1]), (-b[0], y, b[1]), (-a[0], y, a[1])]
        row.append(i)
    tg = ['crest', 'light', 'light', 'mouth', 'mouth', 'light', 'light', 'crest']
    for r in range(len(row) - 1):
        for k in range(8):
            a, b = row[r] + k, row[r] + (k + 1) % 8
            c, d = row[r + 1] + (k + 1) % 8, row[r + 1] + k
            f = [(a, d, c), (a, c, b)] if (k < 4) == bool(r % 2) else [(a, d, b), (b, d, c)]
            fs += f
            ts += [tg[k]] * 2
    for k in range(8):
        fs.append((0, row[0] + k, row[0] + (k + 1) % 8))
        ts.append('beak')
        if 0 < k < 7:
            fs.append((row[-1], row[-1] + k + 1 if k < 7 else row[-1], row[-1] + k))
            ts.append('body')
    out = [Part('head', vs, fs, ts, [as_w('head')] * len(vs))]
    js = [(-139, 2, 276, 273.5), (-127, 6, 280, 271.5), (-114, 10, 285, 276.5), (-103, 13.5, 290, 280), (-92, 17, 295, 279), (-78, 20.5, 300, 275.5), (-65, 20, 300, 279), (-54, 14, 299, 285)]
    out.append(tube('jaw', [((0, y, (a + b) / 2), w * 1.05, (a - b) / 2 * 1.155, 'jaw', (0, 1, 0)) for y, w, a, b in js], (1, 0, 0), 'body', n=6, jitter=0, seed=1, spin=0))
    for s in (1, -1):
        L = '.L' if s > 0 else '.R'
        m = lambda *p: [(s * a, b, c) for a, b, c in p]
        out.append(hull('socket' + L, m((12.5, -107, 308.5), (17.5, -100.5, 314), (23.5, -89.5, 316), (25, -88, 313), (23.5, -91, 307.5), (19.5, -98, 305), (15, -104.5, 306), (12, -92, 310)), 'socket', 'head'))
        order = lambda n: tuple(range(n)) if s < 0 else tuple(range(n))[::-1]
        out.append(poly('eye' + L, m((16.4, -103.4, 309.3), (19.2, -99.8, 313), (23.2, -92.2, 313.6), (24.2, -91.6, 310.6), (21.8, -97.2, 307)), [order(5)], 'eye', 'head'))
        out.append(poly('pupil' + L, m((19.4, -100.9, 310.4), (20.2, -99.6, 313.1), (21.6, -97.3, 313.3), (22, -97.6, 309.4), (21, -99.5, 308.2)), [order(5)], 'pupil', 'head'))
        out.append(poly('pupil_glint' + L, m((19.8, -101.4, 311.3), (20.4, -100.4, 312.9), (21.4, -98.8, 312.6), (21, -99.8, 311)), [order(4)], 'glint', 'head'))
        out.append(hull('nostril' + L, m((5.2, -133, 296.8), (8.2, -128, 298), (8.8, -127, 295.8), (7, -131.5, 294.6), (4, -129, 296)), 'dark', 'head'))
        out.append(hull('brow' + L, m((6.5, -113, 308), (11, -109.5, 308.5), (22, -98, 314.5), (29, -84, 318), (28, -70, 324), (17, -78, 331), (8, -100, 321), (10, -88, 312), (4, -108, 311)), 'body', 'head'))
        # Horn
        out.append(tube('horn' + L, [((s * 14, -78, 318), 9, 11, 'head'), ((s * 19.5, -67, 333), 7.5, 8.5, 'head'), ((s * 25.5, -53, 346.5), 6, 6.4, 'head'), ((s * 29, -37.5, 353), 5.4, 6, 'head'), ((s * 30, -26.5, 363), 3.6, 4, 'head')],
                        (1, 0, 0), lambda i, k: 'body' if i <= 1 else 'horn', n=6, jitter=.02, seed=2, tip=(s * 28.5, *S(539, 111))))
        # Fins behind the cheek
        for i, (r, t, w) in enumerate([((14, -80, 312), (37.5, -44, 335), 10), ((15, -84, 306), (37, -49, 314), 9), ((15, -84, 300), (35, -54, 304), 7), ((13, -84, 296), (31.5, -57, 295), 6)]):
            out.append(feather(f'cheek_{i}' + L, (s * r[0], *r[1:]), (s * t[0], *t[1:]), w * .8, (s, -.6, .2), 'light' if i else 'body', 'head', arc=3, thick=3))
        # A second layer behind, darker, filling the gap between cheek and horn
        for i, (r, t, w) in enumerate([((17, -74, 322), (33, -36, 331), 6.5), ((18, -72, 314), (33, -38, 320), 6), ((18, -72, 305), (31, -44, 308), 5.5)]):
            out.append(feather(f'ruff_{i}' + L, (s * r[0], *r[1:]), (s * t[0], *t[1:]), w, (s, 0, .2), 'dark', 'head', arc=2, thick=2.5))
        out.append(fur('crest_side' + L, (s * 7, -88, 330), (s * 9.5, *S(336, 204)), 5, (s * .4, -.8, .6), 'crest', 'head', up=2, under=6, drop=1))
        out.append(fur('crest_low' + L, (s * 4, -98, 322), (s * 5.5, *S(281, 249)), 2.6, (s * .4, -.8, .6), 'crest', 'head', up=1.5, under=5, drop=1))
        out.append(feather('quill' + L, (s * 14, -58, 321), (s * 19, *S(556, 262)), 6.5, (s, 0, .7), 'horn', 'head', arc=3))
    out.append(hull('nape', [(x * s, *S(a, b)) for s in (1, -1) for x, a, b in ((17, 330, 300), (14, 400, 262), (19, 400, 330), (18, 470, 330), (9, 440, 278), (18, 380, 400))], 'body', 'head'))
    out.append(fur('crest_mid', (0, -78, 328), (0, *S(432, 146)), 10, (0, -.8, .6), 'crest', 'head', up=3.5, under=9, drop=2, at=.24))
    return out


def spikes():
    out = []
    # Drawn feathers on the ridge of the neck, then a shorter pair tucked under each gap
    nape = [((400, 262), (563, 252), 8, 'head', 3), ((425, 283), (606, 330), 9, 'head', 6), ((478, 330), (608, 415), 9, 'neck_2', 6), ((508, 388), (587, 483), 8.5, 'neck_2', 5), ((522, 452), (569, 544), 7.5, 'neck_2', 4)]
    for i, (r, t, w, b, a) in enumerate(nape):
        out.append(feather(f'nape_{i}', (0, *S(*r)), (0, *S(*t)), w, (0, .5, 1), 'horn', b, arc=a, thick=4))
    pairs = [((440, 300), (578, 300), 'head'), ((478, 345), (592, 375), 'neck_2'), ((505, 400), (590, 450), 'neck_2'), ((520, 462), (570, 512), 'neck_2')]
    for i, (r, t, b) in enumerate(pairs):
        for s, L in ((1, '.L'), (-1, '.R')):
            out.append(feather(f'nape_side_{i}' + L, (s * 11, *S(*r)), (s * 15, *S(*t)), 7, (s * .8, .4, .6), 'dark', b, arc=2, thick=3))
    back = [((570, 606), (676, 590), 9, 'chest'), ((632, 624), (752, 626), 11, 'chest'), ((692, 648), (806, 660), 11, 'chest'), ((742, 672), (842, 690), 10, 'spine'), ((815, 705), (905, 745), 9, 'spine'), ((880, 770), (965, 835), 9, 'spine')]
    for i, (r, t, w, b) in enumerate(back):
        out.append(feather(f'back_{i}', (0, *S(*r)), (0, *S(*t)), w, (0, .3, 1), 'horn', b, arc=1.5, thick=4))
    tl = [((1030, 965), (1111, 1005), 'hips'), ((1085, 1025), (1167, 1064), 'tail_1'), ((1145, 1085), (1217, 1127), 'tail_1')]
    for i, (r, t, b) in enumerate(tl):
        out.append(feather(f'tailspike_{i}', (0, *S(*r)), (0, *S(*t)), 7, (0, .5, 1), 'horn', b, arc=2.5, thick=5))
    return out


def fin():
    """Leaf-shaped tail fin: a toothed blade above and below the tail bone."""
    out = []
    up = [(1555, 1262), (1676, 1194), (1668, 1214), (1777, 1194), (1764, 1215), (1908, 1256)]
    lo = [(1555, 1285), (1713, 1331), (1716, 1300), (1792, 1314), (1786, 1296), (1908, 1256)]
    core = [(1575, 1272), (1660, 1266), (1700, 1264), (1760, 1261), (1800, 1259)]
    for n, e in (('fin_up', up), ('fin_down', lo)):
        P = [(0, *S(*p)) for p in e]
        C = [(0, *S(*p)) for p in core]
        vs, w = [], []
        for side in (1, -1):
            for p in P:
                vs.append((side * .8, p[1], p[2]))
            for p in C:
                vs.append((side * 3.2, p[1], p[2]))
        w = [{'tail_5': 1.0} if v[1] < 305 else {'tail_6': 1.0} for v in vs]
        half = [(0, 1, 2), (0, 2, 7), (0, 7, 6), (2, 8, 7), (2, 3, 4), (2, 4, 9), (2, 9, 8), (4, 10, 9), (4, 5, 10)]
        N = 11
        fs = half + [(c + N, b + N, a + N) for a, b, c in half]
        loop = [0, 1, 2, 3, 4, 5, 10, 9, 8, 7, 6]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            fs += [(b, a, a + N), (b, a + N, b + N)]
        out.append(Part(n, vs, fs, ['skin'] * len(half) * 2 + ['skin'] * 22, w))
    return out


def build(snap='build/snap.json'):
    left = shoulders() + arm() + digits() + membrane() + leg()
    parts = [body()] + head() + spikes() + fin() + left + [mirror(p) for p in left]
    if snap and os.path.exists(snap):       # small corrections found by snap_outline.py
        D = json.load(open(snap))
        for p in parts:
            if p.name in D and len(D[p.name]) == len(p.v):
                p.v = p.v + np.array(D[p.name])
    return parts
