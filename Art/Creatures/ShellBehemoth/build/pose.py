"""Pose the monster with its own skeleton, to compare it with the sheet's top view, which is drawn in another pose."""
import json
import os

import numpy as np
from kit import Part, unit
from behemoth import JOINTS


def turn(a, b):
    a, b = unit(np.array(a, float)), unit(np.array(b, float))
    v, c = np.cross(a, b), a.dot(b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def spin(axis, deg):
    k = unit(np.array(axis, float)); t = np.radians(deg)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def solve(aim, roll=None):
    """aim: {bone: world direction it should point}, roll: {bone: extra degrees about that direction}. Others follow their parent."""
    G, H = {}, {}
    roll = roll or {}
    for b in JOINTS:
        order = [b]
        while JOINTS[order[-1]][2]:
            order.append(JOINTS[order[-1]][2])
        for x in reversed(order):
            if x in G:
                continue
            h, t, p = np.array(JOINTS[x][0], float), np.array(JOINTS[x][1], float), JOINTS[x][2]
            R = G[p] if p else np.eye(3)
            H[x] = H[p] + G[p] @ (h - np.array(JOINTS[p][0], float)) if p else h
            if x in aim:
                R = turn(R @ (t - h), aim[x]) @ R
                R = spin(aim[x], roll.get(x, 0)) @ R
            G[x] = R
    return G, H


def apply(parts, G, H):
    out = []
    for p in parts:
        v = np.zeros_like(p.v)
        for i, (x, w) in enumerate(zip(p.v, p.w)):
            for b, k in w.items():
                v[i] += k / sum(w.values()) * (H[b] + G[b] @ (x - np.array(JOINTS[b][0], float)))
        out.append(Part(p.name, v, p.f, p.tag, p.w))
    return out


m = np.array([-1, 1, 1])
_f = os.path.join(os.path.dirname(__file__), 'pose_above.json')
# Seen from above: claws reaching forward, legs splayed. Angles found by fit_pose.py.
ABOVE = {k: v for k, v in json.load(open(_f)).items() if k in ('aim', 'roll')} if os.path.exists(_f) else dict(aim={})
