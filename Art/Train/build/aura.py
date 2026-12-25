"""Paints the spirit aura that glows under the train: one texture that repeats along the train, with transparency.
Left to right runs along the train. Top is under the hull and bottom is the outer fringe. Usage: aura.py TEXTURE_DIR"""
import sys, cv2, numpy as np
W, H = 2048, 1024
EDGE = 0.40                                               # where the hull edge falls, as a share of the height
rng = np.random.default_rng(12)


def noise(cx, cy):
    """Soft noise that repeats from left to right."""
    g = rng.random((cy, cx)).astype(np.float32); g = np.concatenate([g, g, g], 1)
    return cv2.resize(g, (3 * W, H), interpolation=cv2.INTER_CUBIC)[:, W:2 * W]


def blur(a, s):
    return cv2.GaussianBlur(np.concatenate([a, a, a], 1), (0, 0), s)[:, W:2 * W]


v = np.linspace(0, 1, H, dtype=np.float32)[:, None]
wave = 0.03 * (noise(9, 2) - 0.5) + 0.02 * (noise(23, 2) - 0.5)
d = v - EDGE + wave
body = np.where(d < 0, 0.30 * np.exp(d / 0.028), 0.0)       # dark under the train, so the wheels stay hidden
rim = np.exp(-(d / np.where(d < 0, 0.018, 0.032)) ** 2) * (0.75 + 0.5 * noise(30, 3))
spill = np.where(d > 0, np.exp(-d / 0.09), np.exp(d / 0.02)) * 0.40 * (0.6 + 0.8 * noise(12, 6))
lines = np.zeros((H, W), np.float32)
for k in range(64):                                       # wisps leave the rim, sweep back along the train and fade
    x, y = rng.random() * W, (EDGE - 0.02 + 0.30 * rng.random() ** 1.6) * H
    n, step = int(rng.integers(26, 60)), 9.0
    a = rng.uniform(0.05, 0.5); bend = rng.uniform(-0.014, 0.004); w0 = rng.uniform(2.0, 6.0); ph = rng.random() * 6.3
    layer = np.zeros((H, W), np.float32)
    for i in range(n):
        t = i / n
        an = a + bend * i + 0.22 * np.sin(i * 0.21 + ph)
        x2, y2 = x - step * np.cos(an), y + step * np.sin(an) * 0.8
        s = np.sin(np.pi * min(1, t * 1.15 + 0.08)) ** 0.8
        for o in (-W, 0, W):
            cv2.line(layer, (int((x + o) * 8), int(y * 8)), (int((x2 + o) * 8), int(y2 * 8)), float(s), max(1, int(round(w0 * s))), cv2.LINE_AA, 3)
        x, y = x2, y2
        if y > H * 0.97: break
    lines = np.maximum(lines, layer * rng.uniform(0.5, 1.0))
for k in range(70):                                       # loose sparks
    x, y, r = rng.random() * W, (EDGE + 0.03 + 0.5 * rng.random() ** 1.4) * H, rng.uniform(1.5, 5)
    for o in (-W, 0, W): cv2.ellipse(lines, (int(x + o), int(y)), (int(r * 1.8), int(r)), 0, 0, 360, float(rng.uniform(0.5, 1)), -1, cv2.LINE_AA)
fade = np.clip((1 - v) / 0.22, 0, 1) ** 1.2
lines *= fade
lines *= np.where(d < 0, np.exp(d / 0.02), 1.0)
a = np.clip(np.maximum(body, 0) + rim * 0.55 + spill * fade + lines * 0.95 + blur(lines, 9) * 0.6, 0, 1.6) / 1.5
a = np.clip(a, 0, 1)
# A blue that stays clear of the cyan kept for things players can use. Only the thin cores go pale.
stop = np.float32([[0.01, 0.13, 0.42], [0.04, 0.42, 0.90], [0.16, 0.68, 1.0], [0.72, 0.94, 1.0]])
c = np.stack([np.interp(a, [0, 0.45, 0.8, 1], stop[:, i]) for i in range(3)], -1)
out = np.dstack([c[..., ::-1], a]) * 255
cv2.imwrite(sys.argv[1] + "/T_Train_Aura.png", out.astype(np.uint8))
print("aura ok")
