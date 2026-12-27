"""Paints the two textures every environment model shares.
T_Env_Leaves.png  2048 px, painted leaf tufts with cut-out edges. Neutral in color: each model tints it with vertex colors.
T_Env_Glow.png    1024 px, flames, lit glass and spirit light.
Run: python3 atlas.py OUTDIR"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SS = 2; CELL = 512
# name: (x, y, w, h) in 1/2048 units, y from the top. Tufts grow from the bottom middle of their cell.
CELLS = {'point_a': (0, 0, 512, 512), 'point_b': (512, 0, 512, 512), 'droop_a': (1024, 0, 512, 512), 'droop_b': (1536, 0, 512, 512),
         'round_a': (0, 512, 512, 512), 'round_b': (512, 512, 512, 512), 'needle': (1024, 512, 512, 512), 'maple': (1536, 512, 512, 512),
         'frond': (0, 1024, 256, 1024), 'palm': (256, 1024, 256, 1024), 'strand_a': (512, 1024, 128, 1024), 'strand_b': (640, 1024, 128, 1024), 'bamboo': (768, 1024, 512, 512), 'grass': (768, 1536, 512, 512),
         'carpet': (1280, 1024, 768, 768), 'blade': (1280, 1792, 128, 256), 'petal': (1408, 1792, 128, 256), 'moss': (1536, 1792, 512, 256)}
def bez(a, b, c, n=14): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0], (1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in [i/n for i in range(n+1)]]
def leaf(d, base, ang, L, w, tone, r, belly=.42, bend=0., tip=1.0, rib=True):
    """One painted leaf: a lit half, a shaded half, a dark foot and a pale rib. ang 0 points up the cell."""
    n = 16; mid = []; x, y = base; a = ang
    for i in range(n+1): mid.append((x, y, a)); x += math.sin(a)*L/n; y -= math.cos(a)*L/n; a += bend/n
    def half(s, k=1.0):
        P = []
        for i, (px, py, pa) in enumerate(mid):
            t = i/n; q = math.sin(math.pi*min(1, t**(math.log(.5)/math.log(belly))))**.8 if 0 < t < 1 else 0; q *= (1-t*(1-tip)); P.append((px+math.cos(pa)*s*q*w/2*k, py+math.sin(pa)*s*q*w/2*k))
        return P
    M = [(p[0], p[1]) for p in mid]; lit = 1 if math.sin(ang) < .1 else -1; tone = .16+tone*.84
    def c(v): v = max(0, min(1, v)); return (int(255*min(1, v*1.02+.012)), int(255*v), int(255*max(0, v*.90+.03)), 255)
    for s, k in ((1, .90 if lit > 0 else 1.0), (-1, 1.0 if lit > 0 else .90)):
        E = half(s)
        for i in range(n): d.polygon([M[i], E[i], E[i+1], M[i+1], M[i]], fill=c(tone*k*(.70+.30*min(1, (i+1)/n*1.9))))      # Darker towards the foot.
    e = half(-lit, .93); d.line(e[6:-2], fill=c(tone*1.12), width=max(1, int(w*.05)))                # Lit rim, one brush stroke.
    if rib: d.line(M[3:-3], fill=c(tone*.80), width=max(1, int(w*.035)))
def canvas(w, h): im = Image.new('RGBA', (w*SS, h*SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def fan(sd, n, L, w, spread, belly=.42, rows=3, bend=.5, tip=1.0, W=512, H=512, foot=.96, tones=(.62, .94)):
    """A tuft: long dark leaves behind, short bright ones in front."""
    r = random.Random(sd); im, d = canvas(W, H); S_ = SS*W/512
    for row in range(rows):
        q = row/max(1, rows-1); m = n-row; tone = tones[0]+(tones[1]-tones[0])*q
        A = [(-1+2*(i+.5)/m) for i in range(m)]; r.shuffle(A)
        for a in A:
            l = L*(1-.30*q)*r.uniform(.86, 1.06)*(1-.42*abs(a)**1.5); leaf(d, ((256+a*40*(1-q*.3))*S_, (512*foot-14*q)*SS*H/512), a*spread*(1-.15*q)+r.uniform(-.06, .06), l*S_, w*S_*r.uniform(.9, 1.1), tone*r.uniform(.92, 1.08), r, belly, bend*a+r.uniform(-.12, .12), tip)
    return im
def strand(sd, W=128, H=1024):
    """A hanging willow rope: overlapping leaf pairs that read as a braid. Hangs from the top of its cell."""
    r = random.Random(sd); im, d = canvas(W, H); n = 17
    for i in range(n-1, -1, -1):
        t = i/n; y = (8+t*(H-150))*SS; k = (1.0-.45*t**1.5)
        for s in ((-1, 1) if i % 2 else (1, -1)): leaf(d, ((W/2+s*4)*SS, y), math.pi-s*r.uniform(.34, .46), 104*k*SS*r.uniform(.92, 1.08), 50*k*SS, (.62+.34*t if s < 0 else .52+.30*t)*r.uniform(.93, 1.07), r, .45, s*.75)
    leaf(d, (W/2*SS, (H-150)*SS), math.pi, 100*SS, 30*SS, .95, r); return im
def pinnate(sd, W, H, n, ang, L, w, belly=.4, stem=.55):
    r = random.Random(sd); im, d = canvas(W, H); y0, y1 = H*.985, H*.05
    for i in range(n):
        t = i/(n-1); y = y0+(y1-y0)*(.06+.90*t); l = L*(math.sin(math.pi*(.14+.80*t))**.8)
        for s in (-1, 1): leaf(d, (W/2*SS, y*SS), s*(ang*(1-.45*t))+r.uniform(-.05, .05), l*SS, w*SS, (.60+.32*t)*r.uniform(.9, 1.08), r, belly, s*.35)
    leaf(d, (W/2*SS, (y1+L*.42)*SS), 0, L*.5*SS, w*SS, .95, r); v = int(255*stem); d.line([(W/2*SS, y0*SS), (W/2*SS, (y1+L*.3)*SS)], fill=(v, int(v*.92), int(v*.7), 255), width=7*SS); return im
def star(sd):
    """Five-pointed maple leaves scattered over a tuft."""
    r = random.Random(sd); im, d = canvas(512, 512); P = [(256, 300, 120), (150, 250, 95), (362, 250, 95), (190, 150, 95), (320, 150, 95), (256, 90, 92), (110, 350, 85), (402, 350, 85), (256, 410, 95)]
    d.line([(256*SS, 505*SS), (256*SS, 200*SS)], fill=(120, 100, 90, 255), width=8*SS)
    for q, (x, y, s) in enumerate(P):
        a0 = r.uniform(-.5, .5); t = r.uniform(.72, 1.0)*(.75+.25*(1-y/512))
        for k, l in ((-2.0, .72), (2.0, .72), (-1.0, .95), (1.0, .95), (0, 1.12)): leaf(d, (x*SS, y*SS), a0+k, s*l*SS, s*.52*SS, t*(1.0 if k <= 0 else .88), r, .45)
    return im
def carpet(sd, W=768, droop=True, L=112, w=58, n=560):
    """Seamless leaf cover for the solid middle of a clump. Leaves hang down the cell, upper rows lie over lower ones."""
    r = random.Random(sd); im = Image.new('RGBA', (W*SS, W*SS), (92, 92, 84, 255)); d = ImageDraw.Draw(im); P = [(r.random()*W, r.random()*W) for _ in range(n)]
    P.sort(key=lambda p: -p[1]); 
    for wrap in (0,):
        for x, y in P:
            t = r.choice((.62, .70, .76, .82, .90)); a = math.pi+r.uniform(-.55, .55); l = L*r.uniform(.8, 1.15); b = r.uniform(-.5, .5); st = r.getstate()
            for dx in (-W, 0, W):
                for dy in (-W, 0, W):
                    if -L*1.3 < x+dx < W+L*1.3 and -L*1.4 < y+dy < W+L*1.4: leaf(d, ((x+dx)*SS, (y+dy)*SS), a, l*SS, w*SS, t, r, .45, b)
            r.setstate(st); r.random()
    return im
def single(tone, w, belly, W=128, H=256):
    im, d = canvas(W, H); r = random.Random(1); leaf(d, (W/2*SS, (H-4)*SS), 0, (H-10)*SS, w*SS, tone, r, belly); return im
def bleed(im):
    """Spreads leaf color under the cut-out, so small copies of the texture get no dark fringe."""
    a = np.asarray(im).astype(np.float32); al = a[..., 3:]/255; c = a[..., :3]*al; out = a[..., :3].copy(); have = al[..., 0] > .5; acc = np.where(have[..., None], a[..., :3], 0)
    for s in (2, 6, 20, 60):
        k = np.asarray(Image.fromarray(np.uint8(al[..., 0]*255)).filter(ImageFilter.BoxBlur(s))).astype(np.float32)/255
        b = np.stack([np.asarray(Image.fromarray(np.uint8(np.clip(c[..., i], 0, 255))).filter(ImageFilter.BoxBlur(s))).astype(np.float32) for i in range(3)], -1); ok = (~have)&(k > .02)
        acc[ok] = (b/np.maximum(k, .02)[..., None])[ok]; have |= ok
    acc[~have] = 120; return Image.fromarray(np.dstack([np.clip(acc, 0, 255), a[..., 3]]).astype(np.uint8), 'RGBA')
def leaves():
    A = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); put = lambda n, im: A.paste(im.resize(CELLS[n][2:], Image.LANCZOS), CELLS[n][:2])
    put('point_a', fan(1, 9, 440, 118, 1.15)); put('point_b', fan(2, 8, 430, 132, 1.05, .46))
    put('droop_a', fan(3, 12, 470, 74, .95, .38, 4, .9)); put('droop_b', fan(4, 11, 480, 82, .85, .36, 4, .8))
    put('round_a', fan(5, 8, 400, 176, 1.2, .62)); put('round_b', fan(6, 7, 410, 190, 1.1, .64))
    put('needle', fan(7, 19, 470, 34, 1.15, .35, 4, .3)); put('maple', star(8))
    put('frond', pinnate(9, 256, 1024, 17, 1.05, 128, 52)); put('palm', pinnate(10, 256, 1024, 30, .80, 150, 27, .35))
    put('strand_a', strand(11)); put('strand_b', strand(12)); put('bamboo', fan(13, 7, 470, 66, 1.35, .35, 2, .6)); put('grass', fan(14, 15, 490, 26, .62, .25, 3, .9))
    put('carpet', carpet(15)); put('blade', single(.92, 100, .4)); put('petal', single(.95, 118, .62)); put('moss', fan(16, 22, 250, 50, 1.3, .5, 4, .3, W=512, H=256))
    return bleed(A)
GLOW = {'fire': (0, 0, 256, 512), 'amber': (256, 0, 256, 512), 'teal': (512, 0, 128, 512), 'violet': (640, 0, 128, 512), 'dim': (768, 0, 64, 512), 'dimviolet': (832, 0, 64, 512), 'mist': (896, 0, 128, 512), 'berry': (0, 512, 256, 256),
        'window0': (256, 512, 192, 256), 'window1': (448, 512, 192, 256), 'window2': (640, 512, 192, 256), 'window3': (832, 512, 192, 256), 'lamp': (0, 768, 256, 256), 'ember': (256, 768, 128, 128)}
def indoors(kind, w=192, h=256):
    """A lamplit room behind a window: wall, lamp glow, curtains, and a shelf, a plant, a clock or a chair as a calm silhouette. Even and smooth, so it can't be taken for fire."""
    q = 4; W, H = w*q, h*q; v, u = np.mgrid[0:H, 0:W].astype(np.float32); u /= W; v /= H; lx, ly = ((.5, .30), (.36, .36), (.62, .30), (.5, .40))[kind]
    g = np.clip(1-np.hypot((u-lx)*.9, v-ly)*1.15, 0, 1)[..., None]; a, b = np.float32([150, 92, 46]), np.float32([246, 196, 118]); im = Image.fromarray(np.uint8(a*(1-g)+b*g)); d = ImageDraw.Draw(im)
    dark, mid, cloth = (92, 56, 38), (122, 76, 46), ((142, 62, 46), (70, 92, 84), (150, 104, 52), (112, 66, 72))[kind]; R = lambda x0, y0, x1, y1, c: d.rectangle([x0*W, y0*H, x1*W, y1*H], c)
    R(0, .86, 1, 1, dark)
    if kind == 0:                    # Shelf with jars.
        R(.24, .58, .78, .61, dark); [R(x, y, x+.07, .58, c) for x, y, c in ((.28, .48, mid), (.38, .44, cloth), (.48, .50, dark), (.58, .46, mid), (.68, .50, cloth))]; R(.30, .76, .72, .86, mid)
    elif kind == 1:                  # Plant on the sill.
        R(.56, .76, .74, .90, dark); [d.line([(.65*W, .78*H), ((.65+x)*W, y*H)], (74, 88, 52), int(.022*W)) for x, y in ((-.12, .60), (-.05, .54), (.03, .52), (.11, .58), (.15, .66))]; R(.14, .70, .40, .73, mid)
    elif kind == 2:                  # Picture and a table with a jug.
        R(.24, .30, .44, .48, dark); R(.27, .325, .41, .455, (176, 124, 74)); R(.2, .74, .84, .78, dark); R(.56, .64, .66, .74, cloth)
    else: d.ellipse([.40*W, .56*H, .60*W, .72*H], dark); R(.34, .70, .66, .88, dark)    # High back of a chair.
    for s in (0, 1):                 # Curtains, drawn to the sides.
        P = [(0, 0), (.24, 0), (.20, .30), (.13, .62), (.15, 1), (0, 1)]; d.polygon([((1-x if s else x)*W, y*H) for x, y in P], cloth); d.line([((1-x if s else x)*W, y*H) for x, y in ((.10, 0), (.09, .4), (.06, 1))], tuple(int(c*.78) for c in cloth), int(.02*W))
    R(0, 0, 1, .045, dark); return np.asarray(im.filter(ImageFilter.GaussianBlur(q*.8)).resize((w, h), Image.LANCZOS), np.float32)
def glow():
    """Each strip runs from its hot foot (bottom) to its tip (top). Values stay under white, and the game brightens them."""
    A = np.zeros((1024, 1024, 3), np.float32); rng = np.random.default_rng(3)
    def noise(h, w, s): g = rng.random((max(2, h//s)+2, max(2, w//s)+2)).astype(np.float32); return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))
    def ramp(t, C): t = np.clip(t, 0, 1)*(len(C)-1); i = np.minimum(t.astype(int), len(C)-2); f = (t-i)[..., None]; C = np.array([[int(c[j:j+2], 16) for j in (0, 2, 4)] for c in C], np.float32); return C[i]*(1-f)+C[i+1]*f
    for n, C in (('fire', ('ffd870', 'ffb03a', 'f5761e', 'dc4a16', 'b02c10')), ('amber', ('ffd27a', 'f4a83e', 'd98226', '9c5418')), ('teal', ('a4e8f2', '58cbe2', '2ba2ca', '1c78a4')), ('violet', ('c39ae8', '9464cf', '683ca8')), ('dim', ('5fb0b8', '3b8f9c', '2b6d7c')), ('dimviolet', ('9a78b8', '7d5a9c', '5d4078')), ('mist', ('9fe6f5', '46b4d6', '1f7fa8')), ('berry', ('ffc45e', 'f47c26', 'd84818', '9c2a12'))):
        x, y, w, h = GLOW[n]; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u = (u+.5)/w; v = 1-(v+.5)/h; nz = noise(h, w, 40)*.5+noise(h, w, 16)*.3+noise(h, w, 90)*.2-.5
        if n == 'amber': t = .30+np.maximum(abs(u-.5), abs(v-.42)*.8)*.85+nz*.75; t = np.floor(t*9)/9*.55+t*.45                # Old glass: hot middle, brushed blotches.
        elif n == 'berry': t = np.hypot(u-.40, v-.62)*1.5+nz*.25
        else: t = v*.95+abs(u-.5)*.35*v+nz*.45; t = np.floor(t*8)/8*.5+t*.5
        A[y:y+h, x:x+w] = ramp(t, C)
    for i in range(4): x, y, w, h = GLOW[f'window{i}']; A[y:y+h, x:x+w] = indoors(i)
    x, y, w, h = GLOW['lamp']; v, u = np.mgrid[0:h, 0:w].astype(np.float32); A[y:y+h, x:x+w] = ramp(np.hypot(u/w-.5, v/h-.5)*1.35, ('fff0c4', 'ffdc98', 'f2b765', 'd99a52'))
    x, y, w, h = GLOW['ember']; v, u = np.mgrid[0:h, 0:w].astype(np.float32); A[y:y+h, x:x+w] = ramp(v[::-1]/h*.9, ('ff9a48', 'd8501e', '8c2614', '3a1a18'))
    return Image.fromarray(np.uint8(np.clip(A, 0, 255)))
if __name__ == '__main__':
    o = sys.argv[1]; leaves().save(o+'/T_Env_Leaves.png'); glow().save(o+'/T_Env_Glow.png')
