"""Shrink-wrap for outlines. Points that lie on the model's outline in a view are pulled to the matching stretch of the sheet's outline, in
that view's plane only. Moves are capped, so it can only polish a shape that was already modelled by hand.
Left out on purpose, because the views disagree there: the far hand and far upper arm in the side view."""
import json
import sys
import numpy as np
sys.path.insert(0, 'build')
from score import VIEWS, AXIS, draw, edge, ref
from strider import build

CAP, ROUNDS = 14.0, 14
SKIP = dict(front=(), side=('index.R', 'middle.R', 'ring.R', 'thumb.R', 'upper_arm.R'))


def outline(m):
    ys, xs = np.nonzero(edge(m))
    f = m.astype(np.float32)
    for _ in range(3):      # soften, so the slope gives a steady outward direction
        f = (f + np.roll(f, 2, 0) + np.roll(f, -2, 0) + np.roll(f, 2, 1) + np.roll(f, -2, 1)) / 5
    gy, gx = np.gradient(f)
    n = -np.stack([gx[ys, xs], gy[ys, xs]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    return np.stack([xs, ys], 1).astype(np.float32), n


def main():
    parts = build(None)
    base = [p.v.copy() for p in parts]
    R = {n: outline(ref(n)) for n in AXIS}
    for _ in range(ROUNDS):
        acc, cnt = [np.zeros_like(p.v) for p in parts], [np.zeros_like(p.v) for p in parts]
        for n, h in AXIS.items():
            M, Mn = outline(draw(parts, n))
            Q, Qn = R[n]
            for pi, p in enumerate(parts):
                if any(k in p.name for k in SKIP[n]):
                    continue
                X = np.stack([p.v[:, h] + VIEWS[n]['axis'], VIEWS[n]['ground'] - p.v[:, 2]], 1)
                for i, x in enumerate(X):
                    d = np.hypot(*(M - x).T)
                    if d.min() > 3:
                        continue
                    nm = Mn[d < d.min() + 3].mean(0)
                    nm /= np.linalg.norm(nm) + 1e-6
                    j = (np.hypot(*(Q - x).T) + 14 * (1 - Qn @ nm)).argmin()
                    if np.hypot(*(Q[j] - x)) > 22:
                        continue
                    acc[pi][i, h] += Q[j][0] - x[0]
                    acc[pi][i, 2] -= Q[j][1] - x[1]
                    cnt[pi][i, h] += 1
                    cnt[pi][i, 2] += 1
        for p, a, c, b0 in zip(parts, acc, cnt, base):
            t = p.v + .5 * a / np.maximum(c, 1) - b0
            cap = 5.0 if p.name.startswith(('eye', 'brow', 'sternum', 'spine')) else CAP
            p.v = b0 + t * np.minimum(1, cap / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6))
    # Everything except the two arms, which are posed differently, stays a mirror image
    by = {p.name: (p, b) for p, b in zip(parts, base)}
    for name, (p, b) in by.items():
        o = name[:-2] + '.R'
        if name.endswith('.L') and o in by and len(by[o][0].v) == len(p.v) and np.allclose(by[o][1], b * [-1, 1, 1]):
            d = (p.v - b + (by[o][0].v - by[o][1]) * [-1, 1, 1]) / 2
            p.v, by[o][0].v = b + d, by[o][1] + d * [-1, 1, 1]
    json.dump({p.name: (p.v - b).round(2).tolist() for p, b in zip(parts, base)}, open('build/snap.json', 'w'))
    d = np.concatenate([np.linalg.norm(p.v - b, axis=1) for p, b in zip(parts, base)])
    print('moved', (d > .5).sum(), 'of', len(d), 'points, mean', d[d > .5].mean().round(2), 'u, max', d.max().round(2))


main()
