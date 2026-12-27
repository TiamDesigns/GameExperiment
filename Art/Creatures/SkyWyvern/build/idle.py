"""The idle: eight seconds that loop. Two breaths, a slow look to its left and a glance to the right, a wing resettle, a drumming claw and
a swaying tail. Hands and feet stay locked to the ground; the arms and legs are solved to reach them while the body moves."""
import numpy as np
from kit import unit
from pose import spin, turn
from wyvern import JOINTS

FPS, FRAMES = 30, 240
P = lambda b, k=0: np.array(JOINTS[b][k], float)
X, Y, Z = np.eye(3)
TAU = 2 * np.pi
FAN = unit(np.cross(P('digit3_1.L', 1) - P('digit3_1.L'), P('digit1_1.L', 1) - P('digit1_1.L')))      # turning about this opens the folded wing


def bump(t, a, b, c, d):
    """0 before a, eased up to 1 between a and b, held, eased back to 0 between c and d. t runs 0 to 1 over the loop."""
    s = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(min(1, max(0, u)))
    return s((t - a) / (b - a)) - s((t - c) / (d - c))


def reach(a, target, mid, end, top):
    """Two-bone reach: rotations for the upper and lower bone so the chain that starts at `a` ends on `target`, bending the way it does at rest."""
    l1, l2 = np.linalg.norm(mid - top), np.linalg.norm(end - mid)
    v = target - a
    L = min(np.linalg.norm(v), (l1 + l2) * .9999)
    n = unit(v)
    pole = mid - top
    pole = unit(pole - n * pole.dot(n))
    c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    m = a + n * l1 * c + pole * l1 * np.sqrt(max(0, 1 - c * c))
    return turn(mid - top, m - a), turn(end - mid, target - m), m


def idle(t):
    """World rotation and head position of every bone at t (0 to 1)."""
    breath = lambda lag=0: np.sin(TAU * (2 * t - lag)) + .18 * np.sin(2 * TAU * (2 * t - lag))
    b, late = breath(), breath(.09)
    left, right = bump(t, .16, .24, .40, .49), bump(t, .60, .66, .76, .85)
    settle = bump(t, .48, .55, .56, .65)
    look = 34 * left - 19 * right
    sway = np.sin(TAU * t)
    # Extra turn of each bone in world axes, on top of its parent. +X lowers the head side, +Z turns it to its left, +Y tilts it
    q = {
        'hips': spin(Z, .8 * sway),
        'spine': spin(X, -1.0 * b),
        'chest': spin(X, -1.6 * b) @ spin(Z, .1 * look),
        'neck_1': spin(X, 1.5 * late + 2 * left) @ spin(Z, .22 * look),
        'neck_2': spin(X, 1.3 * late) @ spin(Z, .3 * look),
        'head': spin(X, -.6 * breath(.16) + 3 * right - 2 * left) @ spin(Y, 7 * left - 4 * right) @ spin(Z, .38 * look),
        'jaw': spin(X, 2.2 * max(0, -breath(.05)) + 5 * bump(t, .28, .31, .34, .40)),
    }
    for i in range(6):
        w = TAU * (t - .07 * i)
        q[f'tail_{i + 1}'] = spin(Z, (1.5 + 1.5 * i) * np.sin(w)) @ spin(X, -(.5 + .45 * i) * np.sin(2 * w + .8))
    G, H = {}, {}
    for x in JOINTS:                                    # JOINTS lists parents first
        p = JOINTS[x][2]
        G[x] = (G[p] if p else np.eye(3)) @ q.get(x, np.eye(3))
        H[x] = H[p] + G[p] @ (P(x) - P(p)) if p else P(x)
        if x == 'hips':
            H[x] = H[x] + V3(1.4 * sway, .5 * late, 1.7 * b - .6)
        side = x[-2:]
        if x.startswith('upper_arm') or x.startswith('thigh'):
            m, e = ('forearm', 'hand') if x[0] == 'u' else ('shin', 'foot')
            m, e = m + side, e + side
            G[x], low, H[m] = reach(H[x], P(e), P(m), P(e), P(x))
            q[m] = low
        elif x.startswith(('forearm', 'shin')):
            G[x] = q[x]
        elif x.startswith(('hand', 'foot')):
            G[x], H[x] = np.eye(3), P(x)
        elif x.startswith('toes'):
            G[x] = np.eye(3)
        elif x.startswith('claw'):
            k, s = int(x[5]), side == '.L'
            tap = bump(t, *((.43, .445, .45, .465) if k == 2 else (.455, .47, .475, .49))) + bump(t, *((.88, .895, .9, .915) if k == 2 else (.905, .92, .925, .94)))
            G[x] = spin(np.cross(P(x, 1) - P(x), Z), 11 * tap * s)
        elif x.startswith('digit'):
            n, j = int(x[5]), int(x[7])
            m = 1 if side == '.L' else -1
            open_ = (1.1 * breath(.12) + 7 * settle) * (1.0 if j == 1 else -.35) * (.35 + .65 * (n == 1) + .3 * (n == 2))
            axis = FAN * (1, m, m) if m < 0 else FAN    # an axis mirrored in x also reverses its turn
            G[x] = G[p] @ spin(axis, open_)
    return G, H


def V3(*a):
    return np.array(a, float)
