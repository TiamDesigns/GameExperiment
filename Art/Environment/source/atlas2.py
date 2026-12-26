"""Paints T_Env_Leaves2.png, the second leaf texture, for the wild plants of every region: conifers, birch, jungle leaves, meadow, moss.
Neutral in color like the first one. Run: python3 atlas2.py OUTDIR"""
import sys, math, random
from PIL import Image, ImageDraw
from atlas import SS, bez, leaf, canvas, fan, carpet, bleed
# Crown leaves fill the top half. The solid cover sits where it does in the first texture, and grass, fronds and ground patches fill the rest,
# because the art deco and low-poly styles tell them apart by their place.
CELLS2 = {'spruce_a': (0, 0, 512, 512), 'spruce_b': (512, 0, 512, 512), 'birch': (1024, 0, 512, 512), 'broad': (1536, 0, 512, 512), 'heath': (0, 512, 512, 512), 'birch_b': (512, 512, 512, 512), 'broad_b': (1024, 512, 512, 512), 'heath_b': (1536, 512, 512, 512),
          'banana': (0, 1024, 128, 1024), 'vine': (128, 1024, 128, 1024), 'meadow': (256, 1024, 512, 512), 'seed': (768, 1024, 512, 512), 'lupin': (256, 1536, 256, 512), 'cotton': (512, 1536, 256, 512),
          'litter': (768, 1536, 256, 256), 'mosspad': (1024, 1536, 256, 256), 'lichen': (768, 1792, 256, 256), 'ear': (1024, 1792, 256, 256), 'carpet2': (1280, 1024, 768, 768), 'daisy': (1280, 1792, 256, 256), 'pad': (1536, 1792, 256, 256), 'clover': (1792, 1792, 256, 256)}
def grey(v): v = max(0, min(1, v)); return (int(255*min(1, v*1.02+.012)), int(255*v), int(255*max(0, v*.90+.03)), 255)
def spruce(sd):
    """A conifer branch seen from above: side twigs of needles that shorten to a point."""
    r = random.Random(sd); im, d = canvas(512, 512); n = 10
    for i in range(n):
        t = i/n; y = 496-420*t
        for s in (-1, 1):
            L = 232*min(1, .62+1.6*t)*(1-t*.80)*r.uniform(.84, 1.10); a = s*(1.05-.40*t)+r.uniform(-.06, .06); x0, y0 = 256, y
            for q in range(int(L/15), -1, -1):                 # Needles along each twig, tip first, so the inner ones lie on top.
                f = q*15/L; x, yy = x0+math.sin(a)*q*15, y0-math.cos(a)*q*15+f*f*26
                for e in (-1, 1): leaf(d, (x*SS, yy*SS), a+e*(.62-.25*f)+r.uniform(-.08, .08), 44*(1-.55*f)*SS, 14*SS, (.56+.36*f+.08*t)*r.uniform(.92, 1.08), r, .4, 0, 1, False)
            leaf(d, (x0*SS, y0*SS), a, L*1.02*SS, 20*SS, .66+.25*t, r, .3, s*.12, 1, False)
    for i in range(12): t = i/12; leaf(d, (256*SS, (500-440*t)*SS), r.uniform(-.25, .25), 74*SS, 20*SS, .68+.28*t, r, .4, 0, 1, False)
    return im
def spray(sd, n, size, wide, belly=.55, stem=True, W=512, H=512):
    """Small leaves on forked twigs, with gaps between them."""
    r = random.Random(sd); im, d = canvas(W, H); P = []
    for a0 in (-.95, -.5, -.05, .42, .9):
        L = W*.80*r.uniform(.88, 1.05)*(1-.22*abs(a0)); x, y, a = W/2, H*.97, a0; Q = [(x, y)]
        for i in range(8): x += math.sin(a)*L/8; y -= math.cos(a)*L/8; a += r.uniform(-.12, .12)-a0*.05; Q.append((x, y)); P += [(x, y, a+s*r.uniform(.6, 1.1), i/8) for s in (-1, 1) if i > 0]+([(x, y, a, 1.)] if i == 7 else [])
        if stem: d.line([(p*SS, q*SS) for p, q in Q], fill=grey(.38), width=5*SS)
    P.sort(key=lambda p: p[1]); r2 = r.random
    for x, y, a, t in P[:n]: leaf(d, (x*SS, y*SS), a, size*r.uniform(.8, 1.15)*SS, size*wide*SS, (.60+.36*t)*r.uniform(.9, 1.08), r, belly, r.uniform(-.3, .3))
    return im
def seed(sd):
    r = random.Random(sd); im = fan(sd, 11, 380, 17, .60, .30, 2, .7); d = ImageDraw.Draw(im)
    for a0 in (-.42, -.20, .02, .21, .40):
        x, y, a = 256, 495, a0*.55; L = 470*r.uniform(.86, 1.0)*(1-.18*abs(a0)); Q = []
        for i in range(24): x += math.sin(a)*L/24; y -= math.cos(a)*L/24; a += a0*.040; Q.append((x, y, a))
        d.line([(p[0]*SS, p[1]*SS) for p in Q], fill=grey(.72), width=5*SS)
        for i in range(23, 13, -1):
            for s in (-1, 1): p = Q[i]; k = math.sin(math.pi*(.18+.74*(i-13)/10)); leaf(d, (p[0]*SS, p[1]*SS), p[2]+s*.42, 38*k*SS+6*SS, 11*SS, (.86 if s < 0 else 1.0)*r.uniform(.93, 1.05), r, .5, 0, 1, False)
    return im
def spike(sd, kind):
    """A flower stalk: lupin bells or white cotton tufts."""
    r = random.Random(sd); im, d = canvas(256, 512)
    if kind == 'lupin':
        for x, a in ((128, 0.), (78, -.16), (182, .15)):
            top = 40 if a == 0 else 130; d.line([(128*SS, 505*SS), (x*SS, top*SS)], fill=grey(.40), width=5*SS)
            for i in range(11, -1, -1):
                t = i/11; y = 330-(330-top)*t if a == 0 else 370-(370-top)*t; w = 34*(1-.62*t); xx = 128+(x-128)*((505-y)/(505-top))
                for s in (-1, 0, 1): leaf(d, ((xx+s*w*.35)*SS, (y+9)*SS), s*1.0+math.pi*.0, w*1.15*SS, w*.95*SS, (.70+.28*t+(.06 if s < 0 else -.05 if s > 0 else 0))*r.uniform(.94, 1.05), r, .6, 0, 1, False)
        for s in (-1, 1):
            for k in range(3): leaf(d, (128*SS, 480*SS), s*(.55+.42*k), 120*SS, 26*SS, .40+.05*k, r, .5, s*.3)
    else:
        for x, y in ((128, 60), (66, 130), (196, 110), (104, 200), (176, 215)):
            d.line([(128*SS, 505*SS), ((128+x)/2*SS, 300*SS), (x*SS, y*SS)], fill=grey(.46), width=4*SS)
            for i in range(26): a = r.uniform(0, 6.28); leaf(d, (x*SS, (y+6)*SS), a, r.uniform(24, 40)*SS, 12*SS, .90+.1*math.cos(a), r, .55, 0, 1, False)
    return im
def daisy():
    im, d = canvas(256, 256); r = random.Random(4)
    for ring, (n, L, w, t) in enumerate(((11, 118, 50, .86), (9, 96, 46, .98))):
        for i in range(n): leaf(d, (128*SS, 128*SS), 6.283*i/n+ring*.3, L*r.uniform(.92, 1.04)*SS, w*SS, t*r.uniform(.94, 1.04), r, .62)
    d.ellipse([(128-25)*SS, (128-25)*SS, (128+25)*SS, (128+25)*SS], fill=(228, 150, 40, 255)); d.ellipse([(128-22)*SS, (128-23)*SS, (128+13)*SS, (128+11)*SS], fill=(255, 196, 76, 255)); return im
def pad():
    im, d = canvas(256, 256); P = [(128, 128)]+[(128+120*math.sin(a), 128-120*math.cos(a)) for a in [.24+i*(6.283-.48)/40 for i in range(41)]]
    d.polygon([(x*SS, y*SS) for x, y in P], fill=grey(.74)); d.polygon([(128+(x-128)*.93*SS/SS and (128+(x-128)*.93)*SS, (128+(y-128)*.93)*SS) for x, y in P], fill=grey(.88))
    for i in range(1, 11): a = .24+i*(6.283-.48)/11; d.line([(128*SS, 128*SS), ((128+100*math.sin(a))*SS, (128-100*math.cos(a))*SS)], fill=grey(.74), width=4*SS)
    return im
def clover():
    im, d = canvas(256, 256); r = random.Random(8)
    for x, y, s in ((128, 128, 1.1), (60, 66, .82), (196, 70, .9), (62, 190, .9), (192, 192, .8), (128, 36, .6), (128, 222, .6)):
        a0 = r.uniform(0, 2)
        for k in range(3): leaf(d, (x*SS, y*SS), a0+k*2.094, 50*s*SS, 46*s*SS, (.78+.08*k)*r.uniform(.9, 1.08), r, .66)
    return im
def banana(sd):
    """One long paddle leaf with splits in its edge."""
    r = random.Random(sd); im, d = canvas(256, 1024); n = 26
    for i in range(n):
        t = i/n; y = 985-890*t; w = 118*(math.sin(math.pi*(.10+.84*t))**.62)
        for s in (-1, 1): leaf(d, (128*SS, y*SS), s*(1.18-.55*t), w*1.12*SS*r.uniform(.93, 1.03), 62*SS, (.90 if s < 0 else .72)*(.80+.24*t)*r.uniform(.95, 1.05), r, .52, -s*.22, 1, False)
    leaf(d, (128*SS, 130*SS), 0, 110*SS, 56*SS, .95, r, .4, 0, 1, False); d.line([(128*SS, 1015*SS), (128*SS, 60*SS)], fill=grey(1.), width=11*SS); d.line([(132*SS, 1015*SS), (131*SS, 80*SS)], fill=grey(.66), width=4*SS); return im
def vine(sd):
    """A liana that hangs from the top of its cell with leaves on both sides."""
    r = random.Random(sd); im, d = canvas(256, 1024); C = [(128+22*math.sin(y/95), y) for y in range(0, 960, 12)]
    for off, v in ((0, .34), (9, .46)): d.line([((x+off)*SS, y*SS) for x, y in C], fill=grey(v), width=9*SS)
    for i in range(24, -1, -1):
        y = 24+i*37; x = 128+22*math.sin(y/95); s = -1 if i % 2 else 1; k = 1-.45*(i/24)**2; leaf(d, (x*SS, y*SS), math.pi-s*r.uniform(.75, 1.15), 112*k*SS, 74*k*SS, (.66+.30*i/24)*r.uniform(.9, 1.08), r, .60, s*.35)
    return im
def ear():
    """A heart-shaped jungle leaf with pale veins, foot at the bottom."""
    im, d = canvas(512, 512); P = [(256, 420)]+bez((256, 420), (150, 545), (40, 400), 12)+bez((40, 400), (10, 180), (256, 14), 16); Q = [(512-x, y) for x, y in P]
    for E, v in ((P, .92), (Q, .74)): d.polygon([(x*SS, y*SS) for x, y in E], fill=grey(v))
    for E, v, s in ((P, .80, -1), (Q, .64, 1)):
        for k in range(6):
            y = 400-62*k; e = (256+s*(196-24*k), y-78+6*k); d.polygon([(256*SS, (y+16)*SS), (e[0]*SS, e[1]*SS), (256*SS, (y-10)*SS)], fill=grey(v)); d.line([(256*SS, y*SS), (e[0]*SS, e[1]*SS)], fill=grey(1. if s < 0 else .86), width=6*SS)
    d.line([(256*SS, 505*SS), (256*SS, 30*SS)], fill=grey(1.), width=12*SS); return im
def scatter(sd, n, size, wide, W=512, tones=(.5, 1.), belly=.5, rag=.94):
    """Seen from straight above: leaves lying on the ground, thinning out to a ragged edge."""
    r = random.Random(sd); im, d = canvas(W, W); P = []
    for i in range(n): a = r.uniform(0, 6.283); q = math.sqrt((i+.5)/n)*rag*(1+.12*math.sin(3*a+sd)+.08*math.sin(5*a)); P.append((q, a))
    for q, a in sorted(P, reverse=True):
        x, y = W/2+math.cos(a)*q*(W/2-size*.62), W/2+math.sin(a)*q*(W/2-size*.62); leaf(d, (x*SS, y*SS), r.uniform(0, 6.283), size*r.uniform(.7, 1.1)*SS, size*wide*SS, r.uniform(*tones), r, belly, r.uniform(-.4, .4))
    return im
def cushion(sd, W=512, n=420, s0=34, holes=0):
    """Moss or lichen from above: round tufts, small and dark at the rim, large and pale in the middle."""
    r = random.Random(sd); im, d = canvas(W, W); P = []
    for i in range(n): a = r.uniform(0, 6.283); q = math.sqrt(r.random()); P.append((q, a))
    for q, a in sorted(P, reverse=True):
        R_ = (W/2-s0*1.25)*(1+.10*math.sin(3*a+sd)+.07*math.sin(7*a)); x, y = W/2+math.cos(a)*q*R_, W/2+math.sin(a)*q*R_; s = s0*(1.15-.45*q)*r.uniform(.7, 1.15); v = .56+.34*(1-q)+r.uniform(-.09, .09)
        for k, (f, m) in enumerate(((1., .72), (.84, 1.), (.45, 1.14))): d.ellipse([(x-s*f-k*s*.10)*SS, (y-s*f-k*s*.14)*SS, (x+s*f-k*s*.10)*SS, (y+s*f-k*s*.14)*SS], fill=grey(v*m))
    return im
def coral(sd):
    r = random.Random(sd); im, d = canvas(512, 512)
    def grow(x, y, a, L, w, k, t):
        x2, y2 = x+math.sin(a)*L, y-math.cos(a)*L; d.line([(x*SS, y*SS), (x2*SS, y2*SS)], fill=grey(t), width=int(w*SS)); d.ellipse([(x2-w/2)*SS, (y2-w/2)*SS, (x2+w/2)*SS, (y2+w/2)*SS], fill=grey(t+.05))
        if k: grow(x2, y2, a-r.uniform(.3, .7), L*.78, w*.80, k-1, t+.08); grow(x2, y2, a+r.uniform(.3, .7), L*.78, w*.80, k-1, t+.08)
    for row in range(3):
        for i in range(7-row): a = (-1+2*(i+.5)/(7-row))*(1.15-.1*row); grow(256+a*46, 500-row*6, a*.9, 118-16*row, 19, 4, .50+.13*row)
    return im
def leaves2():
    A = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); g = lambda n: 0 if n == 'carpet2' else 10       # An empty rim, so no cell shows a sliver of its neighbor.
    put = lambda n, im: A.paste(im.resize((CELLS2[n][2]-2*g(n), CELLS2[n][3]-g(n)-(0 if n in ('meadow', 'seed') else g(n))), Image.LANCZOS), (CELLS2[n][0]+g(n), CELLS2[n][1]+g(n)))
    put('spruce_a', spruce(1)); put('spruce_b', spruce(2)); put('birch', spray(3, 90, 88, .66)); put('broad', fan(4, 6, 470, 170, 1.15, .50, 3, .7))
    put('meadow', fan(5, 17, 490, 25, .60, .30, 3, .8)); put('seed', seed(6)); put('lupin', spike(7, 'lupin')); put('cotton', spike(8, 'cotton')); put('daisy', daisy()); put('pad', pad()); put('clover', clover())
    put('banana', banana(9)); put('vine', vine(10)); put('ear', ear()); put('litter', scatter(11, 130, 84, .55)); put('mosspad', cushion(12)); put('carpet2', carpet(13, 768, L=88, w=28, n=1300)); put('heath', spray(14, 90, 56, .45, .5)); put('lichen', coral(15)); put('birch_b', spray(23, 90, 88, .66)); put('broad_b', fan(24, 7, 460, 150, 1.05, .46, 3, .6)); put('heath_b', spray(34, 90, 58, .48))
    return bleed(A)
if __name__ == '__main__': leaves2().save(sys.argv[1]+'/T_Env_Leaves2.png')
