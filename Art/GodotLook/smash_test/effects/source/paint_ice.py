"""Paints the pictures the ice effects use, into ../Texture. Run from this folder: python3 paint_ice.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S, BIG = 256, 1024
rng = np.random.default_rng(12)
def sheet(name, cells, size=(S, S)):
    out = Image.new('RGBA', (size[0]*len(cells), size[1]))
    for i, c in enumerate(cells): out.paste(c.resize(size, Image.LANCZOS), (i*size[0], 0))
    out.save(f'../Texture/{name}.png')
def blank(w=BIG, h=BIG): return Image.new('RGBA', (w, h), (190, 232, 245, 0))
def chip():
    """A cut splinter: an uneven outline split into a lit, a middle and a dark face."""
    im = blank(); d = ImageDraw.Draw(im); n = int(rng.integers(5, 7)); long = rng.uniform(.38, .75)
    a = np.sort(rng.uniform(0, 2*np.pi, n)*.35+np.linspace(0, 2*np.pi, n, endpoint=False)*.65+rng.uniform(0, .6)); r = rng.uniform(.68, .96, n)*BIG/2
    p = [(BIG/2+x*np.cos(t)*long, BIG/2+x*np.sin(t)) for t, x in zip(a, r)]; mid = (BIG/2+rng.uniform(-70, 70)*long, BIG/2+rng.uniform(-120, 120))
    tones = [(246, 252, 255), (168, 220, 236), (92, 172, 204), (206, 238, 248), (124, 194, 218), (228, 246, 252)]
    for i in range(n): d.polygon([p[i], p[(i+1) % n], mid], fill=tones[i % 6]+(255,))
    d.line(p+[p[0]], fill=(255, 255, 255, 255), width=14, joint='curve')
    return im
sheet('T_IceChip', [chip() for _ in range(4)], (128, 128))
def noise(size, cell):
    g = rng.random((size//cell+3, size//cell+3)).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize((size+3*cell,)*2, Image.BICUBIC))[cell:cell+size, cell:cell+size]
def puff(hard):
    """A cloud of overlapping balls. hard gives two flat tones with a crisp edge, otherwise soft powder."""
    K = S*2; y, x = np.mgrid[0:K, 0:K].astype(np.float32)/K*2-1
    wob = (noise(K, 64)-.5)*(.06 if hard else .22)+(0 if hard else (noise(K, 20)-.5)*.10)
    tone = np.zeros((K, K), np.float32); a = np.zeros((K, K), np.float32); balls = []
    for _ in range(9 if hard else 20):
        t = rng.uniform(0, 2*np.pi); q = .48*np.sqrt(rng.random()); balls.append((q*np.cos(t), q*np.sin(t), rng.uniform(.26, .42)*(1.15-q*.7)))
    for cx, cy, r in sorted(balls, key=lambda b: b[1]):
        q = np.hypot(x-cx+wob, y-cy+wob)/r; m = np.clip((1-q)*(60 if hard else 2.0), 0, 1)
        lit = -(x-cx)*.5/r-(y-cy)*.9/r+wob*2; s = (.80 if hard else .88)+(.20 if hard else .12)*np.clip((lit+.1)/(.03 if hard else .8)+.5, 0, 1)
        tone = tone*(1-m)+s*m; a = np.maximum(a, m)
    if not hard: a *= np.clip(1.2-np.hypot(x, y)*1.2, 0, 1)*(.55+.6*noise(K, 40))
    v = np.clip(tone, .55, 1); im = np.dstack([v**1.5*255, v**.75*255, np.clip(v**.35*255, 0, 255), np.clip(a, 0, 1)*255]).astype(np.uint8)
    im = Image.fromarray(im, 'RGBA'); return im if hard else im.filter(ImageFilter.GaussianBlur(3))
sheet('T_IceSnow', [puff(False) for _ in range(4)]); sheet('T_IceFlat', [puff(True) for _ in range(4)])
def white(v, size): return Image.fromarray(np.dstack([np.full(v.shape+(3,), 255, np.uint8), (np.clip(v, 0, 1)*255).astype(np.uint8)]), 'RGBA').resize(size, Image.LANCZOS)
y, x = np.mgrid[0:256, 0:256]/255.*2-1
v = np.exp(-(np.abs(x)/.035))*np.clip(1-np.abs(y), 0, 1)**2+np.exp(-(np.abs(y)/.035))*np.clip(1-np.abs(x), 0, 1)**2+np.exp(-(np.hypot(x, y)/.13)**2)
white(v, (128, 128)).save('../Texture/T_IceGlint.png')
y, x = np.mgrid[0:BIG, 0:BIG]/(BIG-1)*2-1; r = np.hypot(x, y); t = np.arctan2(y, x)
broken = np.interp((t+np.pi)/(2*np.pi)*48, range(49), np.r_[w := rng.uniform(.25, 1, 48), w[0]])
white((np.abs(r-.88) < .075*broken).astype(float), (512, 512)).save('../Texture/T_IceRing.png')
im = blank(); d = ImageDraw.Draw(im); n = 13
def star(lo, hi, seed):
    g = np.random.default_rng(seed); a = np.linspace(0, 2*np.pi, 2*n, endpoint=False)+g.uniform(-.06, .06, 2*n); q = np.where(np.arange(2*n) % 2, g.uniform(.42, .50, 2*n), g.uniform(.66, 1, 2*n))*(hi-lo)+lo
    return [(BIG/2+k*np.cos(b)*BIG/2, BIG/2+k*np.sin(b)*BIG/2) for b, k in zip(a, q)]
for k, c in ((.98, (52, 140, 190)), (.80, (150, 222, 244)), (.56, (255, 255, 255))): d.polygon([((px-BIG/2)*k+BIG/2, (py-BIG/2)*k+BIG/2) for px, py in star(0, 1, 3)], fill=c+(255,))
im.resize((512, 512), Image.LANCZOS).save('../Texture/T_IceStar.png')
W, H = 512, 128; col = Image.new('RGBA', (W, H*4))
for k in range(4):
    x = np.linspace(-1, 1, W)[None]; y = np.linspace(-1, 1, H)[:, None]; v = np.zeros((H, W))
    for _ in range(3):
        c = rng.uniform(-.3, .3)+rng.uniform(.15, .4)*np.sin(x*rng.uniform(1.5, 3)+rng.uniform(0, 6)); w = (.015+.035*(1-x*x))*rng.uniform(.5, 1.2)
        v = np.maximum(v, (np.exp(-((y-c)/w)**2)+.25*np.exp(-((y-c)/(w*4))**2))*np.clip(1-(x/rng.uniform(.6, .9))**2, 0, 1))
    col.paste(white(v, (W, H)), (0, k*H))
col.save('../Texture/T_IceWisp.png')
