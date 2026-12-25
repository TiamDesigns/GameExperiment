"""Paints the smoke, streak and spark pictures the effects use. Run from this folder: python3 paint_puffs.py"""
import numpy as np
from PIL import Image, ImageFilter
N, S = 4, 256
rng = np.random.default_rng(7)
def noise(size, cell):
    g = rng.random((size//cell+2, size//cell+2)).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize((size+2*cell, size+2*cell), Image.BICUBIC))[cell//2:cell//2+size, cell//2:cell//2+size]
def puff():
    """A cauliflower cloud: overlapping balls, each with a lit top-left, a body tone and a dark underside."""
    K = S*2; y, x = np.mgrid[0:K, 0:K].astype(np.float32)/K*2-1
    wob = (noise(K, 64)-.5)*.10+(noise(K, 24)-.5)*.05
    tone = np.zeros((K, K), np.float32); a = np.zeros((K, K), np.float32)
    n = 22
    balls = []
    for i in range(n):
        t = rng.uniform(0, 2*np.pi); d = .46*np.sqrt(rng.random()); balls.append((d*np.cos(t), d*np.sin(t)*.9, rng.uniform(.24, .44)*(1.15-d*.8)))
    balls.sort(key=lambda b: -b[1]*.2-b[2])
    for cx, cy, r in balls:
        q = np.hypot(x-cx+wob, y-cy+wob)/r; m = np.clip((1-q)*2.6, 0, 1); m = m*m*(3-2*m)
        lit = -(x-cx)*.55/r-(y-cy)*.85/r+wob*3
        st = lambda a: np.clip((lit-a)/.55+.5, 0, 1); s = .44+.15*st(-.15)+.17*st(.5)
        tone = tone*(1-m)+s*m; a = np.maximum(a, np.clip(m*1.2, 0, 1))
    im = np.dstack([np.clip(tone*255, 0, 255)]*3+[a*255]).astype(np.uint8)
    return Image.fromarray(im, 'RGBA').resize((S, S), Image.LANCZOS)
sheet = Image.new('RGBA', (N*S, S)); soft = Image.new('RGBA', (N*S, S))
for i in range(N):
    p = puff(); sheet.paste(p, (i*S, 0))
    r, g, b, a = p.split(); y, x = np.mgrid[0:S, 0:S]/S*2-1
    fall = np.clip(1.15-np.hypot(x, y)*1.25, 0, 1)*(0.45+.9*noise(S, 48))
    aa = np.asarray(a.filter(ImageFilter.GaussianBlur(9)), np.float32)*np.clip(fall, 0, 1)
    t = np.asarray(r.filter(ImageFilter.GaussianBlur(5)), np.float32)*.25+.75*250
    soft.paste(Image.fromarray(np.dstack([t, t, t, aa]).astype(np.uint8), 'RGBA'), (i*S, 0))
sheet.save('../Texture/T_Puff.png'); soft.save('../Texture/T_PuffSoft.png')
# Long thin spirit streaks, four shapes in a column. White, so the effect chooses the colour.
W, H = 512, 128; col = Image.new('RGBA', (W, H*4))
for k in range(4):
    x = np.linspace(-1, 1, W)[None]; y = np.linspace(-1, 1, H)[:, None]; v = np.zeros((H, W), np.float32)
    for j in range(3):
        c = rng.uniform(-.35, .35)+rng.uniform(.15, .4)*np.sin(x*rng.uniform(1.5, 3)+rng.uniform(0, 6)); w = (.012+.03*(1-x*x))*rng.uniform(.5, 1.2)
        env = np.clip(1-((x-rng.uniform(-.25, .25))/rng.uniform(.5, .75))**2, 0, 1)
        v = np.maximum(v, (np.exp(-((y-c)/w)**2)+.22*np.exp(-((y-c)/(w*4))**2))*env)
    col.paste(Image.fromarray(np.dstack([np.full((H, W, 3), 255, np.uint8), (np.clip(v, 0, 1)*255).astype(np.uint8)]), 'RGBA'), (0, k*H))
col.save('../Texture/T_Streak.png')
y, x = np.mgrid[0:64, 0:64]/63*2-1; d = np.hypot(x, y); v = np.clip(np.exp(-(d/.22)**2)+.35*np.exp(-(d/.5)**2)*(d < 1)*np.clip(1-d, 0, 1), 0, 1)
Image.fromarray(np.dstack([np.full((64, 64, 3), 255, np.uint8), (v*255).astype(np.uint8)]), 'RGBA').save('../Texture/T_Spark.png')
