"""The standing idle: a heavy animal at rest but watchful. Six seconds, loops without a seam, feet never slide.

Every motion is a sum of whole cycles per loop or a bump that starts and ends at zero, so frame 0 equals the last frame.
"""
import math
import numpy as np
from pose import spin, turn
from wolf import JOINTS

FPS, SECONDS = 30, 6
FRAMES = FPS * SECONDS
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
P = lambda b, i=0: np.array(JOINTS[b][i], float)


def wave(t, cycles=1, lag=0.0):
    return math.sin(2 * math.pi * (cycles * t - lag))


def bump(t, a, b, c, d):
    """0 before a, eases up to 1 at b, holds to c, eases back to 0 at d."""
    s = lambda x: x * x * (3 - 2 * x)
    return s(min(1, max(0, (t - a) / (b - a)))) * (1 - s(min(1, max(0, (t - c) / (d - c)))))


def pose(t):
    """World turn G and joint position H of every bone at loop time t in 0..1."""
    breath = .5 - .5 * math.cos(2 * math.pi * 2 * t)         # two breaths; 0 is breathed out
    late = .5 - .5 * math.cos(2 * math.pi * (2 * t - .12))   # shoulders and head follow the chest
    sway = wave(t)                                           # one shift of weight from foot to foot
    look = bump(t, .40, .50, .66, .80)                       # raises the head and glances to its left
    R = {}
    R['hips'] = spin(Y, 1.8 * sway) @ spin(X, 1.0 * breath)
    R['spine'] = spin(X, -2.6 * breath)
    R['chest'] = spin(X, -3.0 * breath) @ spin(Y, -1.0 * sway)
    R['neck'] = spin(X, 2.8 * late - 5 * look) @ spin(Z, 7 * look)
    R['head'] = spin(X, 2.2 * late - 2 * look) @ spin(Z, 9 * look) @ spin(Y, 4 * look - .8 * sway)
    R['jaw'] = spin(X, 3.0 * late)
    for s, m in (('L', 1), ('R', -1)):
        R[f'shoulder.{s}'] = spin(Y, -m * 3.6 * late)
        # The arms hang: they undo most of the body's lean and swing a little behind it
        R[f'upper_arm.{s}'] = spin(Y, m * 2.0 * late - 1.0 * wave(t, 1, .08)) @ spin(X, 3.6 * late)
        R[f'forearm.{s}'] = spin(X, -2.0 - 2.2 * late + 1.2 * wave(t, 1, .15 + .1 * (m < 0)))
        R[f'hand.{s}'] = spin(X, 2.5 * wave(t, 1, .25 + .1 * (m < 0))) @ spin(Y, m * 1.5 * late)
        # Fingers close one after the other, like a slow drumming, the two hands half a loop apart
        a = np.array(P(f'pinky_1.{s}') - P(f'index_1.{s}'))
        for i, f in enumerate(('index', 'middle', 'ring', 'pinky')):
            c = .5 - .5 * math.cos(2 * math.pi * (t - .06 * i - .5 * (m < 0)))
            R[f'{f}_1.{s}'], R[f'{f}_2.{s}'] = spin(a, m * 9 * c), spin(a, m * 12 * c)
        c = .5 - .5 * math.cos(2 * math.pi * (t - .3 - .5 * (m < 0)))
        R[f'thumb_1.{s}'] = spin(Y, m * 5 * c)
        R[f'thumb_2.{s}'] = spin(Y, m * 7 * c)
    # Ears: each flicks on its own, and both turn forward during the glance
    fl = lambda a: bump(t, a, a + .018, a + .024, a + .055)
    R['ear.L'] = spin(Z, 20 * fl(.18) - 7 * look) @ spin(X, 5 * look)
    R['ear.R'] = spin(Z, -20 * fl(.24) - 20 * fl(.86) + 7 * look) @ spin(X, 5 * look)
    for i in range(1, 5):       # a slow whip: every joint later and wider than the one before it
        R[f'tail_{i}'] = spin(Z, (2, 4, 6, 8)[i - 1] * wave(t, 1, .1 * i)) @ spin(X, (1, 1.5, 2, 2.5)[i - 1] * wave(t, 2, .1 * i))
    R['skirt_front'] = spin(X, 1.8 * wave(t, 2, .2)) @ spin(Y, 1.5 * wave(t, 1, .15))
    R['skirt_back'] = spin(X, 1.2 * wave(t, 2, .25)) @ spin(Y, 1.2 * wave(t, 1, .15))
    R['skirt.L'], R['skirt.R'] = spin(Y, 1.5 * wave(t, 1, .15)), spin(Y, 1.5 * wave(t, 1, .15))
    shift = np.array([6.0 * sway, 0, 3.4 * breath - .8 * abs(sway) ** 2])

    G, H = {}, {}
    def visit(b):
        if b in G:
            return
        p = JOINTS[b][2]
        if p is None:
            G[b], H[b] = np.eye(3), P(b)
            return
        visit(p)
        G[b] = G[p] @ R.get(b, np.eye(3))
        H[b] = H[p] + G[p] @ (P(b) - P(p)) + (shift if b == 'hips' else 0)
    for b in JOINTS:
        visit(b)
    for s in 'LR':              # the paws stay where they are; hip and hock are given, so the knee follows
        th, sh, ft, to = (f'{n}.{s}' for n in ('thigh', 'shin', 'foot', 'toes'))
        a, k, c = H[th], P(sh), P(ft)
        l1, l2 = np.linalg.norm(k - P(th)), np.linalg.norm(c - k)
        ax = c - a
        d = min(np.linalg.norm(ax), (l1 + l2) * .999)
        ax = ax / np.linalg.norm(ax)
        e = (l1 ** 2 - l2 ** 2 + d ** 2) / (2 * d)
        side = (k - a) - ax * (k - a).dot(ax)
        knee = a + ax * e + side / np.linalg.norm(side) * math.sqrt(max(0, l1 ** 2 - e ** 2))
        G[th], G[sh] = turn(k - P(th), knee - a), turn(c - k, c - knee)
        H[sh] = knee
        G[ft] = G[to] = np.eye(3)
        H[ft], H[to] = P(ft), P(to)
    return G, H


if __name__ == '__main__':
    # Checks: the loop closes, the feet stay put, nothing goes through the floor
    from pose import apply
    from wolf import build
    g0, h0 = pose(0)
    g1, h1 = pose(1)
    print('loop gap', max(np.abs(g0[b] - g1[b]).max() + np.abs(h0[b] - h1[b]).max() for b in g0))
    parts = build()
    feet = [p for p in parts if p.name.startswith(('toe_', 'claw_'))]
    worst, low, name, step = 0, 9, '', 0
    last = None
    for f in range(0, FRAMES, 6):
        q = apply(parts, *pose(f / FRAMES))
        z, n = min((p.v[:, 2].min(), p.name) for p in q)
        if z < low:
            low, name = z, n
        for a, b in zip(parts, q):
            if a.name.startswith(('toe_', 'claw_')):
                worst = max(worst, np.abs(a.v - b.v).max())
    print('foot slide', worst, 'u; lowest point', round(low, 2), 'u', name)
