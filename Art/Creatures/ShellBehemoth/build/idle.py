"""The idle loop: slow breathing, a look around, a lazy snap of each claw and a tail sway, while all six feet stay where they are.

frame_pose(t) gives the world rotation and head position of every bone at time t (seconds). finish.py stores it as keyframes.
"""
import numpy as np
from behemoth import JOINTS, LEGS
from kit import unit
from pose import spin, turn

LENGTH = 6.0        # seconds; every motion repeats a whole number of times, so the loop has no jump
FPS = 30
P = lambda b, i=0: np.array(JOINTS[b][i], float)
X, Y, Z = np.eye(3)


def wave(t, cycles=1, phase=0.0):
    return np.sin(2 * np.pi * (cycles * t / LENGTH + phase))


def bump(t, start, length):
    """Rises from 0 to 1 and back once, smoothly."""
    u = (t - start) / length
    return np.sin(np.pi * u) ** 2 if 0 < u < 1 else 0.0


def ease(t, a, b):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def frame_pose(t):
    breath = .5 - .5 * np.cos(2 * np.pi * 2 * t / LENGTH)            # two breaths per loop, 0 = breathed out
    late = .5 - .5 * np.cos(2 * np.pi * (2 * t / LENGTH - .1))       # the head and claws follow a little later
    sway = wave(t)                                                   # weight moves from side to side once
    look = ease(t, .6, 1.5) - 2 * ease(t, 2.9, 4.0) + ease(t, 5.0, 5.9)     # looks one way, then the other, then ahead
    # Local turn of each bone about world axes, and the few bones that also move
    turnby = {
        'body': spin(X, -1.1 * breath) @ spin(Y, 1.0 * sway),
        'shell': spin(X, .7 * breath),
        'neck': spin(Z, 7 * look) @ spin(X, 1.5 - 4 * late),
        'head': spin(Z, 9 * look) @ spin(X, 3 * late - 1) @ spin(Y, 3 * look),
        'jaw': spin(X, 1.5 + 4.5 * late),
        'tail': spin(Z, 9 * wave(t, 2, .05)) @ spin(X, 2 * breath),
        'tail_2': spin(Z, 13 * wave(t, 2, -.07)),
    }
    move = {'body': np.array([1.8 * sway, 0, 6.0 * breath - 8.6]), 'neck': np.array([0, -2.0 * late, 0])}
    for s, side in ((1, '.L'), (-1, '.R')):
        lift = bump(t, 1.1, 2.0) if s > 0 else bump(t, 3.7, 2.0)     # each claw lifts once and snaps twice
        t0 = 1.65 if s > 0 else 4.25
        snap = bump(t, t0, .5) + bump(t, t0 + .5, .5)
        opened = bump(t, t0 - .5, 2.0)
        turnby['upper_arm' + side] = spin(Y, -s * (15 * lift + 1.5 * late + 1.5 + 7 * (1 - breath)))
        turnby['claw' + side] = spin(X, -22 * lift - 1.5 * late) @ spin(Z, s * 8 * lift)
        swing_axis = unit(np.cross(unit(np.array([-22 * s, -4, 26.])), np.array([-.7 * s, -.65, -.2])))
        turnby['thumb' + side] = spin(swing_axis, -s * (15 * opened - 36 * snap + 3 * late))
        turnby['finger' + side] = spin(swing_axis, s * (3 * opened - 6 * snap))
    G, H = {}, {}

    def place(b):
        if b in G:
            return
        p = JOINTS[b][2]
        if p:
            place(p)
        base = G[p] if p else np.eye(3)
        H[b] = (H[p] + base @ (P(b) - P(p)) if p else P(b)) + move.get(b, 0)
        G[b] = base @ turnby.get(b, np.eye(3))

    for b in JOINTS:
        if not b.startswith(('thigh', 'shin', 'foot')):
            place(b)
    # Legs: the hip rides on the body, the foot stays put, the knee is found from the two bone lengths
    for n in LEGS:
        for side in ('.L', '.R'):
            T, S, F = f'thigh_{n}{side}', f'shin_{n}{side}', f'foot_{n}{side}'
            hip = H['body'] + G['body'] @ (P(T) - P('body')); foot = P(F); a = np.linalg.norm(P(S) - P(T)); c = np.linalg.norm(P(F) - P(S))
            d = foot - hip; r = min(np.linalg.norm(d), (a + c) * .9999); e = unit(d); k = (a * a - c * c + r * r) / (2 * r)
            pole = (P(S) - P(T)) - e * (P(S) - P(T)).dot(e); knee = hip + e * k + unit(pole) * np.sqrt(max(0, a * a - k * k))
            H[T], H[S], H[F] = hip, knee, foot
            G[T] = turn(P(S) - P(T), knee - hip); G[S] = turn(P(F) - P(S), foot - knee); G[F] = np.eye(3)
    return G, H


if __name__ == '__main__':      # self-check: loop seam, foot slip, ground contact and speed
    from behemoth import build
    from pose import apply
    parts = [p for p in build()]
    A, B = frame_pose(0), frame_pose(LENGTH)
    print('loop seam', max(np.abs(A[1][b] - B[1][b]).max() + np.abs(A[0][b] - B[0][b]).max() for b in JOINTS))
    rest = {p.name: p.v for p in parts if p.name.startswith(('foot', 'toe', 'heel'))}
    slip = low = stretch = 0
    for t in np.arange(0, LENGTH, .25):
        G, H = frame_pose(t); q = apply(parts, G, H)
        slip = max(slip, max(np.abs(p.v - rest[p.name]).max() for p in q if p.name in rest and not p.name.startswith('foot')))
        low = min(low, min(p.v[:, 2].min() for p in q)); stretch = max(stretch, max(np.linalg.norm(H[f'foot_{n}{s}'] - H[f'shin_{n}{s}']) / np.linalg.norm(P(f'foot_{n}{s}') - P(f'shin_{n}{s}')) for n in LEGS for s in ('.L', '.R')))
    print('foot slip', round(float(slip), 3), 'u, lowest point', round(float(low), 2), 'u, at rest', round(min(p.v[:, 2].min() for p in parts), 2), 'u, shin stretch', round(float(stretch), 4))
