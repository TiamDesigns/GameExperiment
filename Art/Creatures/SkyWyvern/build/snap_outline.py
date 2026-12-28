"""Shrink-wrap for outlines. Vertices that lie on the model's outline in a view are pulled to the matching stretch of the sheet's
outline, in that view's plane only. Moves are capped, so it can only polish a shape that was already modelled by hand.
Left and right stay mirror images. The tail is left out of the front view, because the drawing swings it aside there."""
import json
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, 'build')
from score import Z, draw, edge, ref, to_px
from wyvern import build

ROUNDS = 14
AX = dict(front=(0, 2), side=(1, 2))
SKIP = dict(front=('tail', 'fin_', 'back_', 'nape_', 'eye', 'pupil', 'socket', 'nostril'), side=('eye', 'pupil', 'socket', 'nostril'))
CAP = lambda n: 2.5 if n.startswith(('jaw', 'brow', 'toe', 'hind_toe', 'thumb', 'pec', 'foot', 'talon', 'finger', 'web', 'heel', 'spur', 'wrist', 'nape', 'back_', 'cheek', 'ruff', 'quill')) else (4.5 if n.startswith('digit') else 7.0)


def outline(m):
    ys, xs = np.nonzero(edge(m))
    gy, gx = np.gradient(ndimage.gaussian_filter(m.astype(np.float32), 3))
    n = -np.stack([gx[ys, xs], gy[ys, xs]], 1)
    return np.stack([xs, ys], 1).astype(float), n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6)


def main():
    parts = build(None)
    base = [p.v.copy() for p in parts]
    by = {p.name: i for i, p in enumerate(parts)}
    twin = {}       # mirrored vertex of every centre part
    for i, p in enumerate(parts):
        if not p.name.endswith(('.L', '.R')):
            d, j = cKDTree(p.v).query(p.v * [-1, 1, 1])
            twin[i] = (j, d < .01)
    R = {n: outline(ref(n)) for n in AX}
    tree = {n: cKDTree(R[n][0]) for n in AX}
    for it in range(ROUNDS):
        acc, cnt = [np.zeros_like(p.v) for p in parts], [np.zeros_like(p.v) for p in parts]
        for n, (h, vz) in AX.items():
            M, Mn = outline(draw(parts, n))
            T = cKDTree(M)
            Q, Qn = R[n]
            for pi, p in enumerate(parts):
                if p.name.startswith(SKIP[n]):
                    continue
                X = to_px(p.v, n)
                dd, _ = T.query(X)
                for i in np.nonzero(dd < 1.6 * Z)[0]:
                    if n == 'front' and p.name == 'body' and p.v[i, 1] > 100:
                        continue
                    nm = Mn[T.query_ball_point(X[i], dd[i] + 3)].mean(0)
                    nm /= np.linalg.norm(nm) + 1e-6
                    near = tree[n].query_ball_point(X[i], 11 * Z)
                    if not near:
                        continue
                    c = np.hypot(*(Q[near] - X[i]).T) + 9 * Z * (1 - Qn[near] @ nm)
                    j = near[c.argmin()]
                    mv = (Q[j] - X[i]) / Z
                    acc[pi][i, h] += mv[0]
                    acc[pi][i, vz] -= mv[1]
                    cnt[pi][i, h] += 1
                    cnt[pi][i, vz] += 1
        D = []
        for p, a, c, b0 in zip(parts, acc, cnt, base):
            t = p.v + .5 * a / np.maximum(c, 1) - b0
            D.append(t * np.minimum(1, CAP(p.name) / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)))
        for i, p in enumerate(parts):
            if i in twin:
                j, ok = twin[i]
                D[i] = np.where(ok[:, None], (D[i] + D[i][j] * [-1, 1, 1]) / 2, D[i] * [0, 1, 1])
            elif p.name.endswith('.L'):
                k = by[p.name[:-2] + '.R']
                m = (D[i] + D[k] * [-1, 1, 1]) / 2
                D[i], D[k] = m, m * [-1, 1, 1]
        for p, b0, t in zip(parts, base, D):
            p.v = b0 + t
    json.dump({p.name: (p.v - b).round(3).tolist() for p, b in zip(parts, base)}, open('build/snap.json', 'w'))
    d = np.concatenate([np.linalg.norm(p.v - b, axis=1) for p, b in zip(parts, base)])
    print('moved', (d > .5).sum(), 'of', len(d), 'vertices, mean', d[d > .5].mean().round(2), 'u, max', d.max().round(2))


main()
