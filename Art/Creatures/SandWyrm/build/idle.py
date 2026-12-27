"""The idle loop, as numbers. Every wave runs a whole number of cycles, so the last frame equals the first.

frame(t) gives the world rotation, head position and scale of every bone at t seconds. The feet never move: the body moves first,
then each leg is solved back to its planted wrist or hock."""
import math

import numpy as np
from kit import unit
from pose import BODY_BONES, DIR0, HEAD0, NAMES, PAR, rot
from wyrm import LEGS

SECONDS, FPS, STEP = 8, 30, 3       # one key every STEP frames
I = {b: i for i, b in enumerate(NAMES)}
PLANTED = [i for i, b in enumerate(NAMES) if b.split('_')[0].split('.')[0] in ('hand', 'ankle', 'foot')]


def wave(t, cycles, lag=0.0):
    return math.sin(2 * math.pi * (cycles * t / SECONDS - lag))


def bump(t, a, b):
    """0 outside a..b seconds, a smooth hill up to 1 in between."""
    return math.sin(math.pi * (t - a) / (b - a)) ** 2 if a < t < b else 0.0


def ease(t, a, b, c, d):
    """Rises from a to b, holds, falls from c to d."""
    s = lambda x: x * x * (3 - 2 * x)
    return s(min(1, max(0, (t - a) / (b - a)))) * (1 - s(min(1, max(0, (t - c) / (d - c)))))


def breath(t):
    """0 empty, 1 full. Two breaths in a loop, in faster than out."""
    a = 2 * math.pi * 2 * t / SECONDS
    return .5 - .5 * math.cos(a + .4 * math.sin(a))


def pose(t):
    b, P = breath(t), {}
    P['hips'] = (1.0 * wave(t, 1), 0)
    for k, n in enumerate(('spine_1', 'spine_2', 'spine_3')):
        P[n] = (1.6 * wave(t, 1, .08 * (k + 1)), .5 * b)
    P['chest'] = (1.2 * wave(t, 1, .3), 1.6 * b)
    # the neck weaves like a cobra's, each joint a little later than the one below
    for k, n in enumerate(('neck_1', 'neck_2', 'neck_3', 'neck_4')):
        P[n] = ((3, 7, 10, 8.5)[k] * wave(t, 1, .34 + .06 * k), (1, 1.8, 1.5, 1)[k] * b + (0, .8, 1.5, 2)[k] * wave(t, 1, .1))
    # the head stays level and looks to one side, then the other
    P['head'] = (13 * ease(t, .6, 1.5, 2.7, 3.7) - 11 * ease(t, 4.3, 5.2, 6.6, 7.7), -2.5 * bump(t, .5, 1.7) - 2 * bump(t, 4.2, 5.4) + 1.2 * b)
    for k in range(7):
        P[f'tail_{k + 1}'] = ((1.5, 3.5, 6, 9, 13, 18, 26)[k] * wave(t, 2, .10 * k), (0, .3, .8, 1.6, 2.6, 4, 7)[k] * wave(t, 1, .07 * k))
    flick = ease(t, 5.35, 5.55, 6.05, 6.3)
    P['jaw'] = (0, -1.2 * b - 8 * flick)
    P['tongue_1'] = (0, 1 * flick)
    P['tongue_2'] = (6 * flick * math.sin((t - 5.35) * 18), 16 * flick * math.sin((t - 5.35) * 18))
    for f in range(4):      # the left claws lift and settle one after another, and the hind right toes once
        P[f'finger_{f + 1}.L'] = (0, 20 * bump(t, 2.3 + .16 * f, 2.8 + .16 * f))
        P[f'toe_{f + 1}.R'] = (0, 14 * bump(t, 6.6 + .1 * f, 7.2 + .1 * f))
    return P, flick


def frame(t):
    P, flick = pose(t)
    n = len(NAMES)
    G, H, S = np.tile(np.eye(3), (n, 1, 1)), HEAD0.copy(), np.ones((n, 3))
    for i, b in enumerate(NAMES):
        p = PAR[i]
        if p < 0 or i in PLANTED:
            continue
        turn, lift = P.get(b, (0, 0))
        d = DIR0[i] * [1, 1, 0]
        d = d if np.linalg.norm(d) > 1e-6 else np.array([0, -1.0, 0])
        R = rot((0, 0, 1), turn) @ rot(np.cross(d, (0, 0, 1)), lift)
        H[i] = H[p] + G[p] @ (HEAD0[i] - HEAD0[p])
        if b == 'hips':
            H[i] += (1.4 * wave(t, 1, .1), 0, .9 * breath(t) - .4)
        if b == 'tongue_1':
            H[i] += G[p] @ unit(DIR0[i] + (0, 0, 2)) * 24 * flick
        G[i] = R if b in BODY_BONES or b == 'head' else G[p] @ R
    for n_, d in LEGS.items():
        k, s = n_.split('.')
        a, b = [I[f'{x}.{s}'] for x in (('upper_arm', 'forearm') if k == 'arm' else ('thigh', 'shin'))]
        s0, e0, w = (np.array(q, float) for q in d['j'][:3])
        l1, l2, S1 = np.linalg.norm(e0 - s0), np.linalg.norm(w - e0), H[a]
        x = w - S1
        L = min(np.linalg.norm(x), (l1 + l2) * .9995)
        x = unit(x)
        q = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
        side = unit((e0 - S1) - x * np.dot(e0 - S1, x))
        E = S1 + x * q + side * math.sqrt(max(0, l1 * l1 - q * q))
        nrm0, nrm = np.cross(e0 - s0, w - e0), np.cross(E - S1, w - E)
        fr = lambda u, v: np.stack([unit(u), unit(v), np.cross(unit(u), unit(v))], 1)
        G[a] = fr(E - S1, nrm) @ fr(e0 - s0, nrm0).T
        G[b] = fr(w - E, nrm) @ fr(w - e0, nrm0).T
        H[b] = E
    k = breath(t)
    S[I['breath']] = (1 + .14 * k, 1, 1 + .14 * k)      # across the bone only: Blender bones point along Y
    return G, H, S


def times():
    return [(f, f / FPS) for f in range(0, SECONDS * FPS + 1, STEP)]
