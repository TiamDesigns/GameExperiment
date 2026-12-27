"""Pose the wyvern with its own skeleton, to compare it with the sheet's views that are drawn in another pose."""
import numpy as np
from kit import Part, unit
from wyvern import JOINTS


def turn(a, b):
    a, b = unit(np.array(a, float)), unit(np.array(b, float))
    v, c = np.cross(a, b), a.dot(b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def spin(axis, deg):
    k = unit(np.array(axis, float)); t = np.radians(deg)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def frame(d, n):
    d = unit(np.array(d, float))
    n = np.array(n, float)
    n = unit(n - d * n.dot(d))
    return np.stack([d, n, np.cross(d, n)], 1)


def solve(aim, roll=None, up=None, size=None):
    """aim: {bone: world direction it should point}, roll: {bone: extra degrees about that direction}. Others follow their parent.
    up: {bone: [side of the bone in the rest pose, where that side should face]} fixes the twist fully.
    size: {bone: factor} rescales a bone and everything after it, only for comparing with a view drawn at another size."""
    G, H = {}, {}
    roll, up, size = roll or {}, up or {}, size or {}
    K = {}
    for b in JOINTS:
        order = [b]
        while JOINTS[order[-1]][2]:
            order.append(JOINTS[order[-1]][2])
        for x in reversed(order):
            if x in G:
                continue
            h, t, p = np.array(JOINTS[x][0], float), np.array(JOINTS[x][1], float), JOINTS[x][2]
            k0 = K[p] if p else 1.0
            R = G[p] / k0 if p else np.eye(3)
            H[x] = H[p] + G[p] @ (h - np.array(JOINTS[p][0], float)) if p else h
            if x in aim:
                R = turn(R @ (t - h), aim[x]) @ R
                R = spin(aim[x], roll.get(x, 0)) @ R
                if x in up:
                    R = frame(aim[x], up[x][1]) @ frame(t - h, up[x][0]).T
            K[x] = k0 * size.get(x, 1.0)
            G[x] = R * K[x]
    return G, H


def apply(parts, G, H):
    names = list(JOINTS)
    at = {b: i for i, b in enumerate(names)}
    g, h, o = np.array([G[b] for b in names]), np.array([H[b] for b in names]), np.array([JOINTS[b][0] for b in names], float)
    out = []
    for p in parts:
        W = np.zeros((len(p.v), len(names)))
        for i, w in enumerate(p.w):
            for b, k in w.items():
                W[i, at[b]] = k
        W /= W.sum(1, keepdims=True)
        v = np.einsum('vb,bvi->vi', W, np.einsum('bij,bvj->bvi', g, p.v[None] - o[:, None]) + h[:, None])
        out.append(Part(p.name, v, p.f, p.tag, p.w))
    return out
