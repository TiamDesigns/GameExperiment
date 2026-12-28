"""The idle: a slow breath, a sway of the weight, claws that ripple, and one bird-like look to the side. It loops, and the feet never move.

Everything is a sum of whole waves over the loop, so the last frame meets the first. Legs are solved from hip to ankle each frame."""
import numpy as np
from pose import apply, solve, spin, turn
from strider import JOINTS

FPS, SECONDS, STEP = 30, 6, 1
TAU = 2 * np.pi
LEGS = [n + '_%s.' + s for n in ('front', 'rear') for s in 'LR']


def wave(u, n=1, phase=0.):
    return np.sin(TAU * (n * u - phase))


def bump(u, a, b, c, d):
    """0 before a, eases to 1 by b, holds to c, eases back to 0 by d."""
    s = lambda x: x * x * (3 - 2 * x)
    return s(np.clip((u - a) / (b - a), 0, 1)) - s(np.clip((u - c) / (d - c), 0, 1))


def rot(x=0, y=0, z=0):
    """Degrees about the world axes: x nods forward (+), y leans to the side, z turns."""
    return spin((0, 0, 1), z) @ spin((0, 1, 0), y) @ spin((1, 0, 0), x)


def motion(b, u):
    """Extra turn of one bone, relative to its parent, at loop time u (0 to 1)."""
    s = 1 if b.endswith('.L') else -1
    look, twitch = bump(u, .50, .54, .70, .78), bump(u, .60, .615, .635, .66)
    if b == 'spine':
        return rot(2.4 * wave(u, 2), 1.8 * wave(u, 1, .1), 1.6 * wave(u, 1, .2))
    if b == 'chest':
        return rot(-4.2 * wave(u, 2, .08), 1.2 * wave(u, 1, .2), 0)
    if b == 'neck':
        return rot(3.4 * wave(u, 2, .16) - 5 * look, 0, 2.5 * wave(u, 1, .3) + 20 * look)
    if b == 'head':
        return rot(2.2 * wave(u, 2, .24) + 5 * look, 16 * look - 9 * twitch, 17 * look - 9 * twitch)
    k = b[:-2]
    if k == 'shoulder':
        return rot(0, -s * 3 * wave(u, 2, .1), 0)
    if k == 'upper_arm':
        return rot(-4 * wave(u, 1, .15 + .06 * s), s * 2.6 * wave(u, 2, .2), 0)
    if k == 'forearm':
        return rot(-5.5 * wave(u, 1, .25 + .06 * s), 0, 0)
    if k == 'hand':
        return rot(7 * wave(u, 1, .36 + .06 * s), 0, 0)
    f, _, n = k.partition('_')
    if n and f in ('index', 'middle', 'ring', 'thumb'):      # the claws close one after the other, twice per loop, the two hands out of step
        late = dict(thumb=0, index=.03, middle=.07, ring=.11)[f] + (.25 if s < 0 else 0)
        curl = .5 + .5 * wave(u, 2, late)
        return rot((12 if n == '1' else 18) * curl, 0, 0) if f != 'thumb' else rot(0, s * 7 * curl, 0)
    return np.eye(3)


def frames(base, parts):
    G0, H0 = solve(base.get('aim', {}), base.get('roll'))
    drop = np.array([0, 0, min(p.v[:, 2].min() for p in apply(parts, G0, H0))]) if base else 0
    H0 = {b: h - drop for b, h in H0.items()}
    order = sorted(JOINTS, key=lambda b: depth(b))
    for f in range(0, FPS * SECONDS + 1, STEP):
        u = (f / (FPS * SECONDS)) % 1.
        G, H = {}, {}
        for b in order:
            p = JOINTS[b][2]
            if p is None:
                G[b], H[b] = G0[b], H0[b]
            elif b == 'hips':       # weight shifts from side to side and sinks a little with each breath
                G[b] = rot(.6 * wave(u, 2, .05), 1.0 * wave(u, 1, .05), 1.2 * wave(u, 1, .3)) @ G0[b]
                H[b] = H0[b] + np.array([24 * wave(u, 1), 10 * wave(u, 1, .25), -14 + 9 * wave(u, 2, .1)])
            elif b.split('_')[-1][:-2] in ('foot', 'toes', 'spur'):
                G[b], H[b] = G0[b], H0[b]
            else:
                H[b] = H[p] + G[p] @ G0[p].T @ (H0[b] - H0[p])
                if b.split('_')[-1][:-2] == 'thigh':
                    leg(b, G, H, G0, H0)
                elif b.split('_')[-1][:-2] != 'shin':
                    G[b] = motion(b, u) @ G[p] @ G0[p].T @ G0[b]
        yield f, G, H


def depth(b):
    n = 0
    while JOINTS[b][2]:
        b, n = JOINTS[b][2], n + 1
    return n


def leg(thigh, G, H, G0, H0):
    """Two-bone solve: the hip has moved, the ankle must not. The knee keeps bending in the direction it already bends."""
    shin, foot = thigh.replace('thigh', 'shin'), thigh.replace('thigh', 'foot')
    hip, knee, ankle = H[thigh], H0[shin], H0[foot]
    a, b = np.linalg.norm(H0[shin] - H0[thigh]), np.linalg.norm(H0[foot] - H0[shin])
    d = ankle - hip
    n = min(np.linalg.norm(d), (a + b) * .9999)
    d /= np.linalg.norm(d)
    x = (a * a - b * b + n * n) / (2 * n)
    side = (knee - hip) - d * d.dot(knee - hip)
    side /= np.linalg.norm(side)
    new = hip + d * x + side * np.sqrt(max(0, a * a - x * x))
    H[shin] = new
    G[thigh] = turn(H0[shin] - H0[thigh], new - hip) @ G0[thigh]
    G[shin] = turn(H0[foot] - H0[shin], ankle - new) @ G0[shin]


if __name__ == '__main__':
    import sys
    from pose import STALK
    from strider import SCALE, build
    parts = build()
    for name, base in (('Idle', {}), ('IdleStalk', STALK)):
        F = [(f, G, H, apply(parts, G, H)) for f, G, H in frames(base, parts)]
        feet = [np.concatenate([p.v for p in q if 'toe' in p.name or '_foot' in p.name or 'spur' in p.name]) for *_, q in F]
        slide = max(np.linalg.norm(x - feet[0], axis=1).max() for x in feet) * SCALE * 100
        gap = max(np.linalg.norm(H[b.replace('foot', 'shin')] + G[b.replace('foot', 'shin')] @ (np.array(JOINTS[b][0]) - np.array(JOINTS[b.replace('foot', 'shin')][0])) - H[b]) for _, G, H, _ in F for b in JOINTS if 'foot' in b) * SCALE * 100
        ends = max(np.linalg.norm(a.v - b.v, axis=1).max() for a, b in zip(F[0][3], F[-1][3])) * SCALE * 100
        allv = [np.concatenate([p.v for p in q]) for *_, q in F]
        jump = max(np.linalg.norm(b - a, axis=1).max() for a, b in zip(allv, allv[1:])) * SCALE * 100
        reach = max(np.linalg.norm(x - allv[0], axis=1).max() for x in allv) * SCALE * 100
        low = min(x[:, 2].min() for x in allv) * SCALE * 100
        print(f'{name}: feet slide {slide:.3f} cm, ankle gap {gap:.3f} cm, loop seam {ends:.4f} cm, fastest point {jump:.1f} cm per key, largest move {reach:.1f} cm, lowest point {low:.1f} cm')
