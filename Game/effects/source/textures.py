"""Paints every texture the effects use. No downloaded art. Run: python3 textures.py
The alpha of a painted texture is a height, 1 in the middle and 0 at the rim, so an effect
can eat a shape away with a hard edge instead of fading it like photo smoke."""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "textures")
os.makedirs(OUT, exist_ok=True)
FONT = os.environ.get("TICKET_FONT", "MaShanZheng-Regular.ttf")
LINE = (0x1A, 0x12, 0x20)


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], float)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(n, lo, hi, seed, beta=1.0):
    "Noise that tiles, made of waves between lo and hi per tile. 0 to 1."
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.normal(size=(n, n)))
    k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n
    f *= np.where((k >= lo) & (k <= hi), 1 / np.maximum(k, 1) ** beta, 0)
    v = np.fft.ifft2(f).real
    a, b = np.percentile(v, [1, 99])
    return np.clip((v - a) / (b - a), 0, 1)


def grid(n, m=None):
    y, x = np.mgrid[0:n, 0 : (m or n)]
    return (x + 0.5) / (m or n) * 2 - 1, (y + 0.5) / n * 2 - 1


def bands(v, stops, soft=0.012):
    "Hard bands of color, like cel paint. stops: [(value, '#hex'), ...] from low to high."
    out = np.zeros(v.shape + (3,)) + hx(stops[0][1])
    for t, c in stops[1:]:
        k = ss(t - soft, t + soft, v)[..., None]
        out = out * (1 - k) + hx(c) * k
    return out


def put(name, rgb, a):
    rgb = np.broadcast_to(np.asarray(rgb, float), a.shape + (3,))
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).round().astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))


# ---- painted puffs: 2 x 2 sheet of four clouds, one sheet per color set
PUFFS = {
    "puff_fog": ("#0f0a16", "#1c1328", "#33224a", "#5a3d7c"),
    "puff_ink": ("#07050b", "#0f0a16", "#1b1428", "#3a2a52"),
    "puff_smoke": ("#2a2029", "#4a3b44", "#76626a", "#a8949a"),
    "puff_steam": ("#6b6a88", "#a3a5bd", "#d8dbe6", "#ffffff"),
    "puff_ghost": ("#1f5a70", "#3aa3a8", "#8fe8d8", "#eafff6"),
    "puff_gold": ("#7a4a1c", "#c98a26", "#f2c84b", "#fff3b8"),
    "puff_fire": ("#7a1c2a", "#d8431f", "#ff9a2a", "#fff0a0"),
    "puff_frost": ("#2f4f9a", "#5e9be0", "#b4e4ff", "#ffffff"),
    "puff_soul": ("#2a1650", "#5b2f9e", "#a866ee", "#f0d8ff"),
}


def puff_height(n, seed):
    """One cartoon cloud: round lobes, each with a smooth swell, melted together where they meet."""
    r = np.random.default_rng(seed)
    x, y = grid(n)
    x = x + (noise(n, 2, 6, seed + 50) - 0.5) * 0.05
    y = y + (noise(n, 2, 6, seed + 90) - 0.5) * 0.05
    count = 7
    angles = np.linspace(0, 2 * np.pi, count + 1)[:-1] + r.uniform(-0.2, 0.2, count)
    lobes = [(0.0, 0.0, 0.56)] + [
        (np.cos(t) * d, np.sin(t) * d, size) for t, d, size in zip(angles, r.uniform(0.44, 0.54, count), r.uniform(0.3, 0.42, count))
    ]
    lobes += [(px, py, size) for px, py, size in zip(r.uniform(-0.3, 0.3, 3), r.uniform(-0.3, 0.3, 3), r.uniform(0.24, 0.32, 3))]
    height = np.full((n, n), -1.0)
    for index, (cx, cy, size) in enumerate(lobes):
        q = 1 - ((x - cx) ** 2 + (y - cy) ** 2) / size**2
        lift = 0.12 if index > count else 0.0
        height = np.maximum(height, np.where(q > 0, np.sqrt(np.maximum(q, 0)) * size + lift, -1.0))
    inside = height > 0
    soft = nd.gaussian_filter(np.where(inside, height, 0), n * 0.012)
    gy, gx = np.gradient(soft, 2 / n)
    return inside, gx, gy, np.clip(nd.distance_transform_edt(inside) / n / 0.06, 0, 1)


def puffs():
    n = 512
    parts = [puff_height(n, s) for s in (3, 8, 15, 23)]
    paint = noise(n, 3, 24, 7, 0.9)
    # Alpha is high everywhere inside, with a little noise in it. A fading puff therefore breaks up into holes instead of turning into mist.
    holes = noise(n, 4, 12, 11, 0.8)
    for name, (c0, c1, c2, c3) in PUFFS.items():
        rgb = np.zeros((2 * n, 2 * n, 3))
        al = np.zeros((2 * n, 2 * n))
        for i, (inside, gx, gy, e) in enumerate(parts):
            light = (0.45 * gx + 0.75 * gy) * 0.62 + (paint - 0.5) * 0.18
            c = bands(light, [(-9, c0), (-0.36, c1), (0.16, c2), (0.62, c3)], 0.02)
            sl = np.s_[(i // 2) * n : (i // 2 + 1) * n, (i % 2) * n : (i % 2 + 1) * n]
            rgb[sl] = np.where(inside[..., None], c, hx(c0))
            al[sl] = e * (0.62 + 0.38 * holes) * inside
        im = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), "RGBA").resize((n, n), Image.LANCZOS)
        im.save(os.path.join(OUT, name + ".png"))


# ---- fire tongue: 4 x 4 frames that loop
FIRES = {
    "flame": ("#5a1230", "#c22a1e", "#ff7a1a", "#ffc83a", "#fffbd0"),
    "flame_ghost": ("#123a5a", "#1f8f9e", "#4fe0c8", "#b4fff0", "#ffffff"),
    "flame_white": ("#555555", "#8a8a8a", "#bbbbbb", "#e2e2e2", "#ffffff"),
}


def flame_frames(n=256, frames=16):
    a, b = noise(n * 2, 1, 4, 31, 0.8), noise(n * 2, 3, 9, 32, 0.7)
    x, y = grid(n)
    up = (1 - y) / 2
    out = []
    for f in range(frames):
        s = int(f / frames * n * 2)
        na, nb = np.roll(a, -s, 0)[: n * 2 : 2, : n * 2 : 2], np.roll(b, -s * 2 % (n * 2), 0)[: n * 2 : 2, : n * 2 : 2]
        xx = x + (na - 0.5) * 0.95 * up**1.1 + (nb - 0.5) * 0.3 * up
        w = 0.62 * np.clip(up / 0.16, 0, 1) ** 0.5 * (1 - up) ** 0.72 + 0.02
        body = 1 - np.abs(xx) / w
        tear = (nb - 0.42) * 2.1 * ss(0.45, 0.95, up)
        h = body - np.maximum(tear, 0) - ss(0.86, 1, up) * 1.2
        h[up < 0.03] = -1
        out.append(np.clip(h, 0, 1))
    return out


def flames():
    fr = flame_frames()
    n = 256
    for name, (c0, c1, c2, c3, c4) in FIRES.items():
        rgb = np.zeros((1024, 1024, 3))
        al = np.zeros((1024, 1024))
        up = (1 - grid(n)[1]) / 2
        for i, h in enumerate(fr):
            v = h - up * 0.32 + 0.1
            sl = np.s_[(i // 4) * n : (i // 4 + 1) * n, (i % 4) * n : (i % 4 + 1) * n]
            rgb[sl] = bands(v, [(-9, c0), (0.02, c1), (0.17, c2), (0.38, c3), (0.62, c4)], 0.015)
            al[sl] = np.clip(h * 1.6, 0, 1)
        put(name, rgb, al)


def simple():
    n = 256
    x, y = grid(n)
    d = np.hypot(x, y)
    W = (255, 255, 255)
    put("glow", W, np.clip(1 - d, 0, 1) ** 2.2)
    put("dot", W, ss(1, 0.82, d))
    put("core", W, np.clip(1 - d, 0, 1) ** 0.8 * ss(1, 0.7, d))
    put(
        "star",
        W,
        np.clip(
            np.clip(1 - d, 0, 1) ** 3
            + 0.9 * np.maximum(np.exp(-np.abs(y) * 42) * (1 - np.abs(x)) ** 1.6, np.exp(-np.abs(x) * 42) * (1 - np.abs(y)) ** 1.6),
            0,
            1,
        ),
    )
    put("spark", W, ss(1, 0.55, np.abs(x) ** 1.0 + (np.abs(y) / np.clip(0.55 * (1 - (x + 1) / 2) ** 0.8 + 0.06, 0.01, 1)) ** 2 * 0.6))
    put("streak", W, np.exp(-((y * 3.2) ** 2)) * ss(-1, 0.6, x) * ss(1, 0.86, x))
    put("beam", W, np.exp(-((x * 2.6) ** 2)) * ss(1, 0.35, np.abs(y)))
    put("shaft", W, (np.exp(-((x * 2.4) ** 2))) * ss(1.0, -0.9, -y) * ss(1, 0.9, y))
    # stretched noises that tile, for the warping and eating away of sheets
    m = 512
    a, b, c = noise(m, 2, 7, 1, 1.1), noise(m, 5, 22, 2, 0.8), noise(m, 2, 6, 5, 1)
    put("noise_soft", np.dstack([a * 255] * 3), a * 0.85 + 0.15)
    put("noise_warp", np.dstack([a * 255, c * 255, a * 0 + 128]), np.ones((m, m)))
    ink = np.clip(0.55 * a + 0.6 * b * a + 0.12, 0, 1)
    put("ink_sheet", bands(ink, [(-1, "#5d3d86"), (0.34, "#33224a"), (0.44, "#1c1328"), (0.58, "#0c0812")]), np.clip(ink * 1.15, 0, 1))
    wisp = np.clip(1 - np.abs(noise(m, 2, 8, 44, 1) - 0.5) * 5.5, 0, 1)
    put("wisps", W, wisp)
    streaky = nd.zoom(noise(m, 3, 30, 9, 0.6)[:64], (8, 1), order=1)
    streaky = np.clip((np.roll(nd.gaussian_filter(streaky, (14, 0), mode="wrap"), 0, 0) - 0.38) * 3.4, 0, 1)
    put("rush", W, streaky * ss(0, 0.16, (grid(m)[1] + 1) / 2) * ss(1, 0.8, (grid(m)[1] + 1) / 2))
    # rock and coal chip, cel shaded
    p = np.array([(np.cos(t) * r, np.sin(t) * r) for t, r in zip(np.linspace(0, 6.28, 8)[:-1], (0.9, 0.75, 0.92, 0.7, 0.95, 0.72, 0.85))])
    for name, cs in (("chip_coal", ("#0f0c14", "#241d2b", "#453a4e", "#7c6f86")), ("chip_rock", ("#3b2f36", "#5e4c4e", "#8a7168", "#c0a48e"))):
        S = 512
        im = Image.new("RGBA", (S, S))
        dr = ImageDraw.Draw(im)
        q = lambda v: tuple(v * S / 2 * 0.92 + S / 2)
        dr.polygon([q(v) for v in p], fill=LINE + (255,))
        top = np.array((-0.1, -0.18))
        for i in range(7):
            A, B = p[i] * 0.9, p[(i + 1) % 7] * 0.9
            m1 = (A + B) / 2
            k = -m1[0] * 0.5 - m1[1] * 0.8
            dr.polygon([q(A), q(B), q(top)], fill=tuple(int(v) for v in hx(cs[0 if k < -0.3 else 1 if k < 0.1 else 2])) + (255,))
        dr.polygon([q(top + (p[i] - top) * 0.42) for i in range(7)], fill=tuple(int(v) for v in hx(cs[3])) + (255,))
        im.resize((128, 128), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def bolts():
    n, S = 256, 4
    sheet = Image.new("L", (1024 * 2, 1024 * 2), 0)
    d = ImageDraw.Draw(sheet)
    core = Image.new("L", sheet.size, 0)
    dc = ImageDraw.Draw(core)

    def bolt(r, x, y0, y1, w, amp, ox, depth=0):
        pts = [(x, y0)]
        k = max(4, int((y1 - y0) / 105))
        drift = 0
        for i in range(1, k + 1):
            t = i / k
            drift = drift * 0.4 + r.uniform(-amp, amp)
            xx = x + drift * (1 - abs(2 * t - 1) ** 3 if depth == 0 else 1) + (0 if depth == 0 else ox * t)
            pts.append((xx, y0 + (y1 - y0) * t))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            ww = w * (1 - 0.45 * i / k) if depth == 0 else w * (1 - i / k * 0.9)
            d.line([a, b], fill=255, width=int(ww))
            d.ellipse([b[0] - ww / 2, b[1] - ww / 2, b[0] + ww / 2, b[1] + ww / 2], fill=255)
            dc.line([a, b], fill=255, width=max(2, int(ww * 0.42)))
            dc.ellipse([b[0] - ww * 0.2, b[1] - ww * 0.2, b[0] + ww * 0.2, b[1] + ww * 0.2], fill=255)
        if depth < 2:
            for i in range(1, k - 1):
                if r.random() < (0.42 if depth == 0 else 0.3):
                    bolt(
                        r,
                        pts[i][0],
                        pts[i][1],
                        min(pts[i][1] + r.uniform(200, 480), 2040),
                        w * 0.45,
                        amp * 0.5,
                        r.choice([-1, 1]) * r.uniform(90, 190),
                        depth + 1,
                    )

    for i in range(4):
        bolt(np.random.default_rng(60 + i), 256 + 512 * i, 0, 2047, 30, 70, 0)
    a = np.asarray(sheet.resize((1024, 1024), Image.LANCZOS)) / 255
    c = np.asarray(core.resize((1024, 1024), Image.LANCZOS)) / 255
    put("bolt", bands(c, [(-1, "#8f8f8f"), (0.5, "#ffffff")], 0.3), a)


def decals():
    S = 1024
    im = Image.new("L", (S, S))
    d = ImageDraw.Draw(im)
    C = S / 2

    def ring(r, w):
        d.ellipse([C - r, C - r, C + r, C + r], outline=255, width=w)

    # the iron wheel inside a ring of track. The ties stay between the rails, so the edge never looks like a gear
    ring(500, 14)
    ring(424, 14)
    for i in range(40):
        t = i / 40 * 6.2832
        d.line([(C + np.cos(t) * 416, C + np.sin(t) * 416), (C + np.cos(t) * 492, C + np.sin(t) * 492)], fill=170, width=16)
    d.ellipse([C - 300, C - 300, C + 300, C + 300], fill=80)
    ring(350, 52)
    for i in range(5):
        t = -np.pi / 2 + i * 1.25664
        lip = [(-20, 205), (-17, 235), (0, 246), (17, 235), (20, 205), (15, 142), (0, 128), (-15, 142)]
        q = [(C + np.cos(t + np.radians(a)) * r, C + np.sin(t + np.radians(a)) * r) for a, r in lip]
        d.polygon(q, fill=0)
        d.line(q + q[:2], fill=255, width=13, joint="curve")
    d.ellipse([C - 86, C - 86, C + 86, C + 86], fill=80)
    ring(86, 24)
    d.ellipse([C - 30, C - 30, C + 30, C + 30], fill=255)
    put("wheel_mark", (255, 255, 255), np.asarray(im) / 255.0)
    # star shaped crack in the ground
    im = Image.new("L", (S, S))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(4)
    for i in range(11):
        t = i / 11 * 6.28 + r.uniform(-0.2, 0.2)
        p = np.array((C, C))
        w = 40.0
        L = r.uniform(0.6, 1) * 80
        for k in range(6):
            q = p + np.array((np.cos(t), np.sin(t))) * L
            d.line([tuple(p), tuple(q)], fill=255, width=int(max(w, 3)))
            if r.random() < 0.6:
                t2 = t + r.choice([-1, 1]) * r.uniform(0.5, 0.9)
                d.line([tuple(q), tuple(q + np.array((np.cos(t2), np.sin(t2))) * L * 0.8)], fill=255, width=int(max(w * 0.5, 3)))
            p = q
            t += r.uniform(-0.45, 0.45)
            w *= 0.72
    put("crack", (255, 255, 255), np.asarray(im.filter(ImageFilter.GaussianBlur(1.5))) / 255.0)
    # soot blot
    n = 512
    x, y = grid(n)
    a = np.arctan2(y, x)
    h = 1 - np.hypot(x, y) / (0.72 + 0.22 * (noise(n, 2, 14, 12, 0.8) - 0.3))
    put("scorch", (255, 255, 255), np.clip(h * 1.8, 0, 1))
    # ghost rails seen from above, tiles along x
    m = np.zeros((256, 512))
    X, Y = np.meshgrid(np.arange(512), np.arange(256))
    m[(np.abs(Y - 62) < 9) | (np.abs(Y - 194) < 9)] = 1
    m[(X % 64 < 20) & (np.abs(Y - 128) < 104)] = np.maximum(m[(X % 64 < 20) & (np.abs(Y - 128) < 104)], 0.55)
    put("rails", (255, 255, 255), nd.gaussian_filter(m, 1))


def ticket():
    W, H = 384, 768
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    g = (0xF4, 0xC8, 0x3C, 255)
    dk = (0x9C, 0x2A, 0x1C, 255)
    d.rounded_rectangle([14, 14, W - 14, H - 14], 26, fill=LINE + (255,))
    d.rounded_rectangle([30, 30, W - 30, H - 30], 16, fill=g)
    d.rectangle([30, 30, 92, H - 46], fill=(0xFF, 0xE6, 0x86, 255))
    d.rectangle([W - 74, 60, W - 30, H - 40], fill=(0xD8, 0x9A, 0x26, 255))
    for yy in (190, H - 190):
        for s in (0, W):
            d.ellipse([s - 40, yy - 34, s + 40, yy + 34], fill=(0, 0, 0, 0))
            d.arc([s - 50, yy - 44, s + 50, yy + 44], 0, 360, fill=LINE + (255,), width=12)
    cx, cy = W // 2, 118
    d.ellipse([cx - 58, cy - 58, cx + 58, cy + 58], outline=dk, width=13)  # wheel stamp
    for i in range(6):
        t = i * np.pi / 3
        d.line([(cx, cy), (cx + np.cos(t) * 54, cy + np.sin(t) * 54)], fill=dk, width=9)
    # "last train of the night" in brush letters. Font: Ma Shan Zheng, SIL Open Font License
    f = ImageFont.truetype(FONT, 150)
    for ch, yy in zip("末班车", (268, 404, 540)):
        d.text((cx, yy), ch, font=f, fill=dk, anchor="mm")
    d.line([(70, 616), (W - 70, 616)], fill=dk, width=8)
    d.polygon([(cx, 640), (cx + 34, 690), (cx, 728), (cx - 34, 690)], fill=dk)
    im = im.resize((192, 384), Image.LANCZOS)
    im.save(os.path.join(OUT, "ticket.png"))
    a = np.asarray(im)[..., 3] / 255.0
    put("ticket_glow", (255, 255, 255), nd.gaussian_filter(np.pad(a, 48), 14))


def claw():
    "A reaching fog hand, fingers up. Alpha is a height so it can be eaten away."
    S = 1024
    im = Image.new("L", (S, S))
    d = ImageDraw.Draw(im)

    def limb(pts, w0, w1):
        pts = np.array(pts, float)
        t = np.linspace(0, 1, 60)
        k = len(pts) - 1
        P = sum(np.math.comb(k, i) * ((1 - t) ** (k - i) * t**i)[:, None] * pts[i] for i in range(k + 1)) if hasattr(np, "math") else None
        return P

    import math

    def curve(pts, w0, w1):
        pts = np.array(pts, float)
        k = len(pts) - 1
        for t in np.linspace(0, 1, 150):
            q = sum(math.comb(k, i) * (1 - t) ** (k - i) * t**i * pts[i] for i in range(k + 1))
            w = w0 + (w1 - w0) * t**0.8
            d.ellipse([q[0] - w, q[1] - w, q[0] + w, q[1] + w], fill=255)

    curve([(512, 1060), (470, 860), (500, 640)], 150, 125)
    curve([(420, 640), (330, 470), (250, 330), (290, 130)], 58, 7)
    curve([(480, 600), (440, 380), (420, 200), (500, 20)], 60, 7)
    curve([(560, 600), (590, 400), (600, 230), (680, 70)], 58, 7)
    curve([(610, 660), (700, 520), (760, 390), (850, 270)], 50, 6)
    curve([(400, 740), (240, 700), (170, 580), (190, 450)], 52, 6)
    a = np.asarray(im.resize((512, 512), Image.LANCZOS)) / 255.0
    h = np.clip(nd.distance_transform_edt(a > 0.5) / 34, 0, 1)
    gy, gx = np.gradient(nd.gaussian_filter(h, 5))
    pn = noise(512, 3, 24, 7, 0.9)
    l = (gx * 0.6 + gy * 0.75) * 34 * 0.8 + (pn - 0.5) * 0.4
    rgb = bands(l, [(-9, "#0f0a16"), (-0.12, "#1c1328"), (0.16, "#3a2654"), (0.5, "#6d4a96")], 0.03)
    put("claw", rgb, h**0.7 * (a > 0.5) * ss(0, 0.2, 1 - (grid(512)[1] + 1) / 2 + 0.02))
    # pair of eyes that slant inwards
    n = 256
    x, y = grid(n)
    e = np.zeros((n, n))
    for s in (-1, 1):
        u = (x - s * 0.42) * s
        v = y - u * -0.55 * -1
        e = np.maximum(e, np.clip(1 - (np.abs(u) / 0.33) ** 1.6 - (np.abs(v) / 0.15) ** 1.4, 0, 1))
    put("eyes", bands(e, [(-1, "#b04cff"), (0.25, "#ffd0ff"), (0.5, "#ffffff")], 0.1), np.clip(e * 3, 0, 1))


def frost():
    S = 1024
    im = Image.new("L", (S, S))
    d = ImageDraw.Draw(im)
    C = np.array((S / 2, S / 2))
    for i in range(6):
        t = i * np.pi / 3
        a = np.array((np.cos(t), np.sin(t)))
        d.line([tuple(C), tuple(C + a * 480)], fill=255, width=22)
        for r, L in ((150, 110), (260, 150), (370, 90)):
            for s in (-1, 1):
                u = t + s * np.pi / 3
                d.line([tuple(C + a * r), tuple(C + a * r + np.array((np.cos(u), np.sin(u))) * L)], fill=255, width=15)
    put("flake", (255, 255, 255), np.asarray(im.resize((256, 256), Image.LANCZOS)) / 255.0)
    x, y = grid(256)
    f = np.clip(1 - np.abs(x) / np.clip(0.34 * (1 - y**2) ** 0.8 + 0.001, 0.001, 1), 0, 1)
    vane = 0.75 + 0.25 * np.sin((y * 26 + np.abs(x) * 30))
    put("feather", bands(f * vane, [(-1, "#d9a441"), (0.12, "#ffe08a"), (0.4, "#fffbe0")], 0.05), ss(0, 0.08, f))


if __name__ == "__main__":
    puffs()
    flames()
    simple()
    bolts()
    decals()
    ticket()
    claw()
    frost()
    fs = sorted(f for f in os.listdir(OUT) if f.endswith(".png"))
    cell = 200
    W = 8
    sheet = Image.new("RGB", (cell * W, (cell + 16) * ((len(fs) + W - 1) // W)), (92, 98, 110))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs):
        im = Image.open(os.path.join(OUT, f)).convert("RGBA")
        im.thumbnail((cell - 8, cell - 8))
        p = (i % W * cell + 4, i // W * (cell + 16) + 4)
        sheet.paste(im, p, im)
        d.text((p[0], p[1] + cell - 6), f, fill="white")
    sheet.save("all_textures.png")
    print(len(fs))
