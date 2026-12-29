"""Buildings, town structures, ruins and props. Doors face -Y, towards the game camera."""
import math
from mathutils import Vector, noise
from nt_kit import *
from assets_nature import asset as _a, stone, ALL as _N, orbs
from assets_rooms import *
ALL = {}
def asset(name, tex=1024):
    def w(f): ALL[name] = (f, tex); return f
    return w

# --- shared building parts ----------------------------------------------------
def framed(k, w, d, h, z, wall='plaster', trim='wooddark', t=.24, nx=2, ny=2, braces=True, sides='xy', hollow=False):
    """Timber-framed storey: a wall box with thick posts, rails and slanted braces."""
    if not hollow: k.box((w, d, h), (0, 0, z), wall, base=True)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((t*1.2, t*1.2, h), (sx*w/2, sy*d/2, z), trim, base=True, b=.04)
    for zz in (z+t/2, z+h-t/2):
        for s in (-1, 1): k.box((w+t, t, t), (0, s*(d/2+.02), zz), trim, b=.04); k.box((t, d+t, t), (s*(w/2+.02), 0, zz), trim, b=.04)
    for s in (-1, 1):
        for i in range(1, nx): x = -w/2+w*i/nx; k.beam((x, s*d/2, z), (x, s*d/2, z+h), t*.85, t*.8, trim)
        for i in range(1, ny): y = -d/2+d*i/ny; k.beam((s*w/2, y, z), (s*w/2, y, z+h), t*.8, t*.85, trim)
        if braces:
            for e in (-1, 1): k.beam((e*w/2, s*(d/2+.01), z+h*.45), (e*(w/2-w/nx*.62), s*(d/2+.01), z+t*.5), t*.7, t*.6, trim); k.beam((s*(w/2+.01), e*d/2, z+h*.45), (s*(w/2+.01), e*(d/2-d/ny*.62), z+t*.5), t*.6, t*.7, trim)
def quoins(k, w, d, h, z=0, p='ruin'):
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(int(h/.42)): q = .62 if i % 2 else .42; k.box((q, .62+.42-q, .40), (sx*(w/2-.08), sy*(d/2-.08), z+.21+i*.42), p, b=.05)
def stone_door(k, w, h, loc, rot=0, p='ruin', side=-1):
    """Arched doorway with chunky stone blocks round it and a plank door that swings. Stands in a wall made by room()."""
    with k.at(T(*loc)@R(0, 0, rot)):
        k.arch(w, h, .16, 'wooddark', None, .10, fill=None); r = w/2+.2; zs = h-w/2; leaf(k, w, h-.17, (side*w/2, .1, .17), side)
        for s in (-1, 1):
            for i in range(3): k.box((.42 if i % 2 else .56, .34, zs/3-.03), (s*(r+.02), -.03, zs*(i+.5)/3), p, b=.05)
        for i in range(7): a = math.pi*(i+.5)/7; k.box((.42, .36 if i != 3 else .5, .34 if i != 3 else .42), (-r*math.cos(a), -.03, zs+r*math.sin(a)), p, (0, math.degrees(a)-90, 0), b=.05)
        k.box((w+.9, .7, .18), (0, -.42, .06), p, b=.05)
def lamp_arm(k, loc, rot=0, glow='glowamber'):
    with k.at(T(*loc)@R(0, 0, rot)): k.beam((0, .1, 0), (0, -.95, .12), .12, .12, 'iron'); k.beam((0, 0, -.45), (0, -.6, .05), .09, .09, 'iron'); k.lantern((0, -.85, -.42), .24, .6, glow)
def chimney(k, loc, h, w=.75, p='brick', pot='clay'):
    x, y, z = loc; k.box((w, w*.9, h), loc, p, base=True, b=.05); k.box((w*1.3, w*1.2, .22), (x, y, z+h), 'ruin', b=.05); k.lathe([(w*.26, 0), (w*.32, .1), (w*.24, .42), (w*.3, .5)], 9, pot, (x, y, z+h+.08))
def pipe(k, pts, r=.13, p='pipe'):
    k.tube(pts, [r]*len(pts), 8, p)
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); d = (b-a).normalized(); q = d.to_track_quat('Z', 'Y').to_euler()
        for m in (a.lerp(b, .5),): k.lathe([(r*1.45, -.08), (r*1.45, .08)], 8, 'brass', tuple(m), [math.degrees(v) for v in q])
def barrel(k, loc, r=.38, h=.95, rot=(0, 0, 0)):
    with k.at(T(*loc)@R(*rot)):
        k.lathe([(r*.78, 0), (r*.98, h*.3), (r*1.02, h*.5), (r*.98, h*.7), (r*.78, h)], 11, 'wood')
        for z in (.14, .8): k.lathe([(r*.96, 0), (r*1.0, .11)], 11, 'iron', (0, 0, h*z))
def crate(k, loc, s=.9, rot=0, metal='iron', p='wood', brace=True):
    with k.at(T(*loc)@R(0, 0, rot)):
        k.box((s*.92, s*.92, s*.92), (0, 0, s*.04), p, base=True); e = s*.15
        for x in (-1, 1):
            for y in (-1, 1): k.box((e, e, s), (x*(s-e)/2, y*(s-e)/2, 0), 'wooddark', base=True)
            for z in (e/2, s-e/2): k.box((s, e, e), (0, x*(s-e)/2, z), 'wooddark'); k.box((e, s, e), (x*(s-e)/2, 0, z), 'wooddark')
        if brace:
            q = s/2-e*.55; k.beam((-q, -s/2+.05, e), (q, -s/2+.05, s-e), e*.9, .08, 'woodpale'); k.beam((-s/2+.05, -q, e), (-s/2+.05, q, s-e), .08, e*.9, 'woodpale'); k.beam((-q, -q, s-.03), (q, q, s-.03), .08, e*.9, 'woodpale')
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (0, 1): k.box((e*1.5,)*3, (x*(s/2-e*.6), y*(s/2-e*.6), e*.6+z*(s-e*1.2)), metal, b=.05*s)
def steps(k, w, n, loc, rot=0, p='ruin', rise=.24, run=.36):
    with k.at(T(*loc)@R(0, 0, rot)):
        for i in range(n): k.box((w, run*(n-i), rise+.02), (0, run*i/2+0, rise*(i+.5)), p, b=.04)

# --- European, after the concept sheet ----------------------------------------
@asset('House_TallGable', 2048)
def f():
    k = Kit(60); xi, yi, f = room(k, 4.6, 5, 2.95, 'stoneblock', (0, 1.35, 2.3), only=(.6, 9, 2.9)); quoins(k, 4.6, 5, 3); stone_door(k, 1.35, 2.3, (0, -2.52, 0))
    with furnish(k, f): hearth(k, 1.1, yi-.32, 1.3, 2.7); table(k, -1.15, .2, 1.1, .8); stool(k, -1.15, -.55); stool(k, -1.3, .95); bed(k, 1.45, -.3, 'clothteal', .95, 1.8); shelf(k, -1.0, yi-.2, 1.5); rug(k, 0, -.9, 1.3, 1.2)
    for x in (-1.9, -.65, .65, 1.9): k.beam((x, -2.45, 2.6), (x, -3.0, 3.0), .22, .26, 'wooddark')
    with k.at(R(0, 0, 90)): framed(k, 5.9, 5.2, 2.7, 3.0, nx=3, ny=3); k.gable(5.9, 5.2, 4.0, 5.7, 'tileslate', wall='plaster')
    k.beam((0, -2.98, 5.75), (0, -2.98, 9.0), .24, .2, 'wooddark'); k.beam((-1.6, -2.98, 5.8), (0, -2.98, 7.3), .2, .18, 'wooddark'); k.beam((1.6, -2.98, 5.8), (0, -2.98, 7.3), .2, .18, 'wooddark')
    k.arch(.75, 1.35, .14, 'wooddark', 'glowamber', .16, (0, -3.02, 7.35), point=1.3)
    k.box((1.9, .8, 1.7), (0, -3.25, 4.3), 'wooddark'); k.window(1.4, 1.15, (0, -3.68, 4.35), bars=(2, 1), f=.15); k.prism([(-1.2, 0), (1.2, 0), (.85, .55), (-.85, .55)], 1.2, 'tileslate', (0, -3.3, 5.15))
    k.box((2.0, 3.4, 1.9), (3.2, .4, 0), 'stoneblock', base=True); k.grid(lambda u, v: (2.2+2.3*(1-v), -1.7+4.2*u, 1.85+1.2*v), 4, 3, 'tileslate', .2, 'wooddark'); k.window(.6, .55, (4.22, .3, 1.1), (0, 0, 90), f=.12)
    for y in (-.7, .8): k.window(.7, 1.0, (2.62, y, 4.5), (0, 0, 90), f=.14)
    chimney(k, (1.2, .9, 7), 3.2, .95); lamp_arm(k, (-2.2, -2.55, 2.75)); barrel(k, (-2.0, -3.0, 0)); return k, .10
@asset('House_Pipeworks', 2048)
def f():
    k = Kit(61); xi, yi, f = room(k, 7, 5, 2.75, 'stoneblock', (-2.1, 1.3, 2.2), inner='brick', only=(.52, 9, 2.4)); quoins(k, 7, 5, 2.8); stone_door(k, 1.3, 2.2, (-2.1, -2.52, 0))
    with furnish(k, f):
        counter(k, .6, -.3, 2.4, .7, 'wooddark'); shelf(k, -1.9, yi-.2, 1.9, goods=('brass', 'copper', 'iron', 'pipe')); shelf(k, .2, yi-.2, 1.7, goods=('copper', 'rust', 'brass')); k.lathe([(.5, 0), (.55, .1), (.55, 1.5), (.35, 1.8), (.1, 1.9)], 12, 'copper', (2.4, 1.3, 0)); [k.lathe([(.56, z), (.6, z+.05), (.56, z+.1)], 12, 'brass', (2.4, 1.3, 0), caps=False) for z in (.3, 1.2)]; k.tube([(2.4, 1.3, 1.85), (2.4, 1.3, 2.3), (2.4, 2.2, 2.3)], [.09]*3, 7, 'pipe'); stool(k, .6, .6); rug(k, -1.9, -.6, 1.4, 1.5, 'clothteal'); _s(k, 1.85, 2.95, .75, 1.85, 1.9)
    framed(k, 7.6, 5.6, 2.5, 2.8, nx=4, ny=3); k.gable(7.6, 5.6, 3.7, 5.3, 'tileslate', wall='plaster')
    for x in (1.0, 2.6): k.arch(.8, 1.4, .14, 'wooddark', 'glowamber', .16, (x, -2.86, 3.4), point=1.2)
    k.arch(.95, 1.9, .14, 'wooddark', 'glowviolet', .18, (-2.1, -2.86, 3.1), point=1.15); k.arch(.6, 1.0, .14, 'ruin', 'glowamber', .16, (1.0, -2.55, 1.0), point=1.2)
    k.box((3.2, 1.15, .22), (-2.1, -3.3, 2.95), 'wooddark', b=.05)
    for i in range(6): k.box((.15, .15, .85), (-3.55+i*.58, -3.8, 3.05), 'iron', base=True)
    k.box((3.3, .2, .18), (-2.1, -3.8, 3.95), 'wooddark', b=.04)
    with k.at(T(1.3, -1.7, 5.9)): k.box((1.5, 1.7, 1.2), (0, 0, 0), 'plaster', base=True); k.window(.75, .75, (0, -.88, .65), f=.15); 
    with k.at(T(1.3, -1.45, 0)@R(0, 0, 90)): k.gable(2.0, 1.5, 1.1, 7.05, 'tileslate', over=.3, wall='plaster', sag=.05)
    pipe(k, [(-.4, -2.95, 0), (-.4, -2.95, 2.4), (-.4, -3.05, 4.9), (-.9, -2.9, 5.9)], .17); pipe(k, [(-.4, -2.95, 1.5), (.3, -2.95, 1.9), (2.4, -2.95, 1.9), (3.95, -2.95, 2.3), (4.05, -2.6, 4.4), (3.7, -1.4, 6.3)], .17)
    pipe(k, [(2.9, .9, 6), (2.9, .9, 9.0)], .24); k.lathe([(.42, 0), (.42, .15), (.05, .6)], 9, 'iron', (2.9, .9, 9.2)); k.lathe([(.25, .0), (.25, .3)], 8, 'brass', (2.9, .9, 8.95)); chimney(k, (-1.6, 1.0, 7), 2.7, .9)
    lamp_arm(k, (-3.75, -2.75, 4.2)); barrel(k, (1.9, -3.0, 0)); barrel(k, (2.75, -3.05, 0), .34, .85)
    k.lathe([(.5, 0), (.55, .3), (.55, 1.5), (.4, 1.8), (.1, 1.95)], 12, 'copper', (4.2, -1.4, 0)); return k, .10
@asset('House_CornerInn', 2048)
def f():
    k = Kit(62)
    with k.at(T(1.6, .6, 0)):
        xi, yi, f = room(k, 4.4, 4.8, 2.95, 'stoneblock', (.7, 1.2, 2.1)); quoins(k, 4.4, 4.8, 3); framed(k, 4.8, 5.2, 2.8, 3, nx=3, ny=3)
        with k.at(R(0, 0, 90)): k.gable(5.2, 4.8, 3.9, 5.8, 'tilered', wall='plaster')
        k.arch(.7, 1.2, .14, 'wooddark', 'glowamber', .16, (0, -2.68, 6.5), point=1.3); chimney(k, (.9, .9, 7.2), 3.0, .85)
        for x in (-.8, .8): k.window(.75, 1.0, (x, -2.66, 4.5), f=.15)
        stone_door(k, 1.2, 2.1, (.7, -2.42, 0))
        with furnish(k, f): bed(k, -1.35, 1.05, 'clothred'); bed(k, .1, 1.05, 'clothteal'); cases(k, -1.35, -.75, .7); shelf(k, 1.35, yi-.2, 1.1); rug(k, .6, -.7, 1.3, 1.3)
    with k.at(T(-2.3, -.9, 0)):
        xi, yi, f = room(k, 3.8, 3.8, 2.65, 'stoneblock', (0, 1.3, 2.1)); quoins(k, 3.8, 3.8, 2.7); stone_door(k, 1.3, 2.1, (0, -1.92, 0), side=1)
        with furnish(k, f): counter(k, .35, .75, 1.7, .5); shelf(k, .1, yi-.2, 2.2); table(k, -1.05, -.2, .8, .8); stool(k, -1.05, .5)
        framed(k, 4.1, 4.1, .9, 2.7, nx=2, ny=2, braces=False)
        with k.at(R(0, 0, 90)): k.gable(4.1, 4.1, 2.9, 3.6, 'tilered', wall='plaster')
        k.window(.9, .9, (0, -2.1, 4.5), f=.16); lamp_arm(k, (-1.75, -1.9, 2.75))
    with k.at(T(3.0, -2.2, 3.4)): k.beam((0, .3, 0), (0, -1.0, 0), .14, .14, 'iron'); k.box((.12, .9, .8), (0, -.6, -.55), 'woodred', b=.03); k.lathe([(.22, 0), (.22, .18)], 10, 'trimgold', (-.09, -.6, -.55), (0, 90, 0))
    return k, .10
@asset('House_WatchTower', 2048)
def f():
    k = Kit(63); k.lathe([(1.955, 2.7), (1.85, 7), (2.0, 7.6), (2.55, 8.2), (2.55, 9.0)], 14, 'stoneblock'); ri, yf, f = round_room(k, [(2.5, -.1), (2.35, .5), (2.0, 1.2), (1.955, 2.72)], 1.72, 2.7, 'stoneblock', (1.3, 2.2), front=2.3); stone_door(k, 1.3, 2.2, (0, -2.32, 0))
    with furnish(k, f): bed(k, .95, .35, 'clothteal', .8, 1.7); table(k, -.95, .45, .7, .7); stool(k, -.75, -.25); [k.box((.75, .3, .1), (0, 1.45, .25+.3*i), 'woodpale', b=.01) for i in range(8)]; [k.box((.08, .1, 2.5), (s*.36, 1.5, 0), 'wooddark', base=True, b=.01) for s in (-1, 1)]
    for i in range(10): a = i*math.pi/5; k.box((.62, .45, .75), (2.45*math.cos(a), 2.45*math.sin(a), 9.0), 'ruin', (0, 0, math.degrees(a)+90), base=True, b=.06); k.beam((1.9*math.cos(a), 1.9*math.sin(a), 7.2), (2.5*math.cos(a), 2.5*math.sin(a), 8.2), .28, .28, 'ruin')
    k.lathe([(1.6, 9), (1.6, 10.6)], 10, 'wooddark')
    for i in range(5): a = -math.pi/2+i*1.257; k.arch(.7, 1.1, .16, 'wooddark', 'glowamber', .13, (1.58*math.cos(a), 1.58*math.sin(a), 9.25), (0, 0, math.degrees(a)+90))
    k.lathe([(2.5, 10.35), (2.55, 10.5), (1.7, 11.7), (.95, 13.4), (.38, 15.1), (.05, 16.4)], 12, 'tilered'); k.lathe([(.12, 0), (.3, .25), (.08, .5), (.03, 1.2)], 8, 'trimgold', (0, 0, 16.0))
    for a, z in ((-90, 4.4), (-20, 3.2), (-150, 5.8)): q = math.radians(a); k.arch(.55, 1.2, .3, 'ruin', 'glowamber', .16, (1.9*math.cos(q), 1.9*math.sin(q), z), (0, 0, a+90), point=1.4)
    k.beam((2.3, -1, 8.0), (2.3, -1, 7.9), .1, .1, 'iron'); k.grid(lambda u, v: (-.55+1.1*u, -2.62-.06*math.sin(v*5), 8.6-3.0*v+(.35*abs(u-.5)*2 if v == 1 else 0)), 2, 6, 'clothred', .05); lamp_arm(k, (1.3, -2.0, 2.9)); return k, .08
@asset('House_Workshop', 2048)
def f():
    k = Kit(64); xi, yi, f = room(k, 6.4, 5.2, 3.15, 'brick', (-1, 3.1, 2.7), inner='brick', wains='brick', floor='ruin', arched=0, zf=.06, out=2.6, light='forge', inside=(-1, -.4))
    with furnish(k, f):
        # The forge stands at the back: a low bed of coals under a hood. Only the coals glow.
        k.box((1.7, .95, .8), (-1.9, yi-.5, 0), 'brick', base=True, b=.03); k.box((1.4, .7, .1), (-1.9, yi-.5, .82), 'coal', b=.03); [k.lathe([(.13, 0), (.1, .08), (.02, .14)], 6, 'glowember', (-1.9+a, yi-.5+b, .85)) for a, b in ((-.3, .05), (0, -.08), (.28, .08), (.05, .2), (-.12, .2))]; k.lathe([(1.0, 1.75), (.95, 1.85), (.4, 2.5), (.36, 3.1)], 4, 'iron', (-1.9, yi-.45, 0), a0=45, caps=False); _s(k, -2.75, -1.05, yi-.98, yi, 1.6)
        k.lathe([(.3, 0), (.26, .1), (.2, .45), (.24, .5)], 8, 'wood', (-.6, .55, 0)); k.box((.62, .26, .2), (-.6, .55, .6), 'iron', b=.03); k.lathe([(.12, 0), (.02, .34)], 7, 'iron', (-.29, .55, .62), (0, 90, 0)); _s(k, -.95, -.2, .3, .8, .7)
        k.box((2.0, .7, .1), (1.75, yi-.4, .85), 'wood', b=.02); [k.box((.12, .6, .82), (1.75+s*.85, yi-.4, 0), 'wooddark', base=True, b=.01) for s in (-1, 1)]; _s(k, .75, 2.75, yi-.78, yi, .9); k.box((1.9, .05, .8), (1.75, yi-.05, 1.75), 'woodpale', b=.01); [k.box((.07, .06, .5), (1.05+.3*i, yi-.11, 1.72), 'iron', (0, 6*(i % 3-1), 0), b=.01) for i in range(5)]
        k.lathe([(.05, 0), (.06, .1), (.04, .24), (.02, .3)], 7, 'glowlamp', (2.45, yi-.4, .92)); barrel(k, (2.45, -.2, 0), .34, .85); _s(k, 2.1, 2.8, -.55, .15, .85); crate(k, (2.4, -1.35, 0), .75); _s(k, 2.0, 2.8, -1.75, -.95, .75)
    quoins(k, 6.4, 5.2, 3.2); framed(k, 6.6, 5.4, .8, 3.1, nx=4, ny=3, braces=False)
    k.grid(lambda u, v: (-3.9+7.8*u, -3.2*math.cos(math.pi*v), 3.8+2.5*math.sin(math.pi*v)), 6, 12, 'copper', .2, 'wooddark')
    for x in (-3.8, -1.3, 1.3, 3.8): k.tube([(x, -3.25*math.cos(math.pi*t/12), 3.85+2.55*math.sin(math.pi*t/12)) for t in range(13)], [.15]*13, 6, 'brass')
    for s in (-1, 1): k.prism([(-2.7, 0)]+[(-2.7*math.cos(math.pi*t/10), 2.3*math.sin(math.pi*t/10)) for t in range(1, 10)]+[(2.7, 0)], .15, 'brick', (s*3.15, 0, 3.8), (0, 0, 90))
    k.box((3.7, .5, .4), (-1, -2.68, 2.85), 'wooddark', b=.06)
    for s in (-1, 1): k.box((.4, .5, 2.8), (-1+s*1.75, -2.68, 0), 'wooddark', base=True, b=.06); k.box((1.35, .14, 2.6), (-1+s*2.5, -2.95, .05), 'wood', (0, 0, s*-18), base=True)
    k.window(.9, 1.1, (2.4, -2.62, 1.7), f=.16); chimney(k, (2.3, 1.3, 5), 4.2, 1.2); chimney(k, (.6, 1.6, 5.4), 2.6, .8)
    k.lathe([(.85, 0), (.85, .2), (.65, .2), (.65, 0)], 16, 'iron', (3.2, .2, 5.0), (0, 90, 0), caps=False); k.lathe([(.68, 0), (.68, .05)], 16, 'glowwindow', (3.2, .2, 5.0), (0, 90, 0)); [k.box(q, (3.3, .2, 5.0), 'iron', b=.01) for q in ((.1, 1.3, .08), (.1, .08, 1.3))]      # A round window. It was a gear.
    k.lathe([(.35, 0), (.28, .12), (.2, .5), (.42, .62), (.42, .8)], 6, 'iron', (1.7, -3.5, 0)); pipe(k, [(3.3, -2.3, 0), (3.3, -2.8, 2.2), (3.3, -2.9, 4.2)], .16); return k, .08

# --- East Asian -----------------------------------------------------------------
def lattice(k, w, h, loc, rot=(0, 0, 0), frame='woodred', glow='glowamber'):
    k.window(w, h, loc, rot, frame, glow, (3, 2), .13)
@asset('House_TeaPagoda', 2048)
def f():
    k = Kit(65); k.box((8, 8, .7), (0, 0, -.1), 'ruin', base=True, b=.08); steps(k, 2.4, 3, (0, -4.9, 0), rise=.2); z = .6
    xi, yi, f = room(k, 5.2, 5.2, 2.75, 'whitewash', (0, 1.6, 2.15), z=.6, zf=.02, base=0, inner='whitewash', arched=0, out=4.0, deep=.3)
    with furnish(k, f):
        for x, y in ((-1.5, -.9), (1.5, -.9), (-1.5, .8)): k.box((1.1, .9, .3), (x, y, 0), 'woodred', base=True, b=.03); k.lathe([(.06, 0), (.16, .08), (.12, .2), (.04, .24)], 8, 'glaze', (x-.2, y, .3)); [k.lathe([(.04, 0), (.06, .07)], 6, 'clothcream', (x+.2, y+q, .3)) for q in (-.2, .2)]; [k.box((.42, .42, .1), (x+s*.85, y, 0), 'clothgold', base=True, b=.03) for s in (-1, 1) if abs(x+s*.85) < 2.2]; _s(k, x-.55, x+.55, y-.45, y+.45, .35)
        counter(k, 1.1, 1.35, 1.9, .5, 'woodred', 'woodteal'); shelf(k, 1.0, yi-.2, 2.2, goods=('glaze', 'clay', 'clothcream', 'clothteal')); k.box((1.5, .05, 1.3), (-1.3, yi-.05, 1.5), 'clothcream', b=.01); k.lathe([(.36, 0), (.36, .03)], 14, 'clothred', (-1.3, yi-.09, 1.6), (90, 0, 0))
    for i, (w, h) in enumerate(((5.2, 2.8), (3.9, 2.0), (2.7, 1.7))):
        if i: k.box((w, w, h), (0, 0, z), 'whitewash', base=True)
        for sx in (-1, 1):
            for sy in (-1, 1): k.cyl(.24, h, (sx*w/2, sy*w/2, z), 'woodred', 9)
        for s in (-1, 1): k.box((w+.4, .28, .28), (0, s*w/2, z+h-.2), 'woodred', b=.05); k.box((.28, w+.4, .28), (s*w/2, 0, z+h-.2), 'woodred', b=.05)
        for a in range(4):
            with k.at(R(0, 0, a*90)):
                if i == 0 and a == 0:
                    lattice(k, 1.0, 1.7, (-1.75, -w/2-.03, z+1.35)); lattice(k, 1.0, 1.7, (1.75, -w/2-.03, z+1.35)); [leaf(k, .8, 2.13, (s*.8, -w/2+.08, z+.02), s, 'wood', 0, 'woodred') for s in (-1, 1)]; k.box((2.1, .3, .25), (0, -w/2-.05, z+2.3), 'trimgold', b=.05)
                else:
                    for x in ((-w/4, w/4) if i < 2 else (0,)): lattice(k, w*.26, h*.5, (x, -w/2-.03, z+h*.5))
        k.hip(w, w, 1.35-.1*i if i < 2 else 1.9, z+h-.1, 'tileteal', over=1.25-.15*i, lift=.65, top=.62 if i < 2 else 0, ridge=.62 if i < 2 else 0); z += h+(.95 if i < 2 else 1.75)
    k.lathe([(.35, -.3), (.4, .1), (.18, .25), (.36, .5), (.15, .7), (.28, .9), (.1, 1.1), (.03, 2.0)], 9, 'trimgold', (0, 0, z))
    for sx in (-1, 1): k.lantern((sx*3.4, -3.4, 2.75), .3, .7, 'glowfire', kind='paper')
    return k, .05
@asset('House_CourtyardHall', 2048)
def f():
    k = Kit(66); k.box((11, 6.8, .8), (0, 0, -.1), 'ruin', base=True, b=.08); steps(k, 3.4, 3, (0, -4.2, 0), rise=.23)
    with k.at(T(0, .5, 0)):
        xi, yi, f = room(k, 8.6, 4.2, 3, 'redwall', (0, 2.0, 2.4), z=.7, zf=.02, base=0, inner='whitewash', wains='woodred', arched=0, out=4.4, deep=.4, inside=(0, -.4))
        with furnish(k, f):
            k.box((3.0, 1.0, .3), (0, 1.1, 0), 'woodteal', base=True, b=.03); k.box((1.5, .7, .12), (0, 1.1, .82), 'woodred', b=.03); [k.box((.1, .6, .5), (s*.6, 1.1, .3), 'woodred', base=True, b=.01) for s in (-1, 1)]; k.box((1.6, .1, .9), (0, 1.5, .85), 'woodred', base=True, b=.03); _s(k, -1.5, 1.5, .6, 1.6, .9)
            for s in (-1, 1): table(k, s*2.5, -.1, 1.5, .8, top='woodred'); [stool(k, s*2.5+q, -.8, 'woodred') for q in (-.4, .4)]; shelf(k, s*3.2, yi-.2, 1.3, goods=('glaze', 'clothred', 'clothgold')); k.lathe([(.18, 0), (.2, .06), (.05, .12), (.05, 1.3), (.16, 1.4)], 8, 'brass', (s*1.75, 1.45, 0)); k.lathe([(.1, 0), (.14, .14), (.08, .3)], 8, 'glowlamp', (s*1.75, 1.45, 1.4))
            rug(k, 0, -.6, 2.0, 1.8, 'clothred')
        [leaf(k, 1.0, 2.38, (s*1.0, -2.02, .72), s, 'woodred', 0, 'trimgold') for s in (-1, 1)]
    for i in range(6): x = -4.6+i*1.84; k.cyl(.24, 3.1, (x, -2.6, .7), 'woodred', 9); k.lathe([(.38, 0), (.34, .22)], 9, 'ruin', (x, -2.6, .7)); k.beam((x, -2.6, 3.1), (x, -3.1, 3.6), .2, .24, 'woodteal')
    k.box((9.9, .36, .42), (0, -2.6, 3.65), 'woodteal', b=.06)
    for x in (-3.6, -1.85, 1.85, 3.6): lattice(k, 1.2, 1.8, (x, -1.63, 2.0))
    k.hip(9.4, 5.6, 2.9, 3.75, 'tilejade', over=1.15, lift=.75, ridge=.62)
    k.box((2, .2, .75), (0, -2.85, 3.5), 'woodteal', (-12, 0, 0), b=.05); k.box((1.6, .1, .45), (0, -2.98, 3.5), 'trimgold', (-12, 0, 0), b=.03)
    for x in (-2.75, 2.75): k.lantern((x, -2.85, 2.7), .3, .7, 'glowfire', kind='paper')
    return k, .05
@asset('Town_Paifang', 2048)
def f():
    k = Kit(67)
    for x, h in ((-4.6, 4.6), (-2.1, 6.4), (2.1, 6.4), (4.6, 4.6)): k.box((1.1, 1.5, 1.0), (x, 0, -.1), 'ruin', base=True, b=.1); k.cyl(.3, h, (x, 0, .8), 'woodred', 10)
    k.box((5.2, .42, .5), (0, 0, 5.2), 'woodteal', b=.06); k.box((5.2, .42, .5), (0, 0, 6.6), 'woodteal', b=.06); k.box((2.6, .3, .95), (0, -.05, 5.9), 'domeblue', b=.05); k.box((1.9, .12, .5), (0, -.24, 5.9), 'trimgold', b=.03)
    for s in (-1, 1): k.box((3.1, .4, .45), (s*3.4, 0, 4.0), 'woodteal', b=.06); k.box((3.1, .4, .4), (s*3.4, 0, 5.0), 'woodteal', b=.06); k.box((2, .2, .55), (s*3.4, 0, 4.5), 'woodred')
    k.hip(4.4, 1.2, 1.2, 7.0, 'tilejade', over=.85, lift=.5, ridge=.8, n=8)
    for s in (-1, 1):
        with k.at(T(s*3.6, 0, 0)): k.hip(2.3, 1.1, .95, 5.35, 'tilejade', over=.65, lift=.42, ridge=.7, n=8)
    for x in (-1.1, 1.1): k.lantern((x, 0, 4.4), .32, .75, 'glowfire', kind='paper')
    return k, .04
@asset('Town_MoonGate', 2048)
def f():
    k = Kit(68); n = 20; r = 1.55; c = 1.75; w = 3.4; h = 3.7
    ring = [(r*math.cos(2*math.pi*i/n-math.pi/2), c+r*math.sin(2*math.pi*i/n-math.pi/2)) for i in range(n)]
    for s in (-1, 1): k.prism([(0, 0), (s*w, 0), (s*w, h), (0, h)]+[(s*r*math.sin(math.pi*i/10), c+r*math.cos(math.pi*i/10)) for i in range(11)], .55, 'whitewash')
    V, F, U = [], [], []
    for i in range(n+1):
        a = 2*math.pi*i/n-math.pi/2
        for q, y in ((r-.05, -.42), (r+.3, -.42), (r+.3, .42), (r-.05, .42)): V.append((q*math.cos(a), y, c+q*math.sin(a)))
    for i in range(n):
        for j in range(4): F.append((i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j))
    k.add(V, F, 'ruin')
    k.grid(lambda u, v: (-w-.3+2*(w+.3)*u, -.75+.75*v, h+.0+.5*v+.12*abs(2*u-1)**3), 8, 2, 'tileslate', .16, 'woodred'); k.grid(lambda u, v: (-w-.3+2*(w+.3)*u, .75-.75*v, h+.0+.5*v+.12*abs(2*u-1)**3), 8, 2, 'tileslate', .16, 'woodred'); k.box((2*w+.8, .34, .3), (0, 0, h+.58), 'trimgold', b=.05)
    k.leaves((-3.0, -.6, .3), (.6, .4, .4), 'leaf', 60, .22); return k, .03
@asset('Town_StoneLantern', 512)
def f():
    k = Kit(69); k.lathe([(.55, -.05), (.55, .18), (.42, .3), (.2, .42), (.18, 1.05), (.45, 1.25), (.45, 1.4)], 6, 'ruin'); k.box((.5, .5, .5), (0, 0, 1.65), 'glowamber', b=.02)
    for x in (-1, 1):
        for y in (-1, 1): k.box((.14, .14, .55), (x*.26, y*.26, 1.65), 'ruin')
    k.lathe([(.85, 1.98), (.82, 1.88), (.5, 2.12), (.2, 2.3), (.16, 2.4), (.2, 2.55), (.02, 2.8)], 6, 'mossrock'); return k

# --- Persian, Central Asian, desert ------------------------------------------------
def crenel(k, w, d, z, p='adobe', n=5, s=.6):
    for sy in (-1, 1):
        for i in range(n): k.box((s, .42, .62), (-w/2+s/2+(w-s)*i/(n-1), sy*(d/2-.15), z), p, base=True, b=.06, taper=.7)
@asset('House_WindCatcher', 2048)
def f():
    k = Kit(70); xi, yi, f = room(k, 6.6, 5.2, 3.3, 'adobe', (-.6, 1.4, 2.5), inner='adobe', wains='adobe', floor='clay', arched=1.35)
    with furnish(k, f): k.box((3.2, .7, .4), (-1.3, yi-.38, 0), 'adobe', base=True, b=.05); k.box((3.1, .6, .12), (-1.3, yi-.38, .4), 'clothred', base=True, b=.04); [k.box((.5, .2, .4), (-2.4+1.1*i, yi-.16, .5), ('clothgold', 'clothteal', 'clothcream')[i], base=True, b=.07) for i in range(3)]; _s(k, -2.9, .3, yi-.75, yi, .6); rug(k, -.9, .3, 2.2, 1.5, 'clothteal'); table(k, -.9, .55, .9, .7, .42); bed(k, 2.3, 1.1, 'clothgold'); [k.lathe([(.16, 0), (.3, .3), (.28, .55), (.13, .75), (.18, .88)], 10, q, (x, y, 0)) for x, y, q in ((2.6, -1.9, 'clay'), (2.0, -2.0, 'glaze'), (-2.7, -1.9, 'clay'))]; _s(k, 1.7, 2.95, -2.25, -1.6, .9); _s(k, -3.0, -2.4, -2.2, -1.6, .9)
    k.box((6.7, 5.3, .35), (0, 0, 3.35), 'warmblock', b=.08); crenel(k, 6.4, 5.1, 3.5, n=6)
    k.box((3.2, 3.4, 2.2), (-1.5, .7, 3.3), 'adobe', base=True, b=.1, taper=.96); k.box((3.4, 3.6, .3), (-1.5, .7, 5.5), 'warmblock', b=.08)
    with k.at(T(1.7, 1.0, 3.3)):
        k.box((1.9, 1.9, 3.6), (0, 0, 0), 'adobe', base=True, b=.1, taper=.92); k.box((2.1, 2.1, .3), (0, 0, 3.6), 'warmblock', b=.08)
        for a in range(4):
            with k.at(R(0, 0, a*90)):
                for x in (-.55, 0, .55): k.box((.3, .2, 1.5), (x, -.92, 3.8), 'wooddark', base=True)
        for x in (-.85, .85):
            for y in (-.85, .85): k.box((.4, .4, 1.6), (x, y, 3.75), 'adobe', base=True)
        k.box((2.3, 2.3, .4), (0, 0, 5.45), 'domeblue', b=.1); k.dome(.8, 5.6, 'domeblue', n=12)
    k.arch(1.4, 2.5, .2, 'domeblue', None, .3, (-.6, -2.62, 0), point=1.35, fill=None); leaf(k, 1.4, 2.34, (-1.3, -2.5, .15), -1, 'woodteal', 1.35, 'brass'); k.box((1.9, .5, .16), (-.6, -2.8, .07), 'warmblock', b=.04)
    for x in (-2.4, 1.4, 2.5): k.arch(.6, 1.2, .16, 'warmblock', 'glowamber', .16, (x, -2.6, 1.3), point=1.4)
    k.arch(.7, 1.2, .16, 'domeblue', 'glowamber', .16, (-1.5, -1.0, 3.9), point=1.4)
    k.grid(lambda u, v: (-2.0+2.8*u, -2.55-1.6*v, 3.1-.55*v-.12*math.sin(u*math.pi)), 4, 3, 'clothred', .07)
    for x in (-1.95, .75): k.beam((x, -4.05, 0), (x, -4.05, 2.6), .14, .14, 'wood')
    for i in range(6): k.beam((-2.9+i*1.15, -2.9, 2.95), (-2.9+i*1.15, -2.3, 2.95), .18, .18, 'wood', round_=7)
    return k, .08
@asset('House_DomedBazaar', 2048)
def f():
    k = Kit(71); xi, yi, f = room(k, 9, 7, 3.45, 'warmblock', (0, 1.5, 2.6), inner='plaster', wains='domeblue', floor='paving', arched=0, out=2.6, deep=.85)
    with furnish(k, f):
        for s, c in ((-1, 'clothred'), (1, 'clothteal')): counter(k, s*2.4, .6, 2.2, .7, 'woodteal' if s < 0 else 'woodred'); shelf(k, s*2.6, yi-.2, 2.6, goods=('clothred', 'clothgold', 'clothteal', 'glaze', 'clay')); [k.box((.3, .9, .3), (s*(xi-.35), -1.9+.36*i, .15), ('clothgold', c, 'clothviolet', 'clothcream')[i], (0, 0, 90), b=.1) for i in range(4)]; _s(k, *sorted((s*xi, s*(xi-.9))), -2.1, -.6, .4)
        sacks(k, -1.7, -2.3); sacks(k, 1.4, -2.3); k.box((1.3, 1.3, .35), (0, 2.0, 0), 'domeblue', base=True, b=.04); [k.lathe([(.14, 0), (.26, .3), (.22, .5), (.1, .65), (.15, .75)], 9, q, (a, 2.0+b, .35)) for a, b, q in ((-.3, .1, 'clay'), (.3, .2, 'glaze'), (0, -.3, 'brass'))]; _s(k, -.65, .65, 1.35, 2.65, 1.0); rug(k, 0, -.4, 1.9, 2.6, 'clothviolet')
    k.box((9.3, 7.3, .4), (0, 0, 3.6), 'domeblue', b=.08); k.lathe([(2.9, 3.7), (2.9, 4.7), (3.05, 4.9)], 16, 'warmblock'); k.dome(2.85, 4.85, 'domeblue', 1.1, 1.3, 24)
    for x, y in ((-3.4, -2.4), (3.4, -2.4), (-3.4, 2.4), (3.4, 2.4)): k.lathe([(.95, 0), (.95, .5)], 10, 'warmblock', (x, y, 3.75)); k.dome(.9, 4.2, 'domeblue', 1.08, 1.25, 14, loc=(x, y))
    [k.box((1.15, .72, 5.0), (s*1.325, -3.74, 0), 'warmblock', base=True, b=.06) for s in (-1, 1)]; k.box((1.52, .7, 2.42), (0, -3.74, 2.58), 'warmblock', base=True, b=.02); k.box((1.7, 1.0, .16), (0, -3.95, .065), 'paving', b=.04); k.box((4.1, 1.4, .35), (0, -3.5, 5.0), 'domeblue', b=.08); k.arch(2.3, 4.0, .3, 'domeblue', None, .4, (0, -4.02, 0), point=1.3, fill=None); k.arch(1.4, 2.5, .2, 'trimgold', None, .14, (0, -4.12, 0), point=1.3, fill=None); [leaf(k, .74, 2.42, (s*.74, -3.42, .15), s, 'woodteal', 0, 'trimgold') for s in (-1, 1)]
    for x in (-3.3, 3.3): k.arch(1.3, 2.5, .3, 'domeblue', 'glowamber', .22, (x, -3.5, .3), point=1.35)
    
    for i in range(3): k.grid(lambda u, v, i=i: (-4.4+i*3.2+(2.4 if i != 1 else 0)*u, -3.55-1.7*v, 3.2-.75*v), 3, 3, ('clothred', 'clothgold', 'clothteal')[i], .08) if i != 1 else None
    for x, p in ((-4.2, 'clay'), (4.2, 'glaze')): k.lathe([(.25, 0), (.5, .5), (.45, .75), (.22, 1.0), (.32, 1.2)], 11, p, (x, -4.3, 0))
    return k, .05
@asset('House_Yurt', 2048)
def f():
    k = Kit(72); ri, yf, f = round_room(k, [(2.62, -.05), (2.65, .1), (2.6, 2.22)], 2.5, 2.2, 'clothcream', (1.25, 1.98), 18, inner='clothcream', floor='clothviolet', front=2.68, gap=2)
    with furnish(k, f): bed(k, 1.6, .5, 'clothgold', .9, 1.8); k.box((1.5, .6, .4), (-1.4, 1.05, 0), 'woodred', (0, 0, 38), base=True, b=.03); k.box((1.4, .5, .14), (-1.4, 1.05, .4), 'clothteal', (0, 0, 38), base=True, b=.04); cases(k, 0, 1.85, .7); k.lathe([(.32, 0), (.36, .1), (.36, .6), (.2, .75)], 10, 'iron', (0, .35, 0)); k.cyl(.07, 2.6, (0, .35, .7), 'iron', 7); k.box((.22, .04, .16), (0, .0, .32), 'glowember', b=.005); _s(k, -.4, .4, -.02, .75, .8); _s(k, -2.0, -.9, .6, 1.5, .5); rug(k, -.1, -.95, 1.6, 1.0)
    k.stack[-1] = T(0, 0, .3); k.lathe([(2.85, 1.72), (2.8, 1.85), (2.2, 2.6), (1.25, 3.25), (.62, 3.5)], 18, 'clothcream', caps=False); k.lathe([(.62, 3.45), (.72, 3.5), (.66, 3.75), (.3, 3.95), (.05, 4.0)], 12, 'woodred')
    for i in range(12): a = i*math.pi/6; P = [(2.86, 1.8), (2.26, 2.62), (1.3, 3.29), (.66, 3.56)]; k.tube([(r*math.cos(a), r*math.sin(a), z+.04) for r, z in P], [.06]*4, 5, 'clothred')
    k.stack[-1] = T()
    for z, p in ((.35, 'clothred'), (1.6, 'clothteal')):          # Bands round the felt, open at the door.
        A = [-math.pi/2+(.42+i*(2*math.pi-.84)/16) for i in range(17)]; V = [(q*math.cos(a), q*math.sin(a), h) for q, h in ((2.68, z), (2.71, z+.17), (2.68, z+.34)) for a in A]; k.add(V, [(j*17+i, j*17+i+1, (j+1)*17+i+1, (j+1)*17+i) for j in range(2) for i in range(16)], p)
    leaf(k, 1.25, 1.96, (-.625, -2.5, .15-.13), -1, 'woodteal', 0, 'trimgold'); [k.box((.18, .3, 2.14), (s*.72, -2.7, 0), 'woodred', base=True) for s in (-1, 1)]; k.box((1.8, .34, .2), (0, -2.7, 2.12), 'woodred')
    k.stack[-1] = T(0, 0, .2); k.grid(lambda u, v: (-1.1+2.2*u, -2.55-1.1*v, 2.25-.25*v-.1*math.sin(math.pi*u)), 4, 3, 'clothgold', .06)
    for x in (-1.05, 1.05): k.beam((x, -3.6, -.2), (x, -3.6, 2.05), .14, .14, 'woodred')
    k.lathe([(.12, 0), (.12, 1.3), (.2, 1.35), (.05, 1.7)], 7, 'iron', (.9, .9, 3.0)); k.stack[-1] = T(); k.grid(lambda u, v: (-.9+1.8*u, -3.0-1.8*v, .03), 2, 2, 'clothviolet', .03); return k, .06
@asset('House_CliffShrine', 2048)
def f():
    k = Kit(73)                                            # South Asian stepped tower.
    for i in range(3): k.box((6.4-i*.8, 6.4-i*.8, .45), (0, 0, -.1+i*.4), 'sandstone', base=True, b=.08)
    steps(k, 1.9, 5, (0, -4.1, 0), p='sandstone2', rise=.23); xi, yi, f = room(k, 3.4, 3.4, 2.55, 'sandstone2', (0, 1.25, 2.05), z=1.15, zf=.02, base=.05, inner='sandstone', wains='sandstone2', floor='paving', arched=1.3, out=3.6, deep=.35, inside=(0, -.45))
    with furnish(k, f): k.box((1.5, .6, .6), (0, 1.1, 0), 'ruin', base=True, b=.05); k.box((1.6, .7, .1), (0, 1.08, .64), 'trimgold', b=.03); _s(k, -.8, .8, .75, 1.44, .7); [k.lathe([(.05, 0), (.05, .16), (.015, .3)], 6, q, (x, .95, .69)) for x, q in ((-.62, 'clothcream'), (.62, 'clothcream'))]; [k.lathe([(.04, 0), (.05, .05), (.01, .16)], 6, 'glowlamp', (x, .95, .9)) for x in (-.62, .62)]; [k.box((.5, .5, .1), (s*.85, -.2, 0), 'clothred', base=True, b=.03) for s in (-1, 1)]
    k.lathe([(2.35, 3.6), (2.4, 3.95), (2.1, 4.05), (2.15, 4.9), (1.95, 5.0), (1.95, 5.8), (1.65, 5.9), (1.6, 6.7), (1.25, 6.8), (1.15, 7.4), (.75, 7.6)], 8, 'sandstone', a0=22.5); k.lathe([(.8, 7.5), (1.0, 7.75), (.8, 8.0)], 14, 'trimgold', flute=.12); k.lathe([(.3, 8.0), (.42, 8.25), (.15, 8.5), (.03, 9.2)], 9, 'trimgold')
    for a in range(4):
        with k.at(R(0, 0, a*90)): k.arch(1.25 if a == 0 else 1.0, 2.1 if a == 0 else 1.8, .3, 'trimgold' if a == 0 else 'sandstone', None, .2 if a == 0 else .28, (0, -1.72, 1.1), point=1.3, fill=None if a == 0 else 'wooddark'); k.arch(.55, .8, .3, 'sandstone', 'glowamber', .16, (0, -2.05, 4.0), point=1.3)
    for x in (-2.5, 2.5): k.lathe([(.4, 0), (.3, .2), (.28, 1.1), (.45, 1.25), (.5, 1.45), (.3, 1.4)], 9, 'sandstone', (x, -2.5, .3)); k.lathe([(.32, 0), (.38, .2), (.16, .5), (.02, .95)], 7, 'glowfire', (x, -2.5, 1.65))
    return k, .05

# --- the railway -------------------------------------------------------------------
@asset('Rail_StationHall', 2048)
def f():
    k = Kit(74)                                            # Platform top is level with the train deck, 4.4 m.
    k.box((16, 6.5, 4.4), (0, 0, -.1), 'stoneblock', base=True, b=.1); k.box((16.3, 6.8, .3), (0, 0, 4.25), 'ruin', b=.08); k.box((16.3, .4, .16), (0, -3.2, 4.46), 'trimgold', b=.04)
    for x in (-6, -2, 2, 6): k.arch(2.4, 3.2, .5, 'ruin', None, .35, (x, -3.1, 0), fill='barkblack')
    for x in (-6.8, -2.3, 2.3, 6.8):
        for y in (-1.9, 2.4): k.box((.5, .5, .5), (x, y, 4.35), 'ruin', base=True); k.cyl(.2, 3.0, (x, y, 4.8), 'woodred', 9); k.beam((x, y, 7), (x+(.8 if x < 0 else -.8), y, 7.8), .2, .2, 'woodred')
    k.box((14.6, .35, .4), (0, -1.9, 7.8), 'wooddark', b=.05); k.box((14.6, .35, .4), (0, 2.4, 7.8), 'wooddark', b=.05)
    with k.at(T(0, .25, 0)): k.hip(14.2, 4.6, 2.1, 7.9, 'tilegold', over=1.0, lift=.6, ridge=.75)
    with k.at(T(0, .6, 9.2)):
        k.box((2.6, 2.6, 2.6), (0, 0, 0), 'plaster', base=True, b=.06)
        for a in range(4):
            with k.at(R(0, 0, a*90)): k.lathe([(.95, 0), (.95, .12)], 18, 'brass', (0, -1.3, 1.5), (90, 0, 0)); k.lathe([(.76, 0), (.76, .06)], 18, 'glowlamp', (0, -1.4, 1.5), (90, 0, 0)); k.beam((0, -1.48, 1.5), (0, -1.48, 2.1), .1, .06, 'wooddark'); k.beam((0, -1.48, 1.5), (.38, -1.48, 1.35), .1, .06, 'wooddark')
        k.dome(1.65, 2.55, 'copper', 1.08, 1.25, 14)
    lattice(k, 1.25, 1.0, (-.65, .58, 5.75)); k.box((1.6, .34, .08), (-.65, .45, 5.2), 'woodpale', b=.02)
    with k.at(T(0, 1.6, 0)):
        xi, yi, f = room(k, 3.2, 2, 2.55, 'redwall', (.8, 1.1, 2.1), z=4.4, zf=.02, base=.05, t=.16, arched=0, out=1.5, foot=4.4, only=(.35, .35, 99), inside=(.75, .05), deep=.3)
        leaf(k, 1.1, 2.06, (1.35, -.92, 4.42), 1, 'woodteal', 0, 'brass'); [k.box((.12, .2, 2.16), (.8+s*.6, -1.02, 4.4), 'wooddark', base=True, b=.02) for s in (-1, 1)]; k.box((1.42, .22, .14), (.8, -1.02, 6.55), 'wooddark', b=.02)
        with furnish(k, f): k.box((1.4, .4, .08), (-.65, -.55, .82), 'woodpale', b=.01); k.box((1.3, .3, .8), (-.65, -.55, 0), 'wood', base=True, b=.01); stool(k, -.65, .05); shelf(k, -.6, yi-.19, 1.5, goods=('ticket', 'clothcream', 'clothred')); _s(k, -1.4, .08, -.8, -.33, .9)
    for x in (-4.5, 4.5): k.lantern((x, -1.9, 7.1), .32, .75, 'glowfire', kind='paper'); k.box((2.2, .7, .16), (x, .9, 4.85), 'wood'); k.box((.2, .6, .5), (x-.8, .9, 4.35), 'iron', base=True); k.box((.2, .6, .5), (x+.8, .9, 4.35), 'iron', base=True)
    return k, .03
@asset('Rail_PlatformStairs')
def f():
    k = Kit(140); n, rise, run, w = 18, 4.4/18, .38, 2.6; L = n*run      # Climbs to the platform of Rail_StationHall. The top step ends at y = 0.
    steps(k, w, n, (0, -L/2, 0), 0, 'ruin', rise, run)
    for s in (-1, 1):
        k.prism([(0, -.1), (L+.1, -.1), (L+.1, .5), (0, 4.4+.5)], .34, 'stoneblock', (s*(w/2+.15), 0, 0), (0, 0, -90))
        k.beam((s*(w/2+.15), 0, 4.94), (s*(w/2+.15), -L-.1, .54), .44, .14, 'ruin')
        k.box((.62, .62, 1.35), (s*(w/2+.15), -L-.3, -.1), 'ruin', base=True, b=.07); k.lantern((s*(w/2+.15), -L-.3, 1.5), .24, .5)
    return k, .03
@asset('Rail_BoardingBridge')
def f():
    k = Kit(141); L = 2.75                                 # Hinged at y = 0 on the platform edge. The far end rests on the train's deck.
    for i in range(8): k.box((1.36, L/8-.03, .1), (0, -L*(i+.5)/8, -.05), 'wood', b=.02)
    k.box((1.36, .62, .07), (0, .3, -.09), 'iron', (-14, 0, 0), b=.02); k.box((1.36, .14, .13), (0, -L+.05, -.05), 'iron', b=.03); k.cyl(.09, 1.7, (-.85, .02, -.08), 'brass', 8, rot=(0, 90, 0))
    for s in (-1, 1):
        k.box((.12, L, .16), (s*.68, -L/2, -.06), 'iron', b=.03); k.beam((s*.7, -.1, .95), (s*.7, -L+.12, .95), .09, .09, 'brass')
        for y in (-.1, -L/2, -L+.12): k.beam((s*.7, y, 0), (s*.7, y, .95), .08, .08, 'iron')
        k.beam((s*.7, -.1, .5), (s*.7, -L+.12, .5), .06, .06, 'iron')
    return k
@asset('Rail_TownGate', 2048)
def f():
    k = Kit(75); cw, ch = 16.4, 9.4                        # Clear opening for the train: 16 wide, 9 high.
    for s in (-1, 1):
        with k.at(T(s*(cw/2+2.3), 0, 0)):
            k.box((4.6, 5.2, 11), (0, 0, -.1), 'stoneblock', base=True, b=.12, taper=.93); k.box((5, 5.6, .6), (0, 0, 10.9), 'ruin', b=.1)
            for i in range(4): k.box((.8, .7, .9), (-1.9+i*1.27, -2.35, 11.2), 'ruin', base=True, b=.08); k.box((.8, .7, .9), (-1.9+i*1.27, 2.35, 11.2), 'ruin', base=True, b=.08)
            k.box((3.2, 3.6, 2), (0, 0, 11.1), 'plaster', base=True); k.hip(3.2, 3.6, 2.6, 13.0, 'tileslate', over=.95, lift=.5, ridge=.0, trim='wooddark', cap='trimgold')
            k.arch(1.0, 2.6, .3, 'ruin', 'glowamber', .28, (0, -2.5, 6.6), point=1.4); k.grid(lambda u, v: (-.8+1.6*u, -2.72-.08*math.sin(v*5), 6.0-3.6*v+(.5*abs(u-.5)*2 if v == 1 else 0)), 2, 6, 'clothred', .06); k.lathe([(.42, 0), (.42, .08)], 12, 'trimgold', (0, -2.78, 4.6), (90, 0, 0)); k.box((5.2, 5.8, 1.2), (0, 0, -.1), 'ruin', base=True, b=.12)
    n = 14; A = [(-(cw/2)*math.cos(math.pi*i/n), 5.2+(ch-5.2)*math.sin(math.pi*i/n)**.75) for i in range(n+1)]
    k.prism([(-cw/2-.4, 11), (cw/2+.4, 11)]+[(cw/2+.4, 5.0)]+A[::-1]+[(-cw/2-.4, 5.0)], 3.0, 'stoneblock')
    for i in range(n): a, b = Vector((A[i][0], 0, A[i][1])), Vector((A[i+1][0], 0, A[i+1][1])); m = (a+b)/2; d = b-a; k.box((d.length+.05, 3.5, .7 if i not in (6, 7) else 1.0), (m.x, 0, m.z+.15), 'ruin', (0, -math.degrees(math.atan2(d.z, d.x)), 0), b=.08)
    k.box((cw+.8, 3.4, .4), (0, 0, 11.1), 'ruin', b=.08)
    for i in range(9): k.box((.9, .6, .9), (-7.2+i*1.8, -1.35, 11.2), 'ruin', base=True, b=.08)
    k.lathe([(1.25, 0), (1.25, .3)], 16, 'brass', (0, -1.6, 10.4), (90, 0, 0)); k.lathe([(.95, 0), (.95, .1)], 16, 'glowteal', (0, -1.88, 10.4), (90, 0, 0)); return k, .04
@asset('Rail_CoalHopper', 2048)
def f():
    k = Kit(76)                                            # Chute hangs over the train's fuel hatch.
    for x in (-1.9, 1.9):
        for y in (-1.6, 1.6): k.beam((x*1.25, y*1.25, -.1), (x, y, 6.4), .34, .34, 'wooddark', b=.05)
        k.beam((x*1.2, -2, 1), (x, 1.7, 5.4), .22, .22, 'wood'); k.beam((x*1.2, 2, 1), (x, -1.7, 5.4), .22, .22, 'wood')
    for z in (3.2, 6.3): k.box((4.6, 4, .32), (0, 0, z), 'wooddark', b=.05)
    k.lathe([(.7, 4.6), (2.6, 6.8), (2.7, 9.0), (2.9, 9.05), (2.9, 9.35), (2.55, 9.35), (2.5, 8.9)], 4, 'rust', a0=45, caps=False); 
    for z in (7.2, 8.4): k.lathe([(2.78, z), (2.86, z+.13), (2.78, z+.26)], 4, 'iron', a0=45, caps=False)
    for i in range(18): a, r = i*2.4, .3+.075*i; P, F = rock(.55, 300+i, 10, detail=2, cut=(.55, .8)); k.add([tuple(p+[r*math.cos(a), r*math.sin(a), 9.25-.1*r+.3*(i < 6)]) for p in P], F, 'coal')
    k.beam((0, -.4, 5.4), (0, -3.6, 4.9), 1.0, .9, 'iron', b=.08); k.box((1.35, .5, 1.1), (0, -3.5, 4.95), 'brass', b=.06); k.lathe([(.45, 0), (.45, .12)], 10, 'glowfire', (0, -3.75, 4.95), (90, 0, 0))
    for i in range(9): k.box((.9, .16, .16), (2.75, 0, .5+i*.65), 'iron', (0, 0, 90), b=.03)
    for s in (-1, 1): k.beam((2.75, s*.48, 0), (2.75, s*.48, 6.6), .16, .16, 'iron')
    return k, .06
@asset('Rail_WaterTower', 2048)
def f():
    k = Kit(77)
    for i in range(6): a = i*math.pi/3; k.beam((2.1*math.cos(a), 2.1*math.sin(a), -.1), (1.6*math.cos(a), 1.6*math.sin(a), 5.2), .3, .3, 'wooddark', b=.05); b = a+math.pi/3; k.beam((2.0*math.cos(a), 2.0*math.sin(a), .8), (1.65*math.cos(b), 1.65*math.sin(b), 4.7), .16, .16, 'iron')
    k.lathe([(2.3, 5.1), (2.35, 5.4)], 14, 'wooddark'); k.lathe([(1.95, 5.4), (2.08, 6.6), (1.95, 8.4)], 14, 'wood')
    for z in (5.8, 6.8, 7.8): k.lathe([(2.1, z), (2.16, z+.1), (2.1, z+.22)], 14, 'brass', caps=False)
    k.lathe([(2.5, 8.25), (2.5, 8.4), (1.4, 9.2), (.3, 10.1), (.05, 10.3)], 14, 'copper'); k.lathe([(.1, 0), (.26, .2), (.08, .42), (.02, .9)], 8, 'trimgold', (0, 0, 10.15))
    pipe(k, [(0, -1.8, 5.7), (0, -2.9, 5.6), (0, -3.7, 5.0), (0, -3.7, 4.1)], .24); k.lathe([(.4, 0), (.28, .4)], 10, 'brass', (0, -3.7, 3.75)); k.box((.3, .12, 1.9), (0, -2.05, 5.9), 'glowteal', base=True); return k, .06

# --- town structures ------------------------------------------------------------
@asset('Town_Well')
def f():
    k = Kit(78); k.lathe([(1.25, -.05), (1.25, .15), (1.1, .2), (1.1, .9), (1.22, .95), (1.22, 1.15), (.85, 1.15), (.85, .7)], 14, 'stoneblock', caps=False); k.lathe([(.88, 0), (.88, .04)], 14, 'water', (0, 0, .75))
    for x in (-1.05, 1.05): k.box((.26, .26, 2.9), (x, 0, 0), 'wooddark', base=True, b=.04)
    k.cyl(.17, 2.3, (-1.15, 0, 2.2), 'wood', 8, rot=(0, 90, 0)); k.tube([(0, 0, 2.2), (0, 0, 1.5)], [.045]*2, 5, 'clothcream'); k.lathe([(.18, 0), (.25, .35)], 9, 'wood', (0, 0, 1.15)); k.gable(2.4, 1.9, 1.0, 2.75, 'tilered', over=.35, thick=.18, sag=.1); return k, .06
@asset('Town_Fountain')
def f():
    k = Kit(79); k.lathe([(2.3, -.05), (2.3, .3), (2.1, .35), (2.1, .75), (2.3, .8), (2.3, 1.0), (1.8, 1.0), (1.8, .5)], 8, 'ruin', caps=False); k.lathe([(1.85, 0), (1.85, .04)], 8, 'water', (0, 0, .78)); k.lathe([(.55, .5), (.35, 1.0), (.3, 1.7), (1.05, 2.1), (1.1, 2.3), (.85, 2.3), (.8, 2.15)], 10, 'ruin', caps=False); k.lathe([(.9, 0), (.9, .04)], 10, 'water', (0, 0, 2.2)); k.lathe([(.24, 2.1), (.18, 2.6), (.4, 2.75), (.36, 2.9), (.1, 3.0)], 8, 'ruin'); k.lathe([(.22, 0), (.3, .4), (.01, 1.0)], 6, 'glowteal', (0, 0, 2.95))
    for i in range(4): a = i*math.pi/2+.785; k.tube([(1.0*math.cos(a), 1.0*math.sin(a), 2.25), (1.25*math.cos(a), 1.25*math.sin(a), 1.9), (1.32*math.cos(a), 1.32*math.sin(a), .8)], [.1, .08, .11], 6, 'water')
    return k, .03
def stall(sd, cloth, trim, goods):
    k = Kit(sd)
    for x in (-1.6, 1.6): k.beam((x, -1.1, 0), (x, -1.1, 2.1), .17, .17, trim); k.beam((x, 1.1, 0), (x, 1.1, 2.82), .17, .17, trim)
    n = 6
    for i in range(n): k.grid(lambda u, v, i=i: (-1.95+3.9*(i+u)/n, 1.35-2.95*v, 3.1-.85*v-.16*math.sin(math.pi*v)-(.0 if v < 1 else .0)), 1, 4, cloth if i % 2 else 'clothcream', .08); k.prism([(-1.95+3.9*i/n, 2.2), (-1.95+3.9*(i+1)/n, 2.2), (-1.95+3.9*(i+.5)/n, 1.85)], .07, cloth if i % 2 else 'clothcream', (0, -1.6, .05))
    k.box((3.3, 1.0, .18), (0, -.75, .95), 'woodpale', b=.04); k.box((3.1, .8, .9), (0, -.75, 0), trim, base=True); goods(k); crate(k, (2.3, -.5, 0), .75, 15); return k, .05
def fruit(k):
    for i, p in enumerate(('petal', 'clothgold', 'leaf')):
        x = -1.05+i*1.05; k.box((.9, .75, .2), (x, -.75, 1.12), 'wood')
        for j in range(7): k.lathe([(.05, -.12), (.15, 0), (.05, .13)], 7, p, (x-.28+.28*(j % 3), -.98+.24*(j//3), 1.32))
def wares(k):
    for i, (p, r, h) in enumerate((('glaze', .22, .55), ('clay', .26, .45), ('brass', .18, .6), ('glaze', .2, .4))): k.lathe([(r*.6, 0), (r, h*.45), (r*.5, h*.8), (r*.65, h)], 10, p, (-1.15+i*.75, -.75, 1.04))
    k.lantern((0, -1.2, 1.75), .2, .5, 'glowfire', kind='paper')
@asset('Town_StallFruit')
def f(): return stall(80, 'clothred', 'wooddark', fruit)
@asset('Town_StallWares')
def f(): return stall(81, 'clothteal', 'woodred', wares)
@asset('Town_StreetLamp', 512)
def f():
    k = Kit(82); k.lathe([(.42, -.05), (.42, .2), (.28, .32), (.22, .8), (.13, .95), (.11, 3.5), (.2, 3.6)], 8, 'iron'); k.beam((-.1, 0, 3.4), (1.05, 0, 3.75), .13, .13, 'iron'); k.beam((.05, 0, 2.7), (.7, 0, 3.6), .1, .1, 'iron'); k.lantern((.9, 0, 3.1), .34, .85); k.lathe([(.1, 0), (.18, .15), (.03, .5)], 7, 'brass', (0, 0, 3.55)); return k, .04
@asset('Town_LanternString', 512)
def f():
    k = Kit(83)
    for x in (-3, 3): k.beam((x, 0, -.1), (x*1.03, 0, 3.9), .2, .2, 'woodred', round_=8); k.lathe([(.35, 0), (.3, .3)], 8, 'ruin', (x, 0, 0))
    z = lambda x: 3.75-.9*(1-(x/3)**2); X = [-3+6*i/12 for i in range(13)]; k.tube([(x, 0, z(x)) for x in X], [.04]*13, 5, 'barkblack')
    for i, x in enumerate((-2.2, -1.1, 0, 1.1, 2.2)): k.lantern((x, 0, z(x)-.48), .3, .62, ('glowfire', 'glowamber')[i % 2], kind='paper')
    return k
@asset('Town_SignPost', 512)
def f():
    k = Kit(84); k.box((.26, .26, 3.1), (0, 0, -.1), 'wooddark', base=True, b=.05)
    for z, a, p, s in ((2.6, 12, 'woodpale', 1), (2.05, -18, 'woodred', -1), (1.5, 30, 'woodteal', 1)):
        with k.at(T(0, -.12, z)@R(0, 0, a)): k.prism([(-.35*s, -.22), (1.1*s, -.22), (1.45*s, 0), (1.1*s, .22), (-.35*s, .22)], .13, p)
    k.lathe([(.22, 0), (.1, .3), (.02, .4)], 4, 'brass', (0, 0, 2.98), a0=45); stone(k, .35, 200, 'mossrock', 180, pos=(.35, -.2, 0)); return k, .05
@asset('Town_FootBridge', 2048)
def f():
    k = Kit(85); g = lambda x: 1.7*(1-(x/4.6)**2); n = 11
    for i in range(n): x = -4.4+8.8*(i+.5)/n; sl = math.degrees(math.atan(1.7*2*x/4.6**2)); k.box((.77, 2.5, .22), (x, 0, g(x)+.1), 'wood', (0, sl, 0), b=.05)
    for y in (-1.15, 1.15):
        k.tube([(x, y, g(x)-.12) for x in [-4.6+9.2*i/12 for i in range(13)]], [.2]*13, 6, 'woodred'); k.tube([(x, y, g(x)+1.05) for x in [-4.6+9.2*i/12 for i in range(13)]], [.12]*13, 6, 'woodred')
        for i in range(7): x = -4.5+1.5*i; k.box((.24, .24, 1.35), (x, y, g(x)-.1), 'woodred', base=True, b=.04); k.lathe([(.12, 0), (.2, .12), (.04, .36)], 7, 'trimgold', (x, y, g(x)+1.22))
    return k, .03
@asset('Town_WallSegment', 2048)
def f():
    k = Kit(86); k.box((6, 1.2, 3.2), (0, 0, -.1), 'stoneblock', base=True, b=.08, taper=.96); k.box((6.1, 1.6, .3), (0, 0, 3.2), 'ruin', b=.06)
    for i in range(4): k.box((.8, .5, .8), (-2.4+i*1.6, -.5, 3.3), 'ruin', base=True, b=.07)
    k.box((.8, 1.7, 3.0), (-2.7, 0, -.1), 'ruin', base=True, b=.08, taper=.85); k.box((.8, 1.7, 3.0), (2.7, 0, -.1), 'ruin', base=True, b=.08, taper=.85); k.leaves((.8, -.62, 1.3), (.9, .18, 1.1), 'leaf', 80, .24); return k, .05
@asset('Town_Windmill', 2048)
def f():
    k = Kit(87); k.lathe([(2.054, 2.6), (1.5, 6.2), (1.65, 6.4)], 10, 'plaster'); ri, yf, f = round_room(k, [(2.5, -.1), (2.4, .4), (2.054, 2.62)], 1.75, 2.6, 'plaster', (1.2, 2.1), 10, front=2.45, gap=2, inside=(0, -1.0)); k.add([(q*math.cos(a), q*math.sin(a), z) for q, z in ((2.56, -.1), (2.5, .95), (2.3, 1.0)) for a in [-math.pi/2+math.pi*(.2+i*.2) for i in range(9)]], [(j*9+i, j*9+i+1, (j+1)*9+i+1, (j+1)*9+i) for j in range(2) for i in range(8)], 'stoneblock'); stone_door(k, 1.2, 2.1, (0, -2.47, 0)); k.box((3.1, 1.2, .16), (0, -2.0, 2.62), 'ruin', b=.04)
    with furnish(k, f): k.lathe([(.6, 0), (.62, .1), (.62, .5), (.5, .55)], 12, 'ruin', (0, .55, 0)); k.lathe([(.52, .55), (.54, .6), (.54, .8), (.1, .84)], 12, 'mossrock', (0, .55, 0)); k.cyl(.09, 1.8, (0, .55, .8), 'wooddark', 8); _s(k, -.6, .6, -.05, 1.15, .85); sacks(k, -1.2, -.2); sacks(k, .85, -.35)
    k.lathe([(1.95, 6.3), (1.9, 6.55), (1.3, 7.6), (.4, 8.5), (.05, 8.7)], 10, 'tilered')
    for z, a in ((3.6, -90), (4.6, -40)): q = math.radians(a); r = 2.45-z*.155; k.arch(.6, 1.0, .25, 'wooddark', 'glowamber', .14, (r*math.cos(q), r*math.sin(q), z), (0, 0, a+90))
    k.cyl(.24, 1.7, (0, -1.2, 6.7), 'wooddark', 9, rot=(90, 0, 0))
    for i in range(4):
        with k.at(T(0, -2.75, 6.7)@R(0, 38+90*i, 0)): k.box((.2, .2, 4.2), (0, 0, 0), 'wooddark', base=True); k.box((1.15, .08, 3.1), (.55, -.02, .95), ('clothred', 'clothcream')[i % 2], base=True); k.box((1.25, .15, .14), (.55, 0, .95), 'wooddark'); k.box((1.25, .15, .14), (.55, 0, 4.05), 'wooddark'); k.box((.14, .15, 3.2), (1.12, 0, .9), 'wooddark', base=True)
    k.lathe([(.42, 0), (.3, .35), (.05, .5)], 9, 'brass', (0, -2.8, 6.7), (90, 0, 0)); return k, .07
@asset('Town_Fence', 512)
def f():
    k = Kit(88)
    for i in range(4): k.box((.22, .22, 1.35+.12*(i % 2)), (-2.4+1.6*i, 0, -.1), 'wooddark', (0, k.u(-4, 4), 0), base=True, b=.05, taper=.75)
    for z in (.5, .98): k.box((5.2, .14, .24), (0, -.14, z), 'wood', (0, k.u(-2, 2), 0), b=.04)
    return k, .06
@asset('Town_Banner', 512)
def f():
    k = Kit(89); k.box((.8, .8, .35), (0, 0, -.05), 'ruin', base=True, b=.06); k.cyl(.12, 5, (0, 0, .2), 'wooddark', 8); k.beam((-.85, -.05, 4.7), (.85, -.05, 4.7), .15, .15, 'wooddark'); k.lathe([(.1, 0), (.26, .25), (.02, .85)], 6, 'trimgold', (0, 0, 5.1))
    k.grid(lambda u, v: (-.72+1.44*u, -.16-.12*math.sin(v*4), 4.65-3.0*v-(.45*(1-abs(2*u-1)) if v == 1 else 0)), 4, 7, 'clothviolet', .06); k.lathe([(.4, 0), (.4, .06)], 14, 'trimgold', (0, -.24, 3.55), (90, 0, 0)); k.lathe([(.24, 0), (.24, .05)], 6, 'glowteal', (0, -.31, 3.55), (90, 0, 0)); return k
@asset('Town_Brazier', 512)
def f():
    k = Kit(90)
    for i in range(3): a = i*2.094; k.beam((.55*math.cos(a), .55*math.sin(a), -.03), (.28*math.cos(a), .28*math.sin(a), 1.0), .13, .13, 'iron')
    k.lathe([(.2, .75), (.6, 1.0), (.72, 1.3), (.6, 1.3), (.5, 1.15)], 10, 'iron', caps=False); k.lathe([(.55, 0), (.4, .1)], 9, 'coal', (0, 0, 1.15))
    for x, y, h, r in ((0, 0, 1.0, .3), (.22, .1, .65, .2), (-.2, -.1, .7, .2), (0, -.22, .5, .16)): k.lathe([(r*.7, 0), (r, h*.25), (r*.6, h*.6), (.01, h)], 7, 'glowfire', (x, y, 1.18))
    return k
@asset('Town_Cart')
def f():
    from assets_faith import wheel                                     # That file imports this one, so it can't be at the top.
    k = Kit(91); k.box((2.7, 1.5, .2), (0, 0, .95), 'wood', b=.04)
    for y in (-.75, .75): k.box((2.7, .14, .55), (0, y, 1.0), 'woodpale', base=True, b=.04)
    k.box((.14, 1.5, .55), (1.3, 0, 1.0), 'woodpale', base=True)
    for y in (-1.0, 1.0):
        wheel(k, (.25, y, .72), .67, (90 if y < 0 else -90, 0, 0), d=.2)
        k.beam((-1.2, y*.6, .95), (-3.1, y*.5, .5), .14, .14, 'wooddark')
    for x, y, z, r in ((-.7, .1, 1.05, .42), (.1, -.25, 1.05, .45), (.75, .2, 1.05, .4), (0, .3, 1.4, .36)): k.lathe([(r*.7, 0), (r*1.0, r*.4), (r*.85, r*1.1), (r*.3, r*1.45), (r*.4, r*1.65)], 9, 'clothcream', (x, y, z))
    return k, .05
@asset('Town_ClayJars', 512)
def f():
    k = Kit(92)
    for x, y, r, h, p in ((0, .1, .48, 1.25, 'clay'), (.85, -.05, .38, .95, 'glaze'), (-.75, -.15, .34, .8, 'clay'), (.35, -.6, .26, .55, 'clay')): k.lathe([(r*.5, -.02), (r, h*.42), (r*.95, h*.6), (r*.45, h*.82), (r*.42, h*.9), (r*.62, h), (r*.4, h), (r*.36, h*.9)], 12, p, (x, y, 0), caps=False); k.lathe([(r*.985, 0), (r*1.0, .09)], 12, 'trimgold', (x, y, h*.52), caps=False); k.lathe([(r*.37, 0), (r*.37, .02)], 9, 'barkblack', (x, y, h*.9))
    return k, .03

# --- crates and containers, after the concept sheet ---------------------------------
@asset('Prop_RuneCrate')
def f():
    k = Kit(93); s = 1.6; crate(k, (0, 0, 0), s, 0, 'pipe', 'wood', False)
    for a in (0, 90, 180, 270):
        with k.at(R(0, 0, a)):
            for sg in (-1, 1): k.beam((sg*.62, -s/2+.05, .2), (-sg*.62, -s/2+.05, 1.4), .2, .1, 'iron')
            k.lathe([(.42, 0), (.38, .14)], 6, 'pipe', (0, -s/2+.05, .8), (90, 0, 0)); k.lathe([(.28, 0), (.28, .04)], 6, 'glowteal', (0, -s/2-.08, .8), (90, 0, 0)); k.lathe([(.12, 0), (.1, .05)], 6, 'pipe', (0, -s/2-.1, .8), (90, 0, 0))
    for sg in (-1, 1): k.beam((sg*.6, -.6, s-.02), (-sg*.6, .6, s-.02), .1, .2, 'iron')
    k.lathe([(.46, 0), (.42, .13)], 12, 'pipe', (0, 0, s-.03)); k.lathe([(.32, 0), (.32, .04)], 12, 'glowteal', (0, 0, s+.09)); return k, .02
@asset('Prop_CrateStack')
def f():
    k = Kit(94); crate(k, (0, 0, 0), 1.1, 8); crate(k, (1.15, -.25, 0), .85, -14); crate(k, (.1, .05, 1.1), .75, 28); barrel(k, (-1.05, -.2, 0), .4, 1.0); return k, .03
def chest(k, w, d, h, metal, loc=(0, 0, 0), rot=0, rope=False):
    with k.at(T(*loc)@R(0, 0, rot)):
        k.box((w, d, h*.6), (0, 0, 0), 'wood', base=True, b=.05); L = [(-d/2, 0), (d/2, 0), (d/2*.95, h*.22), (d/2*.62, h*.42), (-d/2*.62, h*.42), (-d/2*.95, h*.22)]; k.prism(L, w, 'wood', (0, 0, h*.62), (0, 0, 90)); LL = [(y*1.07, z*1.1-.02) for y, z in L]
        for x in (-1, -.36, .36, 1): k.prism(LL, .17, metal, (x*(w/2-.07), 0, h*.62), (0, 0, 90)); k.box((.17, d+.09, h*.6), (x*(w/2-.07), 0, 0), metal, base=True, b=.03)
        k.box((w+.05, d+.06, .1), (0, 0, h*.6), metal, b=.02); k.box((.34, .16, .38), (0, -d/2-.05, h*.56), 'brass', b=.04); k.box((.1, .05, .15), (0, -d/2-.13, h*.52), 'glowteal', b=.01)
        if rope:
            for x in (-.18, .18): k.prism([(y*1.12, z*1.14-.01) for y, z in L], .1, 'thatch', (x*w, 0, h*.62), (0, 0, 90))
@asset('Prop_Chests')
def f():
    k = Kit(95); chest(k, 1.7, 1.0, 1.0, 'iron', (0, .2, 0), 8); chest(k, 1.3, .8, .75, 'brass', (-.7, -1.0, 0), -20, True); return k, .02
@asset('Prop_Canisters')
def f():
    k = Kit(96); k.lathe([(.4, 0), (.42, .3), (.36, .34)], 12, 'brass'); k.lathe([(.33, .3), (.33, 1.0)], 12, 'glowteal'); k.lathe([(.36, .98), (.42, 1.02), (.42, 1.25), (.2, 1.5), (.16, 1.62)], 12, 'brass'); k.lathe([(.06, 1.6), (.06, 1.8)], 7, 'iron'); k.lathe([(.3, 1.76), (.33, 1.82), (.3, 1.88)], 10, 'pipe')
    for i in range(4): a = i*1.571+.4; k.beam((.37*math.cos(a), .37*math.sin(a), .3), (.37*math.cos(a), .37*math.sin(a), 1.05), .11, .11, 'pipe')
    with k.at(T(.75, -.1, .46)@R(0, 90, 12)):
        k.lathe([(.12, -.1), (.36, 0), (.42, .12), (.42, 1.3), (.36, 1.42), (.12, 1.52)], 14, 'brass'); k.lathe([(.11, 1.5), (.11, 1.65), (.2, 1.68), (.2, 1.78)], 8, 'pipe')
        for z in (.25, .72, 1.1): k.lathe([(.43, z), (.49, z+.02), (.49, z+.13), (.43, z+.15)], 14, 'iron', caps=False)
    for x in (1.05, 1.85): k.box((.2, .85, .14), (x, -.1, .05), 'wooddark')
    return k

# --- ruins, after the concept sheet ---------------------------------------------------
def rune_band(k, w, z, y, glow=None, p='ruin'):
    for s in (-1, 1): k.beam((s*w*.28, y, z-.22), (0, y, z), .09, .07, glow or p); k.beam((s*w*.28, y, z+.22), (0, y, z), .09, .07, glow or p)
def rubble(k, n, x0, x1, y0, y1, r0=.2, r1=.45, seed=400, p='ruin'):
    for i in range(n): r = k.u(r0, r1); stone(k, r, seed+i, p, 130, (1.1, .9, .75), (k.u(x0, x1), k.u(y0, y1), 0), k.u(0, 90))
def courses(k, x0, x1, h0, h1, y=0, d=.9, p='ruin'):
    """Broken wall of real blocks, stepping from height h0 down to h1."""
    n = max(1, round(abs(x1-x0)/.85))
    for j in range(int(h0/.48)):
        for i in range(n+j % 2):
            x = x0+(x1-x0)*(i+(.0 if j % 2 else .5))/n; t = abs(x-x0)/abs(x1-x0)
            if (j+1)*.48 <= h0+(h1-h0)*t+.24: k.box((abs(x1-x0)/n-.04, d*k.u(.88, 1.06), .46), (x, y+k.u(-.05, .05), .24+j*.48), p, (0, 0, k.u(-3, 3)), b=.07)
@asset('Ruin_Portal', 2048)
def f():
    k = Kit(97)
    for s in (-1, 1):
        k.box((1.25, 1.35, .5), (s*1.75, 0, -.05), 'ruin', base=True, b=.08); k.box((.9, 1.0, 2.7), (s*1.75, 0, .4), 'ruin', base=True, b=.08); k.box((1.15, 1.25, .35), (s*1.75, 0, 3.2), 'ruin', b=.07)
        for z in (1.0, 1.7, 2.4):
            with k.at(T(s*1.75, 0, 0)): rune_band(k, .9, z, -.54, 'glowteal' if z == 1.7 else 'mossrock')
        courses(k, s*2.75, s*5.0, 2.6, .5); stone(k, .55, 410+s, 'mossrock', 200, pos=(s*4.6, -.9, 0))
    n = 9
    for i in range(n): a = math.pi*(i+.5)/n; q = 1.75; big = i == n//2; k.box((.62 if not big else .8, 1.1 if not big else 1.35, .85 if not big else 1.15), (-q*math.cos(a), 0, 3.35+q*math.sin(a)), 'ruin', (0, math.degrees(a)-90, 0), b=.08)
    k.box((.3, .1, .3), (0, -.72, 5.15), 'glowteal', (0, 45, 0), b=.03); A = [(-1.28, .1), (1.28, .1), (1.28, 3.35)]+[(1.3*math.cos(math.pi*i/10), 3.35+1.3*math.sin(math.pi*i/10)) for i in range(1, 10)]+[(-1.28, 3.35)]; k.prism(A, .06, 'glowmist', (0, .1, 0))
    for i in range(5): k.box((1.15, .9, .16), (-1.9+i*.95, -1.3-.25*(i % 2), .0), 'ruin', (0, 0, k.u(-10, 10)), b=.05)
    for x in (-3.6, 3.3): k.leaves((x, -.5, 1.5 if x < 0 else .9), (.6, .45, .22), 'leaf', 40, .2)
    return k, .05
@asset('Ruin_CrystalPillar')
def f():
    k = Kit(98); k.box((1.5, 1.4, .5), (0, 0, -.05), 'ruin', base=True, b=.09); k.box((1.05, 1.0, .35), (0, 0, .6), 'ruin', b=.07); P, F = rock(1, 420, 5, rough=.03, squash=(.62, .58, 1.9), cut=(.8, .95), detail=4); k.box((.85, .8, 2.2), (0, 0, .7), 'ruin', base=True, b=.08, taper=.9); k.prism([(-.38, 0), (.38, 0), (.38, .35), (-.1, 1.0), (-.38, .8)], .72, 'ruin', (0, 0, 2.88))
    for x, y, z, h, r, a, b in ((.3, -.35, 2.9, 1.25, .2, 10, 14), (.1, -.42, 1.4, .8, .17, 28, 0), (.45, -.2, 1.9, .7, .15, 5, 62), (-.45, -.2, 1.7, .6, .13, 5, -60), (.0, -.45, 2.2, .5, .12, 50, 0)): k.lathe([(r*.6, -.15), (r, h*.55), (.01, h)], 6, 'glowteal', (x, y, z), (a, b, 0), caps=False)
    rubble(k, 7, -1.5, 1.5, -1.3, .8); return k, .03
@asset('Ruin_BrokenPillar')
def f():
    k = Kit(99); k.box((1.6, 1.5, .45), (0, 0, -.05), 'ruin', base=True, b=.09); k.box((1.05, 1.0, 1.5), (0, 0, .35), 'ruin', base=True, b=.08); k.prism([(-.52, 0), (.52, 0), (.52, .25), (.2, .75), (-.3, .45), (-.52, .5)], 1.0, 'ruin', (0, 0, 1.8)); rune_band(k, 1.05, 1.1, -.54, 'mossrock')
    pipe(k, [(-.3, -.8, 0), (-.9, -.8, .1), (-1.0, -.75, .9), (-.55, -.3, 1.1)], .15); k.leaves((.2, 0, 2.3), (.45, .4, .16), 'leaf', 30, .18); rubble(k, 7, -1.4, 1.6, -1.3, .8, seed=430); return k, .03
@asset('Ruin_Column')
def f():
    k = Kit(100); k.box((1.6, 1.6, .4), (0, 0, -.05), 'ruin', base=True, b=.08); k.box((1.3, 1.3, .3), (0, 0, .48), 'ruin', b=.07); k.lathe([(.55, .6), (.5, .8), (.46, 3.0), (.55, 3.15)], 16, 'ruin', flute=.10); k.lathe([(.55, 3.1), (.85, 3.5)], 4, 'ruin', a0=45); k.box((1.45, 1.45, .35), (0, 0, 3.65), 'ruin', b=.08); k.box((1.65, 1.65, .22), (0, 0, 3.92), 'ruin', b=.06)
    k.leaves((.45, -.45, 4.0), (.5, .45, .2), 'leaf', 30, .2); rubble(k, 4, -1.2, 1.4, -1.3, -.6, .15, .3, 440); return k, .03
@asset('Ruin_Stairs', 2048)
def f():
    k = Kit(101); k.box((4.2, 2.6, 2.0), (0, 1.1, -.1), 'stoneblock', base=True, b=.09); k.box((4.4, 2.7, .25), (0, 1.1, 1.95), 'ruin', b=.07); steps(k, 2.6, 8, (0, -1.5, 0), rise=.25, run=.36)
    for s in (-1, 1): k.box((.8, 3.2, 1.0), (s*1.75, -1.6, -.05), 'ruin', base=True, b=.09); k.box((.95, .95, 1.6), (s*1.75, -3.2, -.05), 'ruin', base=True, b=.09); k.box((.9, .9, .9), (s*1.7, 0, 2.0), 'ruin', base=True, b=.09)
    k.box((.8, .7, .7), (1.75, 1.9, 2.05), 'ruin', (0, 0, 12), base=True, b=.08); pipe(k, [(-2.3, .2, 0), (-2.6, .2, .1), (-2.6, .2, 1.2), (-2.0, .2, 1.3)], .17); pipe(k, [(2.1, 1.0, 2.5), (2.6, 1.0, 2.45), (2.6, 1.0, 1.0), (2.1, 1.0, .8)], .15); k.leaves((-1.6, 1.8, 2.1), (.7, .5, .2), 'leaf', 40, .2); rubble(k, 6, -2.8, 2.9, -4.2, -3.4, seed=450); return k, .04
@asset('Ruin_RuneBlock')
def f():
    k = Kit(102); k.box((2.4, 1.3, 1.25), (0, 0, -.08), 'ruin', (0, 0, 0), base=True, b=.13)
    for x in (-.75, 0, .75):
        k.box((.42, .1, .42), (x, -.65, .56), 'mossrock', (0, 45, 0), b=.03); k.box((.2, .1, .2), (x, -.71, .56), 'glowteal' if x == 0 else 'ruin', (0, 45, 0), b=.02); k.box((.5, .5, .1), (x, 0, 1.17), 'mossrock', (0, 0, 45), b=.03); k.box((.24, .24, .1), (x, 0, 1.23), 'glowteal' if x == 0 else 'ruin', (0, 0, 45), b=.02)
    rubble(k, 5, -1.7, 1.7, -1.4, -.9, .15, .32, 460); k.leaves((-1.0, .3, 1.2), (.4, .35, .14), 'leaf', 26, .16); return k, .03
@asset('Ruin_GuardianHead')
def f():
    k = Kit(103); s = Kit(103); s.lathe([(1.0, -.4), (1.15, .2), (1.2, 1.2), (1.05, 1.9), (.7, 2.4), (.25, 2.6)], 16)
    s.box((.36, .55, .95), (0, -1.15, 1.2), b=.1, taper=.55); s.box((1.45, .5, .3), (0, -1.0, 1.72), b=.1); s.box((.8, .4, .22), (0, -1.1, .42), b=.08); s.box((.3, .7, .9), (1.2, .1, 1.1), b=.1); s.box((.3, .7, .9), (-1.2, .1, 1.1), b=.1); s.lathe([(.55, 2.3), (.65, 2.6), (.5, 3.0), (.15, 3.15)], 12)
    k.organic(s, 1300, 'ruin', voxel=.05, deform=lambda p: p+noise.noise_vector(p*2)*.05)
    E = [(x, k.front(x, 1.42)) for x in (-.42, .42)]
    for x, y in E: k.box((.42, .12, .15), (x, y-.02, 1.42), 'glowteal', (0, x*14, 0), b=.02)
    with k.at(T(0, 0, 0)): k.leaves((.8, -.2, 2.1), (.5, .5, .25), 'leaf', 30, .2); rubble(k, 5, -1.8, 1.8, -1.9, -1.4, seed=470, p='mossrock'); k.leaves((-1.2, -1.1, .1), (.5, .4, .2), 'leaf', 30, .18)
    return k
