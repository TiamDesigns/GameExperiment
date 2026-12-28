"""Shrink-wrap for outlines. Vertices that lie on the model's outline in a view are pulled to the matching stretch of the sheet's
outline, in that view's plane only. Moves are capped, so it can only polish a shape that was already modelled by hand.
Left out on purpose: the legs in the front view and the front pair in the side view, which the sheet draws higher, in perspective."""
import json
import sys
import numpy as np
sys.path.insert(0, 'build')
from score import S, VIEWS, compare, draw, edge, ref
from behemoth import build

CAP, ROUNDS = 6.0, 14
AX = dict(front=(0, 1, 2), side=(1, 1, 2))
SKIP = dict(front=('thigh_', 'shin_', 'foot_', 'toe_', 'knee_', 'calf_', 'heel_', 'socket_', 'tail'), side=('_front', '.R', 'calf_', 'heel_'))


def outline(m):
    e = edge(m)
    ys, xs = np.nonzero(e)
    f = m.astype(np.float32)
    for _ in range(3):      # soften, so the slope gives a steady outward direction
        f = (f + np.roll(f, 2, 0) + np.roll(f, -2, 0) + np.roll(f, 2, 1) + np.roll(f, -2, 1)) / 5
    gy, gx = np.gradient(f)
    n = -np.stack([gx[ys, xs], gy[ys, xs]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    return np.stack([xs, ys], 1).astype(float), n


def main():
    parts = build(None)
    base = [p.v.copy() for p in parts]
    R = {n: outline(ref(n)) for n in AX}
    for it in range(ROUNDS):
        acc = [np.zeros_like(p.v) for p in parts]
        cnt = [np.zeros_like(p.v) for p in parts]
        for n, (h, sg, vz) in AX.items():
            b = VIEWS[n]['box']
            M, Mn = outline(draw(parts, n))
            Q, Qn = R[n]
            for pi, p in enumerate(parts):
                if any(k in p.name for k in SKIP[n]):
                    continue
                X = np.stack([(sg * p.v[:, h] + VIEWS[n]['axis'] - b[0]) * S, (VIEWS[n]['ground'] - p.v[:, vz] - b[1]) * S], 1)
                for i, x in enumerate(X):
                    d = np.hypot(*(M - x).T)
                    if d.min() > 2.2 * S:
                        continue
                    k = d < d.min() + 2.5
                    nm = Mn[k].mean(0)
                    nm /= np.linalg.norm(nm) + 1e-6
                    c = np.hypot(*(Q - x).T) + 9 * S * (1 - Qn @ nm)
                    j = c.argmin()
                    if np.hypot(*(Q[j] - x)) > 14 * S:
                        continue
                    mv = (Q[j] - x) / S
                    acc[pi][i, h] += sg * mv[0]
                    acc[pi][i, vz] += -mv[1]
                    cnt[pi][i, h] += 1
                    cnt[pi][i, vz] += 1
        for p, a, c, b0 in zip(parts, acc, cnt, base):
            t = p.v + .5 * a / np.maximum(c, 1) - b0
            ln = np.linalg.norm(t, axis=1, keepdims=True)
            cap = 3.0 if p.name.startswith(('eye', 'brow', 'gum', 'skull', 'jaw', 'horn', 'scute', 'helmet', 'hinge', 'finger_tooth', 'thumb_tooth', 'toe_', 'palm_spine')) else CAP
            p.v = b0 + t * np.minimum(1, cap / np.maximum(ln, 1e-6))
    # The monster stays symmetrical: right parts copy the left ones, middle parts average each pair of points
    by = {p.name: (p, b) for p, b in zip(parts, base)}
    M = np.array([-1, 1, 1])
    for name, (p, b) in by.items():
        if name.endswith('.L'):
            o, ob = by[name[:-2] + '.R']
            o.v = ob + (p.v - b) * M
        elif not name.endswith('.R'):
            pair = np.array([np.linalg.norm(b * M - x, axis=1).argmin() for x in b])
            off = np.linalg.norm(b[pair] * M - b, axis=1) > 3       # no partner: leave the point where it was
            t = p.v - b
            t = (t + t[pair] * M) / 2
            t[off] = 0
            p.v = b + t
    json.dump({p.name: (p.v - b).round(3).tolist() for p, b in zip(parts, base)}, open('build/snap.json', 'w'))
    d = np.concatenate([np.linalg.norm(p.v - b, axis=1) for p, b in zip(parts, base)])
    print('moved', (d > .5).sum(), 'of', len(d), 'vertices, mean', d[d > .5].mean().round(2), 'u, max', d.max().round(2))


main()
