"""Rocks, trees and plants. Each function returns a Kit, or (Kit, wobble in metres)."""
import math, random
import numpy as np
from mathutils import Vector, noise
from nt_kit import *
from nt_kit import _ico
ALL = {}
def asset(name, tex=1024):
    def w(f): ALL[name] = (f, tex); return f
    return w
def sit(P, F, sink=.12):
    """Rests a stone on the ground with its base slightly buried and cut flat."""
    P = np.array(P); h = np.ptp(P[:, 2]); P[:, 2] -= P[:, 2].min()+h*sink; P[:, 2] = np.maximum(P[:, 2], -.12); return P, F
def mv(rk, x=0, y=0, z=0, a=0):
    P, F = rk; a = math.radians(a); P = np.array(P); c, s = math.cos(a), math.sin(a)
    return np.stack([P[:, 0]*c-P[:, 1]*s+x, P[:, 0]*s+P[:, 1]*c+y, P[:, 2]+z], -1), F
def stone(k, r, seed, paint, faces, sq=(1, 1, .8), pos=(0, 0, 0), rot=0, steps=0, cuts=16, **kw):
    P, F = mv(sit(*rock(r, seed, cuts, squash=sq, steps=steps, **kw)), *pos, rot); k.organic(([tuple(p) for p in P], F), faces, paint, voxel=r*.05)

@asset('Rock_Boulder_A')
def f():
    k = Kit(1); stone(k, 1.3, 3, 'sandstone', 900, (1.15, .9, .85)); return k
@asset('Rock_Boulder_B')
def f():
    k = Kit(2); stone(k, 1.0, 8, 'greyrock', 800, (.85, .8, 1.35), cuts=20); return k
@asset('Rock_Cluster')
def f():
    k = Kit(3)
    for r, sd, x, y, a in ((1.1, 4, 0, .2, 0), (.7, 5, 1.35, -.35, 40), (.55, 6, -1.15, -.55, 80), (.3, 7, .55, -1.1, 10), (.2, 9, -.4, -1.25, 0), (.24, 10, 1.9, -1.1, 0)): stone(k, r, sd, 'sandstone', int(300+500*r), (1, .9, .95), (x, y, 0), a)
    return k
@asset('Rock_SlabStack')
def f():
    k = Kit(4); z = 0
    for i, (r, h) in enumerate(((1.7, .5), (1.35, .42), (1.5, .36), (1.0, .4), (.75, .3))):
        P, F = rock(1, 20+i, 14, rough=.08, squash=(r, r*.8, h*.75)); P[:, 2] -= P[:, 2].min(); hh = P[:, 2].max()
        k.organic(([tuple(p) for p in mv((P, F), math.sin(i*2)*.2, math.cos(i*3)*.15, max(-.05, z-.13), i*50)[0]], F), 480, 'sandstone2' if i % 2 else 'sandstone', voxel=.06); z += hh-.10
    return k
@asset('Rock_Butte', 2048)
def f():
    k = Kit(5); parts = [mv(rock(1, 130, 16, rough=.05, squash=(3.6, 2.9, 4.6), boxy=.5, cut=(.8, 1.1)), 0, .2, 5.0), mv(rock(1, 131, 14, rough=.05, squash=(2.0, 1.8, 3.6), boxy=.5, cut=(.8, 1.1)), -3.2, -.6, 3.0)]
    for i in range(9): a = i*.7; parts.append(mv(rock(1, 140+i, 14, rough=.05, squash=(1.9, 1.7, 1.9+.7*(i % 3)), boxy=.6, cut=(.7, 1.05)), 3.6*math.cos(a)-.4, 2.9*math.sin(a), 1.0, i*37))
    def d(p):
        q = p.copy(); w = 1+.035*math.copysign(1, math.sin(p.z*2.6))+.02*math.copysign(1, math.sin(p.z*5.3+1)); q.x *= w; q.y *= w; return q
    V, F = merge(parts); k.organic((V, F), 2800, 'sandstone', voxel=.15, deform=d)
    for i, (x, y, r) in enumerate(((5.2, -3.2, 1.2), (-4.6, -4.2, .9), (1.5, -5.6, .7))): stone(k, r, 31+i, 'sandstone', 400, pos=(x, y, 0))
    return k
@asset('Rock_Arch', 2048)
def f():
    k = Kit(6); s = Kit(6); pts = [(-3.6, 0, -.6), (-3.3, .1, 1.6), (-2.5, .15, 3.6), (-.7, 0, 4.9), (1.3, -.1, 4.8), (2.8, 0, 3.4), (3.3, .1, 1.5), (3.8, 0, -.6)]; rs = [1.55, 1.05, 1.0, .72, .75, 1.05, 1.25, 1.8]
    s.tube(pts, rs, 14)
    def d(p):
        n = noise.noise_vector(p*.55)*.55+noise.noise_vector(p*1.4)*.16; q = p+n; q.x += .13*math.copysign(1, math.sin(p.z*4.6+p.x*.5)); return q
    k.organic(s, 2400, 'sandstone2', voxel=.13, deform=d); stone(k, .8, 41, 'sandstone', 400, pos=(-1.4, -1.9, 0)); stone(k, .45, 42, 'sandstone', 260, pos=(4.6, -2, 0)); return k
@asset('Rock_KarstSpire', 2048)
def f():
    k = Kit(7)
    for x, y, r, h, sd in ((0, 0, 1.5, 9.5, 1), (2.1, .7, 1.05, 6.2, 2), (-1.9, .5, .95, 4.6, 3), (.9, -1.5, .75, 2.8, 4)):
        s = Kit(sd); n = 9; s.tube([(x+.35*math.sin(i*1.1+sd), y+.25*math.cos(i*1.4+sd), h*i/n-.3) for i in range(n+1)], [r*(1.12-.62*(i/n)**1.6)*(1.0 if i < n else .45) for i in range(n+1)], 14)
        def d(p, sd=sd):
            q = p.copy(); w = Vector((p.x*1.1, p.y*1.1, p.z*.28+sd)); q += noise.noise_vector(w)*.55; q += noise.noise_vector(p*1.6)*.12; return q
        k.organic(s, int(260*h/1.6), 'karst', voxel=.12, deform=d)
        k.leaves((x+.1, y, h-.05), (r*.85, r*.8, r*.42), 'pine', 90, .5, flat_bottom=.5)
        k.leaves((x-r*.75, y-.35, h*.52), (r*.45, r*.4, r*.26), 'pine', 45, .4)
    return k
@asset('Rock_CliffWall', 2048)
def f():
    k = Kit(8); parts = []
    for i in range(7):
        x = -4.5+i*1.5; h = 5+1.3*math.sin(i*2.1)+.5*(i % 2); P, F = rock(1, 60+i, 14, rough=.05, squash=(1.3, 1.35, h*.55), boxy=.5, cut=(.72, 1.05)); parts.append(mv((P, F), x, .35*math.sin(i*1.7), h*.42))
    V, F = merge(parts)
    def d(p):
        q = p.copy(); q.x += .04*math.copysign(1, math.sin(p.z*3.3)); q.y += .10*math.copysign(1, math.sin(p.z*3.3+p.x*.6)); q.y = min(q.y, .9); return q
    k.organic((V, F), 3200, 'sandstone', voxel=.13, deform=d); return k
@asset('Rock_CoalSeam')
def f():
    k = Kit(9); stone(k, 1.5, 71, 'greyrock', 900, (1.2, .8, .9), (0, .4, 0))
    for i in range(16):
        a = k.u(-2.9, -.2); r = k.u(.75, 1.75); P, F = rock(k.u(.16, .42), 80+i, 12, cut=(.55, .8), detail=3); z = max(0, 1.15-r*.62); k.organic(([tuple(p) for p in mv((P, F), r*math.cos(a), r*.75*math.sin(a)+.1, z+.12)[0]], F), 110, 'coal', voxel=.04)
    for i in range(7): k.lathe([(.02, 0), (.07, .1), (.01, .22)], 4, 'glowfire', (k.u(-1, 1), k.u(-1.1, -.7), k.u(.25, .7)), (k.u(20, 80), k.u(-40, 40), 0))
    return k
@asset('Rock_RuneStone')
def f():
    k = Kit(10); P, F = rock(1, 91, 12, rough=.07, squash=(.62, .34, 1.75), cut=(.75, .95)); k.organic(([tuple(p) for p in sit(P, F, .06)[0]], F), 800, 'greyrock', voxel=.05)
    stone(k, .4, 92, 'greyrock', 240, pos=(.75, -.25, 0)); stone(k, .3, 93, 'greyrock', 200, pos=(-.7, -.3, 0))
    k.front(0, 1.5)
    with k.at(T(0, k.front(0, 1.5)-.02, 1.55)@R(-2, 0, 0)):
        
        for a, b in [((x0*q, 0, z0*q+o), (x1*q, 0, z1*q+o)) for q, o in ((.3, .1), (.14, .1)) for x0, z0, x1, z1 in ((-1, 0, 0, 1.3), (0, 1.3, 1, 0), (1, 0, 0, -1.3), (0, -1.3, -1, 0))]+[((-.2, 0, -.55), (0, 0, -.75)), ((.2, 0, -.55), (0, 0, -.75)), ((-.2, 0, .75), (0, 0, .95)), ((.2, 0, .75), (0, 0, .95))]: k.beam(a, b, .07, .06, 'glowteal', b=.005)
    k.leaves((-.25, -.4, .06), (.35, .18, .1), 'leafdry', 40, .14); return k
@asset('Rock_Crystals')
def f():
    k = Kit(11); stone(k, .9, 95, 'greyrock', 600, (1.3, 1, .5))
    for i, (x, y, h, r, ax, ay) in enumerate(((0, 0, 2.3, .3, 4, 5), (.5, .05, 1.6, .24, 0, 24), (-.45, .05, 1.8, .25, 5, -20), (.15, -.45, 1.2, .2, 26, 6), (-.35, -.45, .8, .15, 32, -22), (.85, -.2, .8, .15, 14, 42), (-.9, -.05, .85, .16, 8, -44))):
        k.lathe([(r*.75, 0), (r, h*.72), (.01, h)], 6, 'glowteal' if i in (1, 4) else 'crystal', (x, y, .15), (ax, ay, i*23), caps=False)
    return k

# --- trees ------------------------------------------------------------------
def limb(s, p, d, L, r, seg=5, bend=.4, up=.15, tip=.35):
    """Adds a crooked branch to kit s and returns its points."""
    p, d = Vector(p), Vector(d).normalized(); P = [p]
    for i in range(seg): d = (d+Vector((s.u(-bend, bend), s.u(-bend, bend), s.u(-bend, bend)*.5+up))).normalized(); p = p+d*L/seg; P.append(p)
    s.tube(P, [r*(1-(1-tip)*i/seg) for i in range(seg+1)], 8); return P
def roots(s, r, n=5, L=.9):
    for i in range(n): a = 2*math.pi*i/n+s.u(-.3, .3); s.tube([(0, 0, r*1.5), (math.cos(a)*r*1.1, math.sin(a)*r*1.1, r*.55), (math.cos(a)*(r+L*.6), math.sin(a)*(r+L*.6), .12), (math.cos(a)*(r+L), math.sin(a)*(r+L), -.12)], [r*.55, r*.46, r*.32, r*.12], 7)
def ground(p): return p
def twist(amp=.06, f=5):
    def d(p): a = math.atan2(p.y, p.x); q = p*1; w = 1+amp*math.sin(f*a+p.z*2.2)*min(1, 2/(1+p.z)); q.x *= w; q.y *= w; return q
    return d

@asset('Tree_CloudPine')
def f():
    k = Kit(12); s = Kit(12); T0 = [(0, 0, -.1), (.15, 0, .8), (.65, .05, 1.7), (.5, 0, 2.7), (-.2, 0, 3.6), (-.35, 0, 4.5), (.1, 0, 5.2)]
    s.tube(T0, [.42, .36, .31, .26, .2, .15, .08], 10); roots(s, .36); B = [((.62, .05, 1.8), (1.9, -.3, 2.35), 1.0), ((.35, 0, 2.9), (-1.7, .1, 3.15), 1.05), ((-.2, 0, 3.6), (1.35, .3, 4.0), .85), ((-.3, 0, 4.3), (-1.45, -.35, 4.75), .7)]
    for a, b, r in B: m = (Vector(a)+Vector(b))/2+Vector((0, 0, -.15)); s.tube([a, m, b], [.15, .11, .05], 7)
    k.organic(s, 1100, 'bark', voxel=.06, deform=twist())
    for a, b, r in B+[(0, (.1, 0, 5.35), .85)]:
        b = Vector(b); k.leaves(b+Vector((0, 0, .15)), (r, r*.85, r*.36), 'pine', 170, .30, flat_bottom=.55, wide=.34); k.leaves(b+Vector((r*.45, -.25, -.02)), (r*.55, r*.5, r*.24), 'pine', 60, .26, flat_bottom=.5, wide=.34)
    return k
@asset('Tree_Juniper')
def f():
    k = Kit(13); s = Kit(4); s.tube([(0, 0, -.1), (.2, 0, .7), (-.15, .1, 1.4), (.25, 0, 2.1), (.75, 0, 2.7)], [.5, .4, .34, .26, .14], 10); s.tube([(-.1, .1, 1.3), (-.7, 0, 1.9), (-1.05, .1, 2.6)], [.24, .17, .08], 8); s.tube([(.2, 0, 2), (.1, -.5, 2.6), (-.1, -.7, 3.1)], [.18, .12, .06], 7); s.tube([(.2, 0, .8), (1.0, -.2, 1.2), (1.5, -.1, 1.05), (1.75, -.1, 1.5)], [.17, .11, .07, .02], 7); roots(s, .42, 6)
    k.organic(s, 1100, 'barkpale', voxel=.06, deform=twist(.10, 4))
    for c, r in (((.9, 0, 2.95), .85), ((-1.15, .1, 2.8), .72), ((-.1, -.6, 3.35), .7), ((.35, .5, 3.4), .75)): k.leaves(c, (r, r*.9, r*.62), 'sage', 150, .28, lump=.22, wide=.4)
    return k
@asset('Tree_DatePalm')
def f():
    k = Kit(14); n = 13; top = Vector((.55, 0, 6))
    for i in range(n):
        t = i/n; x = .55*t**1.7; k.lathe([(.25-.07*t, 0), (.34-.08*t, .36), (.26-.07*t, .47)], 9, 'bark', (x, 0, t*6-.02), (0, 3+6*t, i*17))
    k.lathe([(.2, 0), (.34, .25), (.12, .6)], 9, 'barkblack', (.52, 0, 5.75))
    def frond(a, el, L, bend):
        d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); p = top.copy(); seg = 6; P = [p.copy()]; D = []
        for i in range(seg): D.append(d.copy()); p = p+d*L/seg; P.append(p.copy()); d = (d+Vector((0, 0, -bend/seg*(.6+i/seg*1.3)))).normalized()
        k.tube(P, [.075*(1-i/seg*.7) for i in range(seg+1)], 4, 'bamboo'); k.L.frond(tuple(top), D[0], L*1.08, 1.35, 'palm', 'palm', bend, 7, .2, .95, .45)
    for i in range(13): frond(i*2.399, 1.0-.075*i+(.1 if i % 2 else 0), 2.9, 1.5)
    for a in (.5, 2.4, 4.2):
        for j in range(9): k.lathe([(.02, -.09), (.075, 0), (.02, .09)], 5, 'maple', (top.x+math.cos(a)*(.34+k.u(-.1, .1)), math.sin(a)*(.34+k.u(-.1, .1)), 5.75-j*.05+k.u(-.05, .05)))
    return k
@asset('Tree_Acacia')
def f():
    k = Kit(15); s = Kit(15); s.tube([(0, 0, -.1), (.1, 0, 1), (-.05, 0, 1.9)], [.33, .25, .22], 9); roots(s, .28, 5, .6); C = [(-1.9, .2, 3.9, 1.35), (1.8, -.2, 4.15, 1.45), (.1, .9, 4.6, 1.4), (-.2, -.9, 4.0, 1.15)]
    for x, y, z, r in C: s.tube([(-.03, 0, 1.7), (x*.35, y*.35, 2.6), (x*.85, y*.85, z-.25)], [.19, .13, .07], 7); s.tube([(x*.4, y*.4, 2.7), (x*.4+.5, y*.4, 3.4), (x*.5+.8, y*.5, z-.2)], [.09, .07, .04], 6)
    k.organic(s, 1000, 'bark', voxel=.055, deform=ground)
    for x, y, z, r in C: k.leaves((x, y, z), (r, r*.9, r*.27), 'leafdry', 210, .27, flat_bottom=.7, wide=.42)
    return k
@asset('Tree_Baobab')
def f():
    k = Kit(16); s = Kit(16); s.tube([(0, 0, -.2), (0, 0, .7), (.05, 0, 2), (0, 0, 3.4), (0, 0, 4.3)], [1.55, 1.35, 1.4, 1.1, .75], 16); roots(s, 1.1, 8, 1.1); E = []
    for i in range(8):
        a = i*math.pi/4+s.u(-.2, .2); P = limb(s, (math.cos(a)*.45, math.sin(a)*.45, 3.9), (math.cos(a), math.sin(a), .75), 2.2+s.u(-.3, .4), .36, 5, .35, .12, .2); E.append(P[-1])
        E.append(limb(s, P[2], (math.cos(a+.8), math.sin(a+.8), .7), 1.2, .15, 4, .4, .1, .3)[-1])
    k.organic(s, 2200, 'barkpale', voxel=.09, deform=twist(.06, 9))
    for x, y, z, r in ((0, 0, 5.75, 1.15), (.8, -.7, 5.5, .8), (-.8, .6, 5.6, .85)): k.leaves((x, y, z), (r, r, r*.42), 'leaf', flat_bottom=.5)
    for i, p in enumerate(E): k.leaves(p+Vector((0, 0, .12)), (.72 if i % 2 == 0 else .5,)*2+(.3,), 'leaf', 70, .27, flat_bottom=.4)
    return k
@asset('Tree_Dead')
def f():
    k = Kit(17); s = Kit(23); s.tube([(0, 0, -.1), (-.15, 0, .9), (.2, .05, 1.8), (.05, 0, 2.7)], [.42, .33, .27, .2], 10); roots(s, .34, 6, 1.0)
    for i in range(6):
        a = i*1.9; P = limb(s, (.1, 0, 1.6+i*.22), (math.cos(a), math.sin(a)*.8, .5), 2.0-i*.1, .16, 6, .6, .14, .12); limb(s, P[3], (math.cos(a+1), math.sin(a+1), .6), 1.0, .08, 4, .6, .15, .15); limb(s, P[4], (math.cos(a-1), math.sin(a-1), .9), .7, .06, 4, .5, .15, .2)
    k.organic(s, 1900, 'barkblack', voxel=.045, deform=twist(.1, 4))
    for z, x in ((1.75, .3), (1.05, -.05)): k.lathe([(.05, 0), (.10, .03), (.05, .05)], 7, 'glowviolet', (x, -.32, z), (90, 0, 0))
    return k
@asset('Tree_Cypress')
def f():
    k = Kit(18); k.cyl(.17, .9, (0, 0, -.02), 'bark', 8, .13)
    for z, r, h in ((1.3, .62, .85), (2.4, .74, 1.15), (3.8, .62, 1.2), (5.1, .42, 1.1), (6.2, .2, .75)): k.leaves((.05*math.sin(z*2), 0, z), (r, r, h), 'cypress', int(190*r+60), .34, droop=-1.1, wide=.36, lump=.16)
    return k
def round_tree(sd, trunk, leaf, bark, tex_leaf=.28, wide=.55, C=None, faces=1200):
    k = Kit(sd); s = Kit(sd); s.tube(trunk[0], trunk[1], 10); roots(s, trunk[1][1], 6)
    top = Vector(trunk[0][-2])
    for x, y, z, r in C: c = Vector((x, y, z)); s.tube([top, (top+c)/2+Vector((0, 0, -.2)), c], [trunk[1][-2]*.8, trunk[1][-2]*.5, .05], 7)
    k.organic(s, faces, bark, voxel=.06+.001*(sd % 4), deform=twist())
    for x, y, z, r in C: k.leaves((x, y, z), (r, r*.95, r*.72), leaf, int(150*r+50), tex_leaf, wide=wide, lump=.2, flat_bottom=.25)
    return k
@asset('Tree_Blossom')
def f():
    k = round_tree(19, ([(0, 0, -.1), (.2, 0, .8), (-.15, 0, 1.7), (.1, 0, 2.4), (.2, 0, 2.9)], [.36, .28, .23, .19, .12]), 'blossom', 'barkblack', .24, .8, [(1.35, -.2, 3.1, .95), (-1.3, .1, 3.0, .9), (.1, .5, 3.9, 1.1), (-.3, -.85, 3.3, .8), (.9, .9, 3.4, .8), (2.1, -.1, 2.55, .5)])
    return k
@asset('Tree_Oak')
def f(): return round_tree(20, ([(0, 0, -.1), (.1, 0, .9), (0, 0, 1.8), (0, 0, 2.5), (0, 0, 2.9)], [.62, .48, .43, .36, .2]), 'leaf', 'bark', .34, .6, [(1.7, 0, 3.6, 1.25), (-1.65, -.1, 3.4, 1.2), (0, .8, 4.6, 1.5), (.2, -1.2, 3.6, 1.1), (-.9, 1.1, 3.9, 1.1), (1.0, .9, 4.4, 1.1)], 1300)
@asset('Tree_Maple')
def f(): return round_tree(21, ([(0, 0, -.1), (-.15, 0, 1), (.1, 0, 2), (0, 0, 2.8), (0, 0, 3.2)], [.34, .26, .22, .18, .1]), 'maple', 'bark', .27, .9, [(1.2, 0, 3.3, .95), (-1.2, .1, 3.7, 1.0), (.1, .3, 4.7, 1.15), (0, -.9, 3.6, .85), (.7, .7, 4.0, .85)])
@asset('Tree_GlowMushroom')
def f():
    k = Kit(22)
    for x, y, h, r, tl in ((0, 0, 4.2, 1.75, 4), (1.5, -.6, 2.3, .95, -8), (-1.25, -.5, 1.6, .75, 10), (.6, -1.35, .8, .38, 0)):
        with k.at(T(x, y, 0)@R(0, tl*.5, 0)):
            q = r*.2; s = Kit(3); s.tube([(0, 0, -.1), (.08*h*.3, 0, h*.35), (-.03*h, 0, h*.7), (0, 0, h)], [q*1.7, q*1.05, q*.85, q*1.1], 10); k.organic(s, 260, 'mushstem', voxel=max(.03, q*.22), deform=ground)
            k.lathe([(q*.9, h-.05*r), (r*.82, h-.10*r), (r, h-.16*r), (r*1.03, h-.05*r), (r*.9, h+.22*r), (r*.58, h+.48*r), (r*.22, h+.62*r), (.02, h+.66*r)], 18, 'mushcap')
            for i in range(9): a = i*.7; k.lathe([(r*.09, 0), (r*.07, .05*r)], 7, 'glowviolet', (math.cos(a)*r*.75, math.sin(a)*r*.75, h+.335*r), (0, 36*1, 0) if 0 else (-36*math.sin(a), 36*math.cos(a), 0))
            for i in range(14): a = i*math.pi/7; k.beam((q*math.cos(a), q*math.sin(a), h-.075*r), (r*.86*math.cos(a), r*.86*math.sin(a), h-.135*r), .03*r, .05*r, 'glowteal', b=.004)
    return k

def orbs(k, n, R_, z, glows=('glowteal', 'glowviolet'), r=.055):
    for i in range(n):
        a, e = k.u(0, 6.28), k.u(.15, 1.45); g = glows[0] if k.r.random() < .72 else glows[-1]; q = r*k.u(.8, 1.35)
        k.lathe([(q*.3, -q), (q, -q*.4), (q, q*.4), (q*.3, q)], 7, g, (math.cos(a)*math.cos(e)*R_*1.25, math.sin(a)*math.cos(e)*R_, z+math.sin(e)*R_*.92))
def sapon(k, xz, r=.09, glow='glowteal'):
    P = [(x, k.front(x, z)-r*.25, z) for x, z in xz]; k._lock = 1; sap(k, P, r, glow)
def sap(k, pts, r=.05, glow='glowteal'): k.tube(pts, [r*.4]+[r]*(len(pts)-2)+[r*.25], 6, glow)
@asset('Tree_Sapwood', 2048)
def f():
    k = Kit(50); s = Kit(50); s.tube([(0, 0, -.1), (-.25, 0, .8), (.25, 0, 1.8), (.55, 0, 2.7), (.1, 0, 3.6), (-.1, 0, 4.4)], [.72, .56, .47, .40, .33, .22], 11)
    for i in range(9): a = i*.7; L = 1.3+.4*(i % 3); s.tube([(-.1, 0, .95), (math.cos(a)*.6-.1, math.sin(a)*.55, .62), (math.cos(a)*(.6+L*.45), math.sin(a)*(.55+L*.45), .3), (math.cos(a+.25)*(.6+L), math.sin(a+.25)*(.55+L), -.08)], [.36, .30, .22, .09], 7)
    B = [((.5, 0, 2.7), (2.7, -.2, 3.0), 1.1, .5), ((.3, 0, 3.2), (-2.5, -.1, 3.15), 1.0, .45), ((0, 0, 4), (-1.7, .3, 5.0), 1.25, .75), ((0, 0, 4), (1.6, .2, 5.1), 1.3, .8), ((-.1, 0, 4.3), (-.1, .2, 6.1), 1.45, .95), ((0, 0, 3.8), (.2, 1.5, 4.7), 1.15, .7), ((0, 0, 3.8), (0, -1.5, 4.6), .95, .55)]
    for a, b, r, h in B: a, b = Vector(a), Vector(b); s.tube([a, a.lerp(b, .5)+Vector((0, 0, -.12)), b], [.24, .16, .07], 7)
    k.organic(s, 2200, 'bark', voxel=.07, deform=twist(.09, 5))
    sapon(k, [(-.35, .55), (-.2, .9), (-.02, 1.25), (.1, 1.6), (.35, 1.9)], .13); sapon(k, [(.1, .6), (0, .95), (-.02, 1.25)], .09); sapon(k, [(.5, 2.3), (.55, 2.7), (.35, 3.1), (.12, 3.5)], .1)
    for a, b, r, h in B: k.leaves(b, (r, r*.92, h*.72), 'leafteal', int(170*r), .36, wide=.6, lump=.2, flat_bottom=.5)
    
    for x, y, z, l in ((1.4, -.1, 2.7, .8), (1.9, -.12, 2.75, .5), (-1.5, -.05, 2.9, .7), (.95, -.05, 2.65, .4)): sap(k, [(x, y, z), (x+.04, y, z-l*.5), (x, y, z-l)], .06)
    for i in range(6): a = i*1.1+.4; stone(k, .34+.1*(i % 3), 100+i, 'mossrock', 200, pos=(math.cos(a)*1.5, math.sin(a)*1.35, 0), sq=(1.2, 1, .6))
    return k
@asset('Tree_HollowStump')
def f():
    k = Kit(51); s = Kit(51); n = 12
    s.tube([(0, 0, -.1), (0, 0, .8), (.1, 0, 1.7), (.15, 0, 2.3)], [.85, .66, .62, .60], n)
    for i in range(7): a = i*.9; s.tube([(0, 0, .8), (math.cos(a)*.8, math.sin(a)*.75, .38), (math.cos(a)*1.55, math.sin(a)*1.45, -.1)], [.36, .22, .06], 7)
    for i, h in enumerate((.9, .45, .7, .35, 1.05, .5)): a = i*1.047; s.tube([(.12+math.cos(a)*.42, math.sin(a)*.42, 1.9), (.14+math.cos(a)*.50, math.sin(a)*.50, 2.3+h)], [.27, .05], 6)
    limb(s, (.5, 0, 1.9), (1, 0, .6), 1.5, .13, 5, .4, .2, .1); k.organic(s, 1300, 'bark', voxel=.06, deform=twist(.08, 6))
    k.lathe([(.5, 0), (.46, .06)], 10, 'barkblack', (.13, 0, 2.28)); k.lathe([(.30, 0), (.3, .02)], 9, 'glowteal', (.13, 0, 2.345))
    k.prism([(-.24, 0), (.24, 0), (.3, .5), (.05, 1.05), (-.2, .75)], .1, 'barkblack', (.03, -.665, .6), (4, 0, 0)); k.prism([(-.15, 0), (.13, 0), (.19, .42), (.03, .85), (-.11, .6)], .1, 'glowteal', (.03, -.705, .68), (4, 0, 0))
    for i in range(5): a = 3.6+i*.55; k.leaves((math.cos(a)*1.15, math.sin(a)*1.1, .05), (.3, .25, .13), 'leaf', 40, .16)
    return k
@asset('Tree_FallenBranch', 512)
def f():
    k = Kit(52); j = lambda P, r, n: k.tube(P, r, n)
    j([(-2.1, 0, .33), (-1.6, .05, .36), (-1, -.03, .42), (-.4, .06, .55), (.1, .1, .62), (.6, .05, .56), (1.1, 0, .58), (1.7, -.08, .8), (2.2, -.2, 1.05)], [.37, .33, .31, .25, .24, .19, .17, .1, .04], 10); j([(-.9, 0, .45), (-.75, .3, .8), (-.6, .5, 1.05), (-.5, .7, 1.5)], [.19, .13, .1, .03], 7); j([(.6, 0, .6), (.85, -.4, .72), (1.0, -.7, .7), (1.5, -1.2, .4)], [.15, .12, .1, .03], 7); j([(1.2, 0, .6), (1.4, .25, .9), (1.6, .5, 1.1), (1.7, .9, 1.7)], [.12, .1, .08, .02], 6); j([(-1.5, 0, .6), (-1.62, -.1, .85)], [.13, .09], 7)
    for c in ((2.2, -.2, 1.1), (1.5, -1.2, .5), (1.7, .9, 1.7), (-.5, .7, 1.5)): c = Vector(c); k.L.tuft(c-Vector((0, 0, .12)), .62, 'leaf', 3, 'round_a', .3, .2, .9); k.L.tuft(c+Vector((-.12, .05, -.2)), .5, 'leaf', 2, 'point_a', .5, .15, .8)
    for x in (-1.3, -.2, .5): sap(k, [(x, -.2, .62), (x+.1, -.28, .4), (x+.05, -.3, .1)], .06)
    return k
@asset('Rock_MossyFern')
def f():
    k = Kit(53)
    for r, sd, x, y, a in ((.95, 110, .3, .1, 0), (.6, 111, 1.25, -.35, 40), (.5, 112, -.5, -.65, 80), (.3, 113, .6, -1.0, 10)): stone(k, r, sd, 'mossrock', int(300+500*r), (1.15, .95, .85), (x, y, 0), a)
    for i in range(11): a = i*2.399; k.L.frond((-1.15, -.1, .02), (math.cos(a)*.8, math.sin(a)*.7, 1.5-.09*i), 1.15, .42, 'fernteal', 'frond', 1.3, 6, .05, .95)
    k.L.clump((.35, .1, .92), (.55, .45, .10), 'sage', .22, 'point', .1, .8, lift=.35); k.L.clump((1.2, -.35, .5), (.36, .3, .08), 'sage', .18, 'point', .1, .8, lift=.35)
    for i in ():
        a = i*.8; d = Vector((math.cos(a)*.8, math.sin(a)*.7, 1.25)).normalized(); p = Vector((-1.15, -.1, .02)); L = 1.15
        for j in range(5):
            p2 = p+d*L/5; k.beam(p, p2, .045, .035, 'bamboo', round_=5); sd = d.cross(Vector((0, 0, 1))).normalized()
            for sg in (-1, 1): k.blade(p2, sd*sg+d*.45, .3*math.sin(math.pi*(.2+.8*j/5))+.05, .17, 'fernteal', .3, 2, .2, .05, .2+.08*j)
            p = p2; d = (d+Vector((0, 0, -.25))).normalized()
    for x, y, h in ((.35, 0, .42), (.55, .15, .3), (.15, .2, .26)): k.tube([(x, y, 1.15), (x+.03, y, 1.15+h)], [.02, .015], 4, 'mushstem'); k.lathe([(.03, 0), (.07, .05), (.03, .13)], 7, 'glowteal', (x+.03, y, 1.13+h))
    return k
@asset('Plant_VioletShrub', 512)
def f():
    k = Kit(54)
    for i in range(13):
        a = i*2.399; el = .45+.12*(i % 5); d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); L = .85+.1*(i % 4); k.L.frond((0, 0, 0), d, L, .42, 'leafteal', 'frond', .9, 5)
    for i in range(6): a = i*1.05+.3; p = Vector((math.cos(a)*.34, math.sin(a)*.3, .62+.1*(i % 3))); k.tube([(0, 0, .05), p*.6+Vector((0, 0, .12)), p], [.03, .024, .012], 5, 'mushcap'); [k.lathe([(.02, -.05), (.06, 0), (.02, .06)], 6, 'glowviolet', tuple(p+Vector((.07*math.cos(q), .07*math.sin(q), .05*(q > 1))))) for q in (0, 2.1, 4.2)]
    return k
# --- plants -----------------------------------------------------------------
@asset('Plant_Bush', 512)
def f():
    k = Kit(30); C = ((0, 0, .50, .62), (.60, -.1, .36, .45), (-.55, -.12, .34, .43), (.1, -.50, .28, .36), (-.1, .48, .36, .44))
    for x, y, z, r in C: k.leaves((x, y, z), (r, r, r*.86), 'leafteal', lump=.12, flat_bottom=.35, up=.12)
    for i in range(20):                                        # Berries sit on a clump's own surface, so none can float.
        x, y, z, r = C[(0, 1, 2, 0, 3, 4, 0)[i % 7]]; a, e = i*2.399, .35+.85*((i*.618) % 1); q = .075*k.u(.85, 1.25); f = 1.32
        k.lathe([(q*.45, -q*.85), (q*.95, -q*.3), (q*.95, q*.35), (q*.45, q*.9)], 8, 'glowteal' if i % 5 else 'glowviolet', (x+math.cos(a)*math.cos(e)*r*f, y+math.sin(a)*math.cos(e)*r*f, z+math.sin(e)*r*.86*f))
    return k
@asset('Plant_Sagebrush', 512)
def f():
    k = Kit(31)
    for i in range(8): a = i*.8; e = Vector((math.cos(a)*.45, math.sin(a)*.4, .5+.12*(i % 3))); k.tube([(0, 0, -.02), e*.5+Vector((0, 0, .02)), e], [.05, .035, .015], 5, 'barkpale'); k.leaves(e, (.24, .24, .19), 'sage', 60, .19, wide=.3, lump=.25)
    return k
@asset('Plant_Agave', 512)
def f():
    k = Kit(32); k.lathe([(.16, -.02), (.13, .12), (.02, .2)], 8, 'cactus')
    for ring, (n, el, L) in enumerate(((9, .28, .95), (8, .7, .95), (6, 1.08, .85), (4, 1.38, .7))):
        for i in range(n): a = 2*math.pi*i/n+ring*.4; k.blade((math.cos(a)*.08, math.sin(a)*.08, .05+ring*.05), (math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el)), L, .24, 'agave', -.25, 4, .32, .02, thick=.03)
    return k
@asset('Plant_BarrelCactus', 512)
def f():
    k = Kit(33)
    for x, y, r in ((0, 0, .42), (.62, -.2, .28), (-.5, -.3, .23)):
        k.lathe([(r*.7, 0), (r*1.0, r*.5), (r*1.05, r*1.0), (r*.85, r*1.55), (r*.45, r*1.85), (r*.1, r*1.86)], 20, 'cactus', (x, y, -.02), flute=.13)
        for i in range(6): a = i*1.05; k.blade((x+math.cos(a)*r*.16, y+math.sin(a)*r*.16, r*1.8), (math.cos(a)*.6, math.sin(a)*.6, .8), r*.45, r*.28, 'petal', .2, 2, .1)
    return k
@asset('Plant_ColumnCactus')
def f():
    k = Kit(34)
    def col(P, r):
        n = 18; Q = [Vector(p) for p in P]; k.tube(Q+[Q[-1]+(Q[-1]-Q[-2]).normalized()*r*.6, Q[-1]+(Q[-1]-Q[-2]).normalized()*r*.85], [r*.9]+[r]*(len(Q)-1)+[r*.68, r*.15], n, 'cactus')
        for v in range(len(k.v)-n*(len(Q)+2), len(k.v)):
            if (v-(len(k.v)-n*(len(Q)+2))) % 2: j = (v-(len(k.v)-n*(len(Q)+2)))//n; c = Q[min(j, len(Q)-1)]; k.v[v] = Vector((c.x+(k.v[v].x-c.x)*.84, c.y+(k.v[v].y-c.y)*.84, k.v[v].z if j < 99 else 0))
    col([(0, 0, -.05), (.02, 0, 1.2), (-.03, 0, 2.6), (0, 0, 3.7)], .33); col([(.2, 0, 1.35), (.7, 0, 1.4), (.92, 0, 1.75), (.95, 0, 2.7)], .2); col([(-.2, 0, 1.9), (-.62, -.05, 1.95), (-.8, -.05, 2.25), (-.82, -.05, 2.9)], .17)
    for x, z in ((0, 3.98), (.95, 2.88), (-.82, 3.05)):
        for i in range(5): a = i*1.26; k.blade((x, 0, z), (math.cos(a), math.sin(a), .8), .2, .14, 'petal', .2, 2, .1)
    return k
@asset('Plant_GrassTuft', 512)
def f():
    k = Kit(35)
    for i, (x, y, h) in enumerate(((0, 0, .85), (.22, -.1, .62), (-.2, -.08, .66), (.05, .2, .7), (.02, -.24, .5))): k.L.tuft((x, y, 0), h, 'grass', 3, 'grass', .22)
    return k
@asset('Plant_Reeds', 512)
def f():
    k = Kit(36)
    for i in range(12):
        x, y, h = k.u(-.45, .45), k.u(-.3, .3), k.u(1.3, 2.2); t = k.u(-.15, .15); k.tube([(x, y, -.02), (x+t*.4, y, h*.5), (x+t, y, h)], [.022, .02, .014], 5, 'bamboo'); k.lathe([(.02, 0), (.055, .05), (.055, .27), (.015, .33)], 7, 'bark', (x+t, y, h-.05))
    for i in range(7): k.L.tuft((k.u(-.45, .45), k.u(-.3, .3), 0), k.u(.9, 1.5), 'grass', 2, 'grass', .15, w=.62)
    return k
@asset('Plant_Bamboo')
def f():
    k = Kit(37)
    for i in range(9):
        x, y, h, r = k.u(-.8, .8), k.u(-.55, .55), k.u(3.2, 5.2), k.u(.055, .085); t = k.u(-.5, .5); n = 9
        for j in range(n): q = j/n; p = Vector((x+t*q*q, y, h*q)); q2 = (j+1)/n; e = Vector((x+t*q2*q2, y, h*q2)); k.beam(p, e, r*2*(1-.4*q), r*2*(1-.4*q2), 'bamboo', round_=7); k.lathe([(r*1.25*(1-.4*q2), 0), (r*1.25*(1-.4*q2), .03)], 7, 'leafdry', tuple(e-Vector((0, 0, .015))))
        for j in range(4, n+1):
            q = j/n; p = Vector((x+t*q*q, y, h*q))
            for _ in range(3): a = k.u(0, 6.28); L = k.u(.8, 1.1); k.L.frond(p, (math.cos(a), math.sin(a), .5), L, L*.95, 'bamboo', 'bamboo', 1.0, 3, .25, .95, .2)
    return k
@asset('Plant_Fern', 512)
def f():
    k = Kit(38)
    for i in range(15): a = i*2.399; el = 1.25-.06*i; k.L.frond((0, 0, 0), (math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el)), k.u(1.05, 1.35), .46, 'fernteal', 'frond', 1.5, 6, .05, .95)
    return k
@asset('Plant_ThornBramble', 1024)
def f():
    k = Kit(39); s = Kit(39)
    for i in range(7):
        a = i*.9; r = .45+.1*(i % 3); c = Vector((math.cos(a)*.35, math.sin(a)*.3, 0)); P = [c+Vector((math.cos(a+t*.9)*r*(math.sin(t)*1.0), math.sin(a+t*.9)*r*math.sin(t), .95*math.sin(t*.95)*(1-.05*i)-.05)) for t in [j*math.pi/9 for j in range(10)]]
        k.tube(P, [.065-.004*j for j in range(10)], 7, 'barkblack')
        for j in range(1, 9):
            for _ in range(2): d = Vector((k.u(-1, 1), k.u(-1, 1), k.u(-.2, 1))).normalized(); q = d.to_track_quat('Z', 'Y').to_euler(); k.lathe([(.028, 0), (.003, .17)], 4, 'mushcap', tuple(P[j]+d*.04), [math.degrees(x) for x in q], caps=False)
    for i in range(5): a = i*1.3; k.leaves((math.cos(a)*.5, math.sin(a)*.4, .45+.1*(i % 2)), .085, 'petal', tuft=.13, lump=0)
    return k
@asset('Plant_DesertFlowers', 512)
def f():
    k = Kit(40); k.leaves((0, 0, .10), (.44, .38, .20), 'sage', tuft=.34, low=1.15, up=.25)
    for i in range(13):
        a, r, h = k.u(0, 6.28), k.u(.05, .42), k.u(.3, .62); p = Vector((r*math.cos(a), r*math.sin(a), 0)); e = p*1.35+Vector((0, 0, h)); k.tube([p, (p+e)/2, e], [.013]*3, 4, 'bamboo'); c = ('petal', 'blossom', 'clothgold')[i % 3]
        for j in range(6): b = j*1.047; k.blade(e, (math.cos(b), math.sin(b), .45), .12, .085, 'petal' if c == 'clothgold' else c, .3, 2, .1, .3, .35)
        k.lathe([(.03, 0), (.02, .035)], 6, 'trimgold', tuple(e))
    return k
@asset('Plant_GlowShrooms', 512)
def f():
    k = Kit(41); stone(k, .3, 97, 'greyrock', 200, (1.6, 1, .5), (.05, .1, 0))
    for x, y, h, r in ((0, -.1, .55, .2), (.24, -.16, .36, .14), (-.23, -.12, .42, .16), (.1, -.33, .2, .09), (-.1, -.36, .26, .1), (.42, -.02, .24, .1), (-.42, 0, .2, .08)):
        k.lathe([(r*.32, -.02), (r*.2, h*.4), (r*.2, h)], 7, 'mushstem', (x, y, 0)); k.lathe([(r*.2, h-.01), (r*.95, h-.04), (r, h), (r*.75, h+.4*r), (.01, h+.72*r)], 12, 'crystal' if r > .13 else 'mushcap', (x, y, 0)); [k.lathe([(r*.2, 0), (r*.13, r*.09)], 6, 'glowteal' if r > .13 else 'glowviolet', (x+math.cos(q)*r*.62, y+math.sin(q)*r*.62, h+.43*r), (-35*math.sin(q), 35*math.cos(q), 0)) for q in (-2.4, -1.2, 0, 1.6, 2.8)]
    return k
@asset('Plant_Tumbleweed', 512)
def f():
    k = Kit(42)
    for i in range(16):
        q = [k.u(0, 360) for _ in range(3)]; r = k.u(.32, .45)
        with k.at(T(0, 0, .45)@R(*q)): k.tube([(r*math.cos(t)*(1+.12*math.sin(3*t)), r*math.sin(t), .07*math.sin(2*t)) for t in [j*.55 for j in range(9)]], [.017]*9, 4, 'thatch')
    return k
