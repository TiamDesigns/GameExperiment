"""Poses used to compare the wyvern with the sheet. Aims are world directions, see pose.py."""
import json
import os

import numpy as np

# Tail swung to its left, as the front view draws it; the side view shows it straight
_yaw = [(0, -36), (2, -38), (26, -24), (57, 15), (66, 17), (66, 2)]
TAIL_SWUNG = dict(aim={f'tail_{i + 1}': (np.sin(np.radians(a)), np.cos(np.radians(a)), np.tan(np.radians(e))) for i, (a, e) in enumerate(_yaw)}, roll={})
_f = os.path.join(os.path.dirname(__file__), 'pose_flight.json')
FLIGHT = json.load(open(_f)) if os.path.exists(_f) else None
# Lunging bite with the jaw open and the wings half raised: checks that neck, jaw and shoulders bend without tearing
STRIKE = dict(aim={'neck_1': (0, -70, 60), 'neck_2': (0, -90, 25), 'head': (0, -100, -12), 'jaw': (0, -70, -55), 'tail_1': (.1, 1, -.35), 'tail_2': (.25, 1, -.2), 'tail_3': (.5, 1, .1), 'tail_4': (.6, 1, .3),
                   'tail_5': (.5, 1, .5), 'tail_6': (.3, 1, .6)}, roll={})
