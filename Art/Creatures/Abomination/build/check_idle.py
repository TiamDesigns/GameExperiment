"""Checks of the idle: no jump at the loop, no jerks, and how close the claws come to the ground."""
import sys
sys.path.insert(0, 'build')
import numpy as np
from idle import FPS, SECONDS, idle
from pose import apply
from score import is_smoke
from wraith import SCALE, build
parts = build()
n = SECONDS * FPS
V = np.array([np.concatenate([p.v for p in apply(parts, idle(i / n))]) for i in range(0, n + 1)]) * SCALE * 100
step = np.linalg.norm(np.diff(V, axis=0), axis=2)
hand = np.concatenate([np.full(len(p.v), p.name.startswith('claw')) for p in parts])
print('last frame against first: largest difference %.4f cm' % np.linalg.norm(V[-1] - V[0], axis=1).max())
print('step over the loop seam %.2f cm, average step %.2f cm, largest step %.2f cm at frame %d' % (step[0].mean(), step.mean(), step.max(), step.max(1).argmax()))
print('lowest claw %.1f to %.1f cm, lowest point of all %.1f cm, highest %.1f cm' % (V[:, hand, 2].min(1).min(), V[:, hand, 2].min(1).max(), V[..., 2].min(), V[..., 2].max()))
