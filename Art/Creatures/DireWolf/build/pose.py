"""Pose the wolf with its own skeleton, to compare it with the sheet's views that are drawn in another pose."""
import json
import os

import numpy as np
from kit import Part, unit
from wolf import JOINTS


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


def d(b):
    return np.array(JOINTS[b][1], float) - np.array(JOINTS[b][0], float)


m = np.array([-1, 1, 1])
# Tail hanging down behind the legs, as the front and back views draw it
TAIL_DOWN = dict(aim={'tail_1': (0, .5, -.9), 'tail_2': (0, .25, -1), 'tail_3': (-.05, .1, -1), 'tail_4': (-.45, -.1, -1)}, roll={})
# Seen from above: arms reaching forward, both legs back, tail straight out. Angles found by fit_pose.py.
ABOVE = json.load(open(os.path.join(os.path.dirname(__file__), 'pose_above.json')))
