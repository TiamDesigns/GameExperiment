"""The sacred railway: wheels, rails, spikes, tickets, lanterns and smokestacks as religious signs.
NEW holds new assets. DECO adds signs to assets that already exist. Doors face -Y, towards the game camera."""
import math
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
from nt_kit import *
from assets_nature import stone, limb, roots, twist, ground, orbs, mv, sit
from assets_rooms import *
from assets_town import crate, framed, quoins, stone_door, lamp_arm, chimney, pipe, barrel, steps, rubble, courses, rune_band
NEW, DECO = {}, {}
def asset(name, tex=1024):
    def w(f): NEW[name] = (f, tex); return f
    return w
def deco(name):
    def w(f): DECO[name] = f; return f
    return w
def wrap(base, add):
    def f():
        r = base(); k = r[0] if isinstance(r, tuple) else r; add(k); return r
    return f

# --- the sacred signs ---------------------------------------------------------
def plate(k, outer, holes, z0, z1, p, b=.01):
    """Flat piece with real holes and a small chamfer on its front (+Z) edges. Outlines are lists of (x, y)."""
    area = lambda q: sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))
    loops = [outer if area(outer) > 0 else outer[::-1]]+[h if area(h) < 0 else h[::-1] for h in holes]; V, F, flat = [], [], []
    def inset(q):
        out = []
        for i in range(len(q)):
            u, v, w = [Vector(q[j % len(q)]) for j in (i-1, i, i+1)]; e, f = (v-u).normalized(), (w-v).normalized(); m = Vector((-e.y-f.y, e.x+f.x)); l = m.length or 1; out.append(tuple(v+m/l*(b/max(.5, l/2))))
        return out
    for q in loops:
        o, n = len(V), len(q); flat += [(o+i, n) for i in range(n)]; V += [(x, y, z) for z, r in ((z0, q), (z1-b, q), (z1, inset(q))) for x, y in r]
        F += [(o+j*n+i, o+j*n+(i+1) % n, o+(j+1)*n+(i+1) % n, o+(j+1)*n+i) for j in range(2) for i in range(n)]
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in q] for q in loops]):
        for top in (0, 1):
            f = [flat[i][0]+2*flat[i][1]*top for i in t]; A = [Vector(V[i][:2]) for i in f]; F.append(tuple(f if ((A[1]-A[0]).cross(A[2]-A[0]) > 0) == bool(top) else f[::-1]))
    k.add(V, F, p)
def opening(a, r, grow=0):
    """One of the iron wheel's five windows: a slice of the disc with cut corners."""
    q = []
    for t, u in ((-19, .60), (-14, .665), (0, .68), (14, .665), (19, .60), (15, .43), (9, .385), (0, .375), (-9, .385), (-15, .43)): q.append((u+grow*(1 if u > .5 else -1), math.radians(t*(1+grow*2.4))+a))
    return [(r*u*math.cos(t), r*u*math.sin(t)) for u, t in q]
def wheel(k, loc, r, rot=(90, 0, 0), n=8, d=.16, rays=0, p='pipe', hub='brass', glow=None, sides=28):
    """The iron wheel: a grey rim round a dark disc with five raised openings. Lies flat with rot (0,0,0); the default faces -Y.
    It is the only wheel in the towns, so it must not look like a club's emblem: no points, no gold rim, no open spokes.
    n, rays and most paints belonged to the old spoked wheel. They change nothing now, so old calls still work. 'rust' and 'mossrock' keep a ruin's color."""
    old = p in ('rust', 'mossrock'); rim, web, lip = (p, p, p) if old else ('steel', 'irondark', 'iron'); H = [math.radians(90+72*i) for i in range(5)]; small = r < .45; sides = min(sides, 18) if small else sides
    with k.at(T(*loc)@R(*rot)):
        k.lathe([(r*.76, -d/2), (r*1.07, -d/2-.02), (r*1.07, -d/2+d*.3), (r*.99, -d/2+d*.35), (r*.97, d/2), (r*.76, d/2), (r*.76, -d/2)], sides, rim, caps=False)
        plate(k, [(r*.79*math.cos(2*math.pi*i/sides), r*.79*math.sin(2*math.pi*i/sides)) for i in range(sides)], [opening(a, r) for a in H], -d*.3, d*.28, web, r*.012)
        for a in H:
            if not small: plate(k, opening(a, r, .045), [opening(a, r)], d*.2, d*.5, lip, r*.012)
            b = a+math.radians(36); small or k.lathe([(r*.045, 0), (r*.035, d*.14), (0, d*.18)], 6, 'brass' if not old else p, (r*.62*math.cos(b), r*.62*math.sin(b), d*.27), caps=False)
        k.lathe([(r*.27, -d*.6), (r*.27, d*.42), (r*.22, d*.55)], 14, web); k.lathe([(r*.2, d*.5), (r*.2, d*.75), (r*.1, d*.95)], 12, hub)
        if glow: k.lathe([(r*.12, d*.9), (r*.12, d*1.0)], 8, glow)
def spike(k, loc, h=.8, w=.13, rot=(0, 0, 0), p='iron', head='brass'):
    """Rail spike standing point down, with its one-sided head."""
    with k.at(T(*loc)@R(*rot)): k.box((w, w, h), (0, 0, 0), p, base=True, b=.015); k.box((w*2.1, w*2.5, w*.9), (0, -w*.45, h), head, b=.02)
def ticket(k, loc, w=.5, h=.9, rot=(0, 0, 0), p='ticket', mark='pipe', d=.05, big=False):
    """Sacred ticket with bitten corners and the wheel stamp, facing -Y and centred on loc."""
    c = min(w, h)*.17; q = []
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        A = [(sx*w/2, sz*(h/2-c)), (sx*(w/2-c*.75), sz*(h/2-c*.75)), (sx*(w/2-c), sz*h/2)]; q += A if sx*sz > 0 else A[::-1]
    with k.at(T(*loc)@R(*rot)):
        k.prism(q, d, p); r = min(w, h)*.27
        if big: wheel(k, (0, -d/2-.05, 0), r, d=.1, p=mark)
        else: k.lathe([(r, 0), (r, .03), (r*.62, .03), (r*.62, 0)], 8, mark, (0, -d/2, 0), (90, 0, 0), caps=False)
        for s in (-1, 1): k.box((w*.62, .035 if not big else .08, h*.055), (0, -d/2-.01, s*h*.36), mark, b=.004)
def track(k, loc, L, rot=0, gauge=1.0, sleeper=.5, rail='iron', p='wooddark', z=.1):
    """A length of sacred track running along Y from loc towards -Y."""
    n = max(2, round(L/sleeper)); w = .1+.05*gauge
    with k.at(T(*loc)@R(0, 0, rot)):
        for i in range(n): k.box((gauge*1.55, .26, .14), (k.u(-.03, .03), -L*(i+.5)/n, z), p, (0, 0, k.u(-3, 3)), b=.03)
        for s in (-1, 1): k.box((w, L, .15), (s*gauge/2, -L/2, z+.13), rail, b=.03)
def flame(k, loc, s=1, glow='glowfire'):
    for x, y, h, r in ((0, 0, 1.0, .30), (.24, .06, .62, .19), (-.22, -.06, .7, .2), (.02, -.22, .5, .17)):
        x, y, h, r = [q*s for q in (x, y, h, r)]; k.tube([(loc[0]+x, loc[1]+y, loc[2]), (loc[0]+x, loc[1]+y, loc[2]+h*.28), (loc[0]+x*1.3+.05*s, loc[1]+y, loc[2]+h*.65), (loc[0]+x*1.5-.04*s, loc[1]+y, loc[2]+h)], [r*.7, r, r*.55, .01], 7, glow)
    k.tube([(loc[0]+.05*s, loc[1]-.24*s, loc[2]+.02), (loc[0]+.05*s, loc[1]-.27*s, loc[2]+.2*s), (loc[0]+.03*s, loc[1]-.24*s, loc[2]+.5*s)], [.1*s, .13*s, .01], 6, 'glowamber')
def stack(k, loc, h, r, fire=1.0, p='pipe'):
    """Smokestack with a slotted crown. fire scales the holy flame; 0 leaves it cold."""
    x, y, z = loc; k.lathe([(r*1.25, 0), (r*1.2, r*.25), (r*.92, r*.45), (r*.86, h-r*1.5), (r*1.3, h-r*.7), (r*1.42, h-r*.1), (r*1.38, h), (r*1.05, h), (r*.9, h-r*.4)], 14, p, loc, caps=False); k.lathe([(r*.98, 0), (r*.98, .04)], 10, 'coal' if not fire else 'glowfire', (x, y, z+h-r*.35))
    for q in (r*.7, h*.5, h-r*1.6): k.lathe([(r*.9, 0), (r*1.04, .03), (r*1.04, .13), (r*.9, .16)], 14, 'brass', (x, y, z+q), caps=False)
    for i in range(9): a = i*2*math.pi/9; k.box((r*.16, .07, r*.42), (x+math.cos(a)*r*1.34, y+math.sin(a)*r*1.34, z+h-r*.42), 'glowamber' if fire else 'barkblack', (0, 0, math.degrees(a)+90), b=.01)
    if fire: flame(k, (x, y, z+h-r*.3), r*2.3*fire)
def oil_lantern(k, loc, s=1, handle=True):
    """The Sacred Flame: a railway lantern, s metres to the lid."""
    x, y, z = loc
    with k.at(T(*loc)@S(s)):
        k.lathe([(.30, 0), (.33, .06), (.33, .2), (.22, .26)], 12, 'pipe'); k.lathe([(.2, .26), (.29, .42), (.27, .58), (.17, .74)], 12, 'glowamber'); k.lathe([(.2, .73), (.3, .76), (.2, .86), (.19, .95), (.27, .98), (.1, 1.1)], 12, 'pipe')
        for i in range(4): a = i*math.pi/2+.785; k.tube([(.31*math.cos(a), .31*math.sin(a), .12), (.36*math.cos(a), .36*math.sin(a), .45), (.27*math.cos(a), .27*math.sin(a), .8)], [.028]*3, 5, 'brass')
        if handle: k.tube([(.36*math.cos(t), 0, .95+.62*math.sin(t)) for t in [math.pi*i/10 for i in range(11)]], [.032]*11, 5, 'iron')
        k.tube([(.0, -.27, .33), (.0, -.31, .43), (.0, -.27, .62)], [.06, .1, .01], 6, 'glowfire')
def boiler(k, loc, L, r, rot=(90, 0, 0), p='rust', bands=4, sign=True):
    """Locomotive boiler. Its smokebox door points along the lathe axis, -Y by default. Without sign the door gets a plain handle, not the wheel."""
    with k.at(T(*loc)@R(*rot)):
        k.lathe([(r*.5, -.12), (r*.9, 0), (r, .1), (r, L-.1), (r*.94, L), (r*.7, L+.10), (r*.3, L+.18)], 18, p)
        for i in range(bands): z = .3+(L-.6)*i/(bands-1); k.lathe([(r*.99, z-.08), (r*1.06, z-.06), (r*1.06, z+.06), (r*.99, z+.08)], 18, 'brass', caps=False)
        for i in range(10): a = i*math.pi/5; k.lathe([(.06, 0), (.04, .07)], 6, 'brass', (r*.82*math.cos(a), r*.82*math.sin(a), L+.03))
        if sign: wheel(k, (0, 0, L+.22), r*.5, (0, 0, 0), 6, .1, p='pipe')
        else: k.box((r*.9, .12, .08), (0, 0, L+.24), 'iron', b=.02); k.lathe([(.12, 0), (.1, .14)], 8, 'brass', (0, 0, L+.18))
def ticket_string(k, a, b, n=6, sag=.5, w=.36, h=.58, line='barkblack', yaw=0):
    a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t)-Vector((0, 0, sag*4*t*(1-t))); k.tube([f(i/12) for i in range(13)], [.035]*13, 5, line)
    for i in range(n): p = f((i+.5)/n); ticket(k, p-Vector((0, .03, h/2)), w, h, (k.u(-8, 8), k.u(-7, 7), yaw), ('ticket', 'clothcream', 'ticket', 'clothred')[i % 4] if i % 4 != 3 else 'clothred', 'pipe' if i % 4 != 3 else 'trimgold')
def _tree(k):
    if getattr(k, '_dn', 0) != (len(k.f), len(k.L.pf)): o = len(k.v); k._dt = BVHTree.FromPolygons(k.v+k.L.pv, k.f+[tuple(i+o for i in f) for f in k.L.pf]); k._dn = (len(k.f), len(k.L.pf))
    return k._dt
def drop(k, x, y):
    h = _tree(k).ray_cast(Vector((x, y, 60)), Vector((0, 0, -1))); return (h[0], h[1] if h[1].z > 0 else -h[1]) if h[0] else (Vector((x, y, 0)), Vector((0, 0, 1)))
def wall(k, x, z):
    h = _tree(k).ray_cast(Vector((x, -40, z)), Vector((0, 1, 0))); return h[0].y if h[0] else 0
def roofwheel(k, x, y, r, up=.10, rays=0, **kw):
    """Lays a wheel on whatever roof is below, so the sign reads from the game camera."""
    P = [drop(k, x+r*.6*math.cos(a), y+r*.6*math.sin(a))[0] for a in [i*math.pi/3 for i in range(6)]]; c = sum(P, Vector())/6; n = Vector()
    for i in range(6): n += (P[i]-c).cross(P[(i+1) % 6]-c)
    n.normalize(); e = n.to_track_quat('Z', 'Y').to_euler(); wheel(k, tuple(c+n*(up+.05)), r, [math.degrees(q) for q in e], rays=rays, **kw)
def ridge(k, pts, h=.62, w=.12, yaw=0):
    """A crest of rail spikes along a roof ridge."""
    Q = [drop(k, x, y)[0] for x, y in pts]
    for q in Q: spike(k, (q.x, q.y, q.z-.12), h, w, (0, 0, yaw))
def doorstep(k, x, y, L=1.9, gauge=.95): track(k, (x, y, 0), L, 0, gauge, .42)
def vane(k, x, y, r=.45, h=.9, z=None, rays=8, z0=.15):
    z = drop(k, x, y)[0].z if z is None else z; k.cyl(max(.05, r*.13), h+z0, (x, y, z-z0), 'iron', 7); wheel(k, (x, y, z+h+r*.9), r, rays=rays, d=max(.1, r*.24), n=6 if r < .5 else 8)
def plinth(k, w, h=.55, n=8, p='ruin'): k.lathe([(w, -.08), (w, h*.45), (w*.86, h*.5), (w*.86, h*.92), (w*.8, h)], n, p, a0=180/n)
def votive(k, n, r0, r1, seed=0, h=(.3, .6)):
    """Spikes pushed into the ground as offerings. Kept few: loose spikes look like things to pick up."""
    for i in range(max(1, n//4)): a = seed+i*2.399; r = k.u(r0, r1); spike(k, (r*math.cos(a), r*math.sin(a), -.08), k.u(*h), .09, (k.u(-16, 16), k.u(-16, 16), k.u(0, 360)), head='rust' if i % 3 else 'brass')

# --- new buildings, after the second concept sheet ----------------------------------
@asset('House_BoilerHearth', 2048)
def f():
    k = Kit(201)
    with k.at(S(-1, 1, 1)):                                            # Mirrored, so the boiler faces the open side.
        quoins(k, 5.8, 6.2, 1.0)
        with k.at(R(0, 0, 90)): framed(k, 6.2, 5.8, 3.1, 1.0, nx=3, ny=4, hollow=True)
        with k.at(S(-1, 1, 1)): k.carve((.55, -3.6, 0), (2.05, -2.7, 2.6))       # Posts and rails that would stand in the doorway.
        for a, b in ((-2.9, -2.05), (-.55, 2.9)): k.box((b-a, .24, .24), ((a+b)/2, -3.12, 1.12), 'wooddark', b=.04)
        k.beam((-1.45, -3.1, 2.7), (-1.45, -3.1, 4.1), .2, .2, 'wooddark'); xi, yi, f = room(k, 5.8, 6.2, 4.1, [('stoneblock', 1.0), ('plaster', 4.1)], (-1.3, 1.4, 2.4), out=2.9, light='hearth', deep=.5, only=(.64, 9, 3.3))
        with furnish(k, f): hearth(k, 1.3, yi-.32, 1.7, 3.4); table(k, 1.2, .3, 1.5, .9); [stool(k, 1.2+q, y) for q, y in ((-.45, -.45), (.45, -.45), (-.45, 1.05), (.45, 1.05))]; bed(k, -2.0, 1.6, 'clothred'); bed(k, -.75, 1.6, 'clothgold'); shelf(k, 2.45, -1.6, 1.7, rot=-90); rug(k, -1.2, -1.2, 1.5, 1.7, 'clothteal')
        with k.at(R(0, 0, 90)): k.gable(6.2, 5.8, 4.4, 4.1, 'tileslate', wall='plaster')
        y = -3.22; k.lathe([(.86, 0), (.86, .1)], 18, 'glowwindow', (0, y, 6.2), (90, 0, 0)); k.lathe([(.8, -.08), (.98, -.08), (.98, .14), (.8, .14), (.8, -.08)], 18, 'wooddark', (0, y-.1, 6.2), (90, 0, 0), caps=False); [k.box(q, (0, y-.14, 6.2), 'wooddark', b=.01) for q in ((1.66, .1, .1), (.1, .1, 1.66))]
        for x in (-.85, .85): k.arch(.6, 1.2, .16, 'wooddark', 'glowamber', .16, (x, y+.05, 4.0), point=1.2)
        k.window(.9, 1.1, (1.9, -3.12, 2.6), f=.15); k.arch(1.4, 2.4, .2, 'ruin', None, .24, (-1.3, -3.15, 0), fill=None); leaf(k, 1.4, 2.23, (-2.0, -3.0, .15)); k.box((1.9, .6, .16), (-1.3, -3.4, .065), 'ruin', b=.04)
        with k.at(T(-1.3, -4.45, 0)@R(0, 0, 90)): k.gable(2.6, 2.9, 1.5, 2.75, 'tileslate', over=.35, thick=.2, sag=.08, wall='plaster')
        for x in (-2.6, 0):
            k.box((.5, .5, .5), (x, -5.5, -.05), 'ruin', base=True, b=.06); k.box((.28, .28, 2.5), (x, -5.5, .3), 'wooddark', base=True, b=.04); k.beam((x, -5.5, 2.0), (x+(.7 if x < -1.3 else -.7), -5.5, 2.75), .18, .18, 'wooddark')
        k.box((2.9, .26, .26), (-1.3, -5.5, 2.75), 'wooddark', b=.04); track(k, (-1.3, -3.3, 0), 4.8, 0, 1.2, .52)
        boiler(k, (4.25, 2.3, 1.95), 5.2, 1.15, sign=False); k.box((1.7, 4.6, .4), (4.25, -.2, .62), 'iron', b=.06)
        for yy in (-2.0, -.2, 1.6): wheel(k, (5.25, yy, .62), .6, (90, 0, 90), 8, .18); wheel(k, (3.35, yy, .62), .6, (90, 0, 90), 8, .18)
        stack(k, (.95, .3, 6.3), 4.6, .62, 0); pipe(k, [(4.25, 1.2, 3.0), (4.25, 1.2, 4.3), (3.4, 1.0, 5.1), (2.1, .8, 6.2)], .24); pipe(k, [(4.25, -1.4, 3.0), (4.2, -1.4, 4.0), (3.1, -1.6, 4.2)], .17); pipe(k, [(5.2, -2.6, 1.6), (5.75, -2.9, 1.4), (5.75, -2.9, 0)], .17)
        k.lathe([(.36, 0), (.4, .3), (.2, .55), (.05, .62)], 12, 'brass', (4.25, .0, 3.05)); pipe(k, [(-1.5, 1.4, 6), (-1.5, 1.4, 8.3)], .17); k.lathe([(.3, 0), (.3, .12), (.04, .45)], 9, 'iron', (-1.5, 1.4, 8.3))
        ridge(k, [(0, q) for q in (-2.2, -1.3, -.4, 1.6, 2.5)])
    return k, .09
def carriage(k, L, w, h, body='woodteal', belt='woodred', nwin=5, rise=.95, roof='roofmetal', lamp=True):
    """Old passenger carriage used as a storey. Runs along X with its front at -X. Origin at the floor."""
    k.box((L+.3, w+.25, .34), (0, 0, 0), 'wooddark', base=True, b=.06); k.box((L, w, h), (0, 0, .2), body, base=True, b=.06)
    for s in (-1, 1):
        k.box((L+.06, .12, h*.26), (0, s*w/2, .3), belt, base=True, b=.03); k.box((L+.1, .2, .14), (0, s*w/2, h*.36), 'brass', b=.03); k.box((L+.1, .2, .18), (0, s*w/2, h+.12), 'wooddark', b=.03)
        for i in range(nwin): x = -L/2+L*(i+.5)/nwin; k.arch(L/nwin*.52, h*.46, .12, 'brass', 'glowamber' if (i+s) % 3 else 'glaze', .11, (x, s*(w/2+.02), h*.43), (0, 0, 0 if s < 0 else 180), point=.7)
        for i in range(nwin+1): k.box((.16, .16, h), (-L/2+L*i/nwin, s*w/2, .2), 'wooddark', base=True, b=.03)
    fn = lambda e, r: (lambda u, v: (-L/2-e+(L+2*e)*u, -(w/2+.32)*math.cos(math.pi*v), h+.12+r*math.sin(math.pi*v)**.75)); k.grid(fn(.45, rise), 6, 10, roof, .16, 'wooddark')
    for i in range(6): x = -L/2-.4+(L+.8)*i/5; k.tube([(x, -(w/2+.34)*math.cos(math.pi*t/10), h+.17+rise*math.sin(math.pi*t/10)**.75) for t in range(11)], [.085]*11, 5, 'brass' if i in (0, 5) else 'iron')
    for s in (-1, 1): k.prism([(-w/2, 0)]+[(-w/2*math.cos(math.pi*t/10), (rise-.1)*math.sin(math.pi*t/10)**.75) for t in range(1, 10)]+[(w/2, 0)], .12, belt, (s*(L/2-.05), 0, h+.1), (0, 0, 90))
    if lamp:
        for z, r in ((h+.55, .34),): k.lathe([(r*.8, 0), (r*1.15, .3), (r*1.15, .42)], 12, 'brass', (-L/2-.1, 0, z), (0, -90, 0)); k.lathe([(r*.9, 0), (r*.9, .05)], 12, 'glowamber', (-L/2-.5, 0, z), (0, -90, 0))
@asset('House_CarriageTenement', 2048)
def f():
    k = Kit(202)
    with k.at(T(.3, 0, 0)):
        quoins(k, 6.6, 4.8, 3.1); xi, yi, f = room(k, 6.6, 4.8, 3.1, 'brick', (-1.7, 1.4, 2.3))
        with furnish(k, f): [bed(k, x, 1.05, c, .9) for x, c in ((-2.4, 'clothteal'), (-1.2, 'clothred'))]; hearth(k, .4, yi-.32, 1.3, 2.9); table(k, 1.4, -.2, 1.5, .8); [stool(k, 1.4+q, y) for q, y in ((-.4, -.9), (.4, -.9), (0, .55))]; shelf(k, 2.2, yi-.2, 1.5); cases(k, 2.6, -1.6, .7); rug(k, -1.6, -1.1, 1.5, 1.2)
    stone_door(k, 1.4, 2.3, (-1.4, -2.42, 0)); k.arch(.75, 1.2, .16, 'ruin', 'glowamber', .16, (1.9, -2.45, 1.0), point=1.2); doorstep(k, -1.4, -3.1, 2.0); k.arch(.6, .95, .16, 'ruin', 'glowamber', .16, (.25, -2.45, 1.2), point=1.2)
    for x in (-2.8, -.9, 1.0, 2.9): k.beam((x, -2.35, 2.5), (x, -2.95, 3.1), .24, .26, 'wooddark')
    with k.at(T(-.3, 0, 3.05)): carriage(k, 8.8, 5.0, 2.5, nwin=6)
    k.box((1.3, 4.4, .2), (-5.35, 0, 3.15), 'wooddark', b=.04)
    for i in range(6): k.box((.12, .12, .95), (-5.9, -2.0+i*.8, 3.2), 'iron', base=True, b=.02)
    k.box((.18, 4.3, .16), (-5.9, 0, 4.2), 'brass', b=.03)
    for s in (-1, 1): k.box((1.2, .14, .14), (-5.35, s*2.1, 4.2), 'brass', b=.03)
    for i in range(9): y = -2.0+i*.5; k.beam((-5.5, y, 3.05), (-6.2+.12*abs(i-4), y*.8, 1.9), .14, .14, 'iron', b=.02)
    k.box((.2, 3.6, .2), (-5.95, 0, 1.95), 'iron', b=.03); k.box((3.0, 4.2, .5), (1.6, .2, 6.1), 'wooddark', base=True, b=.05)
    with k.at(T(1.3, .3, 6.55)@R(0, 0, 4)): carriage(k, 6.0, 4.0, 2.1, 'woodred', 'woodteal', 4, .8, lamp=False)
    pipe(k, [(3.3, 1.0, 9), (3.3, 1.0, 10.8)], .2); k.lathe([(.36, 0), (.36, .12), (.05, .5)], 9, 'iron', (3.3, 1.0, 10.8)); ticket_string(k, (.2, -2.85, 3.15), (3.9, -2.75, 3.15), 5, .3, .5, .8); lamp_arm(k, (4.35, -1.6, 4.9), 70)
    ridge(k, [(q, .4) for q in (-.6, .6, 1.8)]); pipe(k, [(4.0, -2.6, 0), (4.0, -2.75, 2.9)], .16); barrel(k, (3.2, -3.1, 0)); barrel(k, (2.45, -3.3, 0), .33, .8); return k, .07
@asset('House_StationTower', 2048)
def f():
    k = Kit(203); w = 3.8; k.box((w*.98, w*.98, 7.9), (0, 0, 3.2), 'plaster', base=True, b=.08, taper=.96); xi, yi, f = room(k, w, w, 3.2, 'plaster', (0, 1.9, 2.8), floor='paving', out=2.6, deep=1.05, inside=(0, -.7), only=(.65, 3, 99))
    with furnish(k, f): k.box((1.8, .7, .7), (0, 1.2, 0), 'ruin', base=True, b=.05); oil_lantern(k, (0, 1.2, .7), .95); _s(k, -.9, .9, .85, 1.55, .8); [bench(k, s*.95, y, .95) for s in (-1, 1) for y in (-.75, .1)]; rug(k, 0, -.3, .75, 2.2)
    quoins(k, w+.1, w+.1, 5.0)
    for s in (-1, 1):
        k.box((3.4, 5.0, 3.0), (s*3.4, .5, -.1), 'plaster', base=True, b=.08)
        with k.at(T(s*3.4, .5, 0)): quoins(k, 3.4, 5.0, 2.9)
        k.grid(lambda u, v, s=s: (s*(5.5-3.7*v), -2.45+5.9*u, 2.8+1.9*v), 5, 4, 'tileslate', .2, 'wooddark')
        for x in (2.7, 4.2): k.arch(.6, 1.3, .16, 'ruin', 'glaze' if x < 3 else 'glowamber', .16, (s*x, -2.05, 1.0), point=1.4)
        k.prism([(s*1.8, 2.8), (s*5.1, 2.8), (s*1.8, 4.5)], .2, 'plaster', (0, -1.95, 0)); k.beam((s*5.45, -2.2, 2.8), (s*1.8, -2.2, 4.75), .22, .28, 'wooddark')
    [k.box((1.3, .8, 4.6), (s*1.6, -2.25, -.1), 'stoneblock', base=True, b=.09) for s in (-1, 1)]; k.box((1.94, .78, 1.72), (0, -2.25, 2.78), 'stoneblock', base=True, b=.02); k.box((1.9, .8, .12), (0, -2.3, .085), 'ruin', b=.01); [k.prism([(s*.95, 2.8)]+[(-s*.95*math.cos(math.pi*i/8), 1.85+.95*math.sin(math.pi*i/8)) for i in (range(4, 9))][::1], .7, 'stoneblock', (0, -2.25, 0)) for s in (-1, 1)]; k.lathe([(2.2, 0), (2.2, .9)], 20, 'ruin', (0, -1.75, 4.4), (90, 0, 0)); k.lathe([(1.85, 0), (1.85, .06)], 20, 'roofmetal', (0, -2.66, 4.4), (90, 0, 0)); wheel(k, (0, -2.85, 4.4), 1.6, rays=0, glow='glowamber'); stone_door(k, 1.9, 2.8, (0, -2.7, 0)); track(k, (0, -3.0, 0), 3.4, 0, 1.3, .52)
    for z in (5.9, 8.2, 11.1): k.box((w+.45, w+.45, .34), (0, 0, z), 'brass' if z == 8.2 else 'wooddark', b=.07)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((.42, .42, 5.2), (sx*1.82, sy*1.82, 6), 'wooddark', base=True, b=.05); k.lathe([(.24, 0), (.3, .3), (.04, 1.0)], 7, 'brass', (sx*1.85, sy*1.85, 11.2))
    for a in range(4):
        with k.at(R(0, 0, a*90)): k.lathe([(1.3, 0), (1.3, .16)], 20, 'brass', (0, -1.76, 9.7), (90, 0, 0)); k.lathe([(1.08, 0), (1.08, .06)], 20, 'glowlamp', (0, -1.92, 9.7), (90, 0, 0)); k.beam((0, -2.02, 9.7), (0, -2.02, 10.5), .13, .07, 'barkblack'); k.beam((0, -2.02, 9.7), (.5, -2.02, 9.45), .13, .07, 'barkblack'); [k.box((.1, .08, .22), (.9*math.sin(q*math.pi/2), -1.99, 9.7+.9*math.cos(q*math.pi/2)), 'barkblack', (0, 90*q, 0), b=.01) for q in range(4)]; k.arch(.7, 1.4, .2, 'brass', 'glowamber', .14, (0, -1.84, 6.3), point=1.2)
    k.lathe([(2.05, 11.25), (2.1, 11.6), (1.85, 12.5), (1.2, 13.2), (.85, 13.35)], 22, 'roofmetal', a0=8); k.lathe([(.7, 13.3), (.55, 13.6), (.95, 14.1), (1.1, 14.6), (.95, 14.6), (.8, 14.2)], 12, 'pipe', caps=False)
    for i in range(8): a = i*math.pi/4; k.tube([(.9*math.cos(a), .9*math.sin(a), 14.0), (1.35*math.cos(a), 1.35*math.sin(a), 14.6), (1.2*math.cos(a), 1.2*math.sin(a), 15.3)], [.1, .09, .03], 6, 'iron')
    k.lathe([(.85, 0), (.85, .05)], 10, 'glowfire', (0, 0, 14.3)); flame(k, (0, 0, 14.3), 2.6)
    for i in range(3): x = 2.9+i*.75; pipe(k, [(x, 1.6, 3.4), (x, 1.6, 5.4-.4*i), (x, .7, 5.9-.4*i), (x, -.3, 5.2-.4*i), (x, -.3, 3.4)], .2)
    stack(k, (4.6, 2.6, 2.8), 4.4, .3, 0); stack(k, (3.4, 2.6, 2.8), 5.4, .33, 0); k.lathe([(.3, 0), (.6, .3), (.66, 1.4), (.4, 2.0), (.16, 2.3), (.2, 2.7), (.03, 3.1)], 12, 'pipe', (-3.4, .2, 3.5)); roofwheel(k, -3.7, -1.0, .8); return k, .05

# --- shrines and town pieces of the faith --------------------------------------------
@asset('Shrine_SacredFlame')
def f():
    k = Kit(210); plinth(k, 1.35, .7); oil_lantern(k, (0, 0, .66), 2.3); votive(k, 6, 1.5, 1.95, 1)
    for a in (-120, -60): q = math.radians(a); ticket(k, (1.33*math.cos(q), 1.33*math.sin(q), .32), .5, .4, (0, 0, a+90))
    return k, .03
@asset('Shrine_SacredWheel')
def f():
    k = Kit(211); plinth(k, 1.5, .6); k.box((1.5, .9, .6), (0, .1, .5), 'ruin', base=True, b=.09); wheel(k, (0, 0, 2.55), 1.45, (68, 0, 0), 10, .3, 8, glow='glowfire')
    for s in (-1, 1): k.beam((s*.75, .5, .6), (s*.5, .28, 2.0), .24, .24, 'wooddark'); spike(k, (s*1.15, -.4, .5), .8, .16)
    votive(k, 5, 1.65, 2.0, 2); return k, .02
@asset('Shrine_SacredTicket')
def f():
    k = Kit(212); plinth(k, 1.15, .6); k.box((1.2, .7, .5), (0, 0, .5), 'ruin', base=True, b=.08); ticket(k, (0, .05, 2.25), 1.5, 2.5, (-12, 6, 0), 'trimgold', 'pipe', .26, True); votive(k, 5, 1.25, 1.65, .5)
    for s in (-1, 1): k.lathe([(.16, 0), (.16, .22), (.02, .3)], 8, 'clothcream', (s*.75, -.5, .55)); k.lathe([(.05, 0), (.08, .08), (.01, .28)], 6, 'glowfire', (s*.75, -.5, .82))
    return k, .02
@asset('Shrine_Smokestack')
def f():
    k = Kit(213); plinth(k, 1.25, .5); stack(k, (0, 0, .42), 2.7, .62, .95); wheel(k, (0, -.72, 1.5), .48, rays=8, d=.12); votive(k, 7, 1.35, 1.75, .3); return k, .02
@asset('Shrine_SpikeCairn')
def f():
    k = Kit(214)
    for i, (x, y, r) in enumerate(((0, .2, .75), (.85, -.1, .5), (-.8, -.05, .55), (.1, -.7, .4))): stone(k, r, 500+i, 'mossrock', 300, pos=(x, y, 0))
    Z = [(r*math.cos(a), r*math.sin(a)*.8, drop(k, r*math.cos(a), r*math.sin(a)*.8)[0].z) for a, r in [(i*2.399, .2*i**.72) for i in range(13)]]
    for i, (x, y, z) in enumerate(Z): spike(k, (x, y, max(0, z)-.15), 1.55-.08*i, .15, (-14*y/.6, 14*x/.6, k.u(-30, 30)), head=('brass', 'rust')[i % 2])
    ticket(k, (.32, -.75, .85), .34, .55, (-14, 8, 10)); ticket(k, (-.42, -.6, .95), .34, .55, (-10, -9, -14), 'clothred', 'trimgold'); return k
@asset('Town_RailTorii', 2048)
def f():
    k = Kit(215)                                                       # A gate built from standing track.
    for s in (-1, 1):
        k.box((1.5, 1.5, .6), (s*2.6, 0, -.08), 'ruin', base=True, b=.09)
        for y in (-.42, .42): k.beam((s*2.6, y, .4), (s*2.35, y, 5.3), .26, .2, 'iron', b=.04)
        for i in range(6): z = 1.0+i*.72; k.box((.24, 1.35, .26), (s*(2.6-.05*(z-.4)), 0, z), 'woodred', b=.04)
    k.grid(lambda u, v: (-4.0+8.0*u, -.75+1.5*v, 5.35+.65*abs(2*u-1)**2.4), 10, 2, 'woodred', .3, 'wooddark')
    for y in (-.5, .5): k.tube([(x, y, 5.52+.65*abs(x/4)**2.4) for x in [-4.15+8.3*i/12 for i in range(13)]], [.13]*13, 6, 'iron')
    k.box((6.2, .5, .42), (0, 0, 4.45), 'woodred', b=.06); wheel(k, (0, 0, 6.45), .85, rays=8, d=.24)
    for i in (-3, -2, -1, 1, 2, 3): q = drop(k, i*1.1, 0)[0]; spike(k, (i*1.1, 0, q.z-.1), .5, .13)
    ticket_string(k, (-2.2, -.32, 4.15), (2.2, -.32, 4.15), 6, .25, .42, .66); return k, .03
@asset('Town_TicketLine')
def f():
    k = Kit(216)
    for x in (-3.2, 3.2): k.beam((x, 0, -.1), (x*1.02, 0, 4.0), .22, .18, 'wooddark', round_=8); k.lathe([(.38, 0), (.32, .3)], 8, 'ruin', (x, 0, 0)); wheel(k, (x*1.02, 0, 4.4), .45, rays=8, n=6, d=.12)
    ticket_string(k, (-3.2, -.05, 3.75), (3.2, -.05, 3.75), 9, .75, .46, .74); return k
@asset('Town_PrayerWheels')
def f():
    k = Kit(217); k.box((5.6, 1.5, .4), (0, 0, -.05), 'ruin', base=True, b=.07)    # Himalayan prayer wheels, made from little boilers.
    for x in (-2.55, 2.55): k.box((.28, .28, 2.5), (x, 0, .3), 'woodred', base=True, b=.04)
    k.box((5.3, .3, .24), (0, 0, .75), 'woodred', b=.04); k.box((5.3, .3, .24), (0, 0, 2.3), 'woodred', b=.04)
    for i in range(5): x = -2+i; k.lathe([(.1, .8), (.1, .9), (.36, .95), (.40, 1.05), (.40, 1.95), (.36, 2.05), (.1, 2.1), (.1, 2.25)], 14, ('pipe', 'brass')[i % 2], (x, 0, 0)); [k.lathe([(.4, z), (.44, z+.02), (.44, z+.1), (.4, z+.12)], 14, ('brass', 'pipe')[i % 2], (x, 0, 0), caps=False) for z in (1.08, 1.82)]; wheel(k, (x, -.42, 1.51), .24, n=6, d=.08, p='iron', sides=12)
    k.gable(5.6, 1.3, .75, 2.55, 'tileteal', over=.4, thick=.16, sag=.12, trim='woodred'); ridge(k, [(q, 0) for q in (-2.4, -1.2, 1.2, 2.4)], .42, .1); vane(k, 0, 0, .4, .25); return k, .03
@asset('Rail_SignalShrine')
def f():
    k = Kit(218); plinth(k, .95, .6); k.box((.34, .34, 6.0), (0, 0, .4), 'wooddark', base=True, b=.05, taper=.8)
    for z, a, c in ((5.6, -28, 'clothred'), (4.3, 24, 'clothgold')):
        with k.at(T(.1, -.22, z)@R(0, a, 0)): k.prism([(0, -.2), (1.9, -.26), (1.65, 0), (1.9, .26), (0, .2)], .1, c); k.box((.16, .13, .46), (1.25, -.01, 0), 'clothcream', b=.01)
        k.lathe([(.27, 0), (.27, .2)], 10, 'iron', (-.35, -.05, z), (90, 0, 0)); k.lathe([(.2, 0), (.2, .05)], 10, 'glowfire' if a < 0 else 'glowteal', (-.35, -.25, z), (90, 0, 0))
    for i in range(9): k.box((.5, .1, .1), (0, .22, .9+.5*i), 'iron', b=.02)
    wheel(k, (0, 0, 6.95), .5, rays=8, n=6, d=.14); votive(k, 4, 1.0, 1.3, 1); return k, .04

# --- ruins of the old line -------------------------------------------------------------
@asset('Ruin_WheelArch', 2048)
def f():
    k = Kit(220)
    for s in (-1, 1):
        k.box((1.35, 1.45, .55), (s*2.0, 0, -.05), 'ruin', base=True, b=.09); k.box((.98, 1.05, 3.1), (s*2.0, 0, .45), 'ruin', base=True, b=.08); k.box((1.25, 1.35, .38), (s*2.0, 0, 3.65), 'ruin', b=.07)
        for z in (1.0, 1.75, 2.5, 3.1):
            with k.at(T(s*2.0, 0, 0)): rune_band(k, .9, z, -.56, 'glowteal' if z == 1.75 else 'mossrock')
        courses(k, s*3.0, s*5.4, 2.9, .5); stone(k, .55, 520+s, 'mossrock', 200, pos=(s*5.0, -.95, 0))
    n = 9
    for i in range(n): a = math.pi*(i+.5)/n; q = 2.0; big = i == n//2; k.box((.68 if not big else .95, 1.15 if not big else 1.45, .92 if not big else 1.35), (-q*math.cos(a), 0, 3.8+q*math.sin(a)), 'ruin', (0, math.degrees(a)-90, 0), b=.08)
    wheel(k, (0, -.1, 4.0), 1.42, d=.3, glow='glowteal'); track(k, (0, 1.6, 0), 5.4, 0, 1.5, .62); k.prism([(-1.45, .28), (1.45, .28), (1.45, 2.6), (-1.45, 2.6)], .05, 'glowmist', (0, .35, 0))
    for x in (-4.0, 3.8): k.leaves((x, -.5, 1.7 if x < 0 else 1.3), (.6, .45, .22), 'leaf', 40, .2)
    votive(k, 5, 2.9, 3.4, 4.2); return k, .05
@asset('Ruin_FlameAltar', 2048)
def f():
    k = Kit(221); k.box((4.4, 4.0, .45), (0, 0, -.08), 'ruin', base=True, b=.09); k.box((3.4, 3.1, .4), (0, .2, .35), 'ruin', base=True, b=.09); steps(k, 1.7, 2, (0, -2.0, 0), rise=.22, run=.4)
    P = [(-1.35, 0), (-1.35, 1.3)]+[(-1.35*math.cos(math.pi*i/12), 1.3+1.35*math.sin(math.pi*i/12)) for i in range(1, 12)]+[(1.35, 1.3), (1.35, 0)]; k.prism(P, 2.5, 'stoneblock', (0, .35, .7))
    for y in (-.75, .5, 1.5): k.prism([(x*1.07, z*1.05) for x, z in P], .24, 'ruin', (0, y, .7))
    k.arch(1.45, 1.75, .3, 'ruin', None, .3, (0, -.95, .72), fill='barkblack'); k.box((1.2, .55, .22), (0, -1.15, .72), 'coal', base=True, b=.06); flame(k, (0, -1.2, .92), 1.25); k.box((1.6, .9, .35), (0, -1.45, .4), 'ruin', base=True, b=.07)
    for s in (-1, 1): wheel(k, (s*1.5, .4, 1.75), .62, (90, 0, 90*s), 8, .16)
    k.lathe([(.55, 0), (.5, .7), (.75, .8), (.75, 1.05), (.5, 1.05)], 12, 'ruin', (0, .5, 3.3), caps=False); k.lathe([(.5, 0), (.5, .04)], 9, 'barkblack', (0, .5, 4.15)); wheel(k, (0, -1.0, 3.35), .4, d=.12, n=6, p='brass'); votive(k, 9, 2.4, 2.9, 3.9, (.45, .8)); rubble(k, 4, -2.6, 2.7, -2.5, -1.9, .15, .3, 530); return k, .04
@asset('Ruin_Viaduct', 2048)
def f():
    k = Kit(222); zt = 5.2; W = 3.4                                    # Two broken spans of the first line.
    for x, h in ((-3.4, 3.0), (3.4, 3.0)): k.box((1.7, W, h), (x, 0, -.1), 'stoneblock', base=True, b=.09, taper=.94); k.box((2.0, W+.3, .4), (x, 0, h), 'ruin', b=.07); k.box((2.1, W+.4, .5), (x, 0, -.05), 'ruin', base=True, b=.08)
    n = 12; r = 2.55; A = [(-r*math.cos(math.pi*i/n), 3.1+1.55*math.sin(math.pi*i/n)) for i in range(n+1)]; k.prism([(-4.2, 3.1), (-4.9, 4.2), (-5.7, 4.6), (-5.4, zt), (5.0, zt), (5.3, 4.3), (4.2, 3.1)]+A[::-1], W-.2, 'stoneblock')
    for i in range(n): a, b = [Vector((A[j][0], 0, A[j][1])) for j in (i, i+1)]; m = (a+b)/2; d = b-a; k.box((d.length+.04, W+.1, .5), (m.x, 0, m.z+.12), 'ruin', (0, -math.degrees(math.atan2(d.z, d.x)), 0), b=.06)
    for s in (-1, 1):
        for i in range(11):
            if (i*7+s) % 5: k.box((.85, .4, .5), (-4.9+i*.96, s*(W/2-.1), zt-.05), 'ruin', (0, 0, k.u(-4, 4)), base=True, b=.07)
        wheel(k, (0, s*(W/2+.02), 4.95-.02), .42, (90 if s < 0 else -90, 0, 0), 6, .12, p='mossrock', hub='ruin'); [wheel(k, (x, s*(W/2-.05), 3.95), .5, (90 if s < 0 else -90, 0, 0), 6, .12, p='mossrock', hub='ruin') for x in (-3.5, 3.5)]
    track(k, (6.4, 0, zt-.05), 12.6, -90, 1.5, .62); pipe(k, [(4.9, -1.2, 4.6), (5.5, -1.2, 4.4), (5.6, -1.2, 3.6)], .16); k.leaves((-4.6, -1.5, 4.6), (.8, .5, .5), 'leaf', 60, .25); k.leaves((2.2, -1.65, 4.6), (.5, .25, .7), 'leaf', 40, .22); rubble(k, 9, -6.6, -4.6, -2.0, 1.6, .25, .55, 540); rubble(k, 5, 5.0, 6.6, -1.8, 1.4, .25, .5, 555); return k, .05
@asset('Ruin_TicketStone', 512)
def f():
    k = Kit(223); k.box((1.5, .9, .35), (0, 0, -.06), 'ruin', base=True, b=.07); k.prism([(-.5, 0), (.5, 0), (.5, 1.15)]+[(.5*math.cos(math.pi*i/8), 1.15+.42*math.sin(math.pi*i/8)) for i in range(1, 8)]+[(-.5, 1.15)], .36, 'ruin', (0, 0, .27), (-5, 0, 0)); wheel(k, (0, -.16, 1.35), .3, (85, 0, 0), 6, .1, p='mossrock', hub='brass')
    ticket(k, (0, -.24, .72), .62, .4, (-5, 0, 0), 'ticket'); spike(k, (.72, -.3, 0), .5, .1, (8, 10, 0)); spike(k, (-.7, -.35, 0), .42, .1, (6, -12, 0)); k.leaves((-.55, -.4, .08), (.3, .2, .12), 'leaf', 24, .15); return k, .02
@asset('Ruin_SunkenEngine', 2048)
def f():
    k = Kit(224)                                                       # The first engine, half swallowed by the desert.
    with k.at(T(0, .6, .55)@R(-13, 7, 24)):
        boiler(k, (0, 3.6, .75), 6.0, 1.45, bands=5); k.box((2.7, 5.4, .5), (0, .8, -.35), 'iron', b=.07); k.box((3.4, .4, .7), (0, -2.7, -.3), 'woodred', b=.07); stack(k, (0, -1.4, 2.05), 1.9, .5, 0, 'rust')
        k.lathe([(.55, 0), (.6, .4), (.35, .75), (.05, .85)], 12, 'brass', (0, .5, 2.05)); k.lathe([(.4, 0), (.5, .3), (.5, .5)], 12, 'brass', (0, -2.2, 2.35), (90, 0, 0)); k.lathe([(.4, 0), (.4, .05)], 12, 'glowteal', (0, -2.7, 2.35), (90, 0, 0))
        for s in (-1, 1):
            for y in (-1.6, .3, 2.2): wheel(k, (s*1.6, y, -.2), .95, (90, 0, 90*s), 10, .24)
            k.beam((s*1.8, -1.6, -.2), (s*1.8, 2.2, -.2), .2, .14, 'brass')
        k.box((3.0, 1.9, 2.6), (0, 4.4, -.2), 'rust', base=True, b=.08); k.box((3.4, 2.3, .22), (0, 4.4, 2.5), 'iron', (4, 0, 0), b=.06)
        for x in (-.75, .75): k.box((.7, .12, .8), (x, 3.44, 1.75), 'barkblack', b=.02)
    for i, (x, y, r) in enumerate(((-2.4, -2.0, .8), (2.6, .5, .9), (3.1, 3.2, 1.1), (-3.2, 3.6, 1.2), (.6, -3.6, .5), (-2.8, .6, .9))): stone(k, r, 560+i, 'sandstone', 320, (1.3, 1.1, .6), (x, y, 0))
    for p, r in (((-1.0, 3.6, 2.6), (.9, .7, .35)), ((.9, 1.6, 2.4), (.6, .5, .25)), ((-1.8, -.2, 1.2), (.5, .5, .4))): k.leaves(p, r, 'leaf', 60, .25)
    votive(k, 9, 3.6, 4.4, 4.0, (.5, .9)); return k, .03

# --- nature warped by the railway ----------------------------------------------------------
def droplet(k, p, s=.16, glow='glowfire', sides=7):
    """A flame bud: fat hot foot, drawn-out tip."""
    k.lathe([(s*.18, -s*.25), (s*.62, s*.12), (s*.66, s*.55), (s*.42, s*1.15), (s*.17, s*1.8), (.004, s*2.5)], sides, glow, tuple(p), (k.u(-9, 9), k.u(-9, 9), k.u(0, 50)))
def berry(k, p, q, glow='glowberry'): k.lathe([(q*.45, -q*.85), (q*.95, -q*.3), (q*.95, q*.35), (q*.45, q*.9)], 8, glow, tuple(p))
@asset('Tree_SpikeWillow', 2048)
def f():
    k = Kit(230); s = Kit(230); s.tube([(0, 0, -.1), (.1, 0, .9), (-.3, 0, 1.8), (-.15, 0, 2.7), (.3, 0, 3.5)], [.7, .5, .42, .36, .28], 11)
    for i in range(9): a = i*.7; L = 1.2+.4*(i % 3); s.tube([(0, 0, .85), (math.cos(a)*.6, math.sin(a)*.55, .6), (math.cos(a)*(.6+L*.45), math.sin(a)*(.55+L*.45), .42), (math.cos(a+.25)*(.6+L), math.sin(a+.25)*(.55+L), -.05)], [.34, .27, .2, .08], 7)
    B = [((.2, 0, 3.3), (2.3, -.3, 4.3), 1.15), ((-.1, 0, 2.9), (-2.2, -.2, 4.0), 1.15), ((.3, 0, 3.5), (.2, .3, 5.3), 1.5), ((.3, 0, 3.4), (1.3, 1.5, 4.7), 1.1), ((0, 0, 3.2), (-1.1, 1.4, 4.6), 1.1), ((.3, 0, 3.4), (.3, -1.6, 4.4), 1.05)]
    for a, b, r in B: a, b = Vector(a), Vector(b); s.tube([a, a.lerp(b, .5)+Vector((0, 0, .2)), b], [.24, .16, .06], 7)
    k.organic(s, 2100, 'bark', voxel=.07, deform=twist(.09, 5))
    CL = [(Vector(b), r*.93) for a, b, r in B]+[(Vector((-1.45, -1.25, 3.6)), .72), (Vector((1.5, -1.45, 3.75)), .74)]
    for b, r in CL: k.leaves(b, (r*1.05, r, r*.66), 'willow', flat_bottom=.55, lump=.14); k.L.strands(b, (r*1.02, r*.97, r*.4), 'willow', int(12*r), 1.55*r+.30, .42)
    track(k, (0, 1.9, 0), 4.6, 62, 1.5, .62); wheel(k, (.15, -.75, .42), .8, (8, 4, 0), 8, .16, p='iron')
    k.tubes_done = 1
    for x, y, z, L in ((1.0, -1.75, 3.5, .7), (-1.75, -1.55, 3.3, .55), (2.75, -.95, 3.7, 1.0), (-2.75, .2, 3.4, .8), (.1, -1.9, 3.7, 1.15)):      # Lanterns on chains, hung from the rim.
        for q in range(int(L/.13)): k.lathe([(.045, -.07), (.06, 0), (.045, .07)], 5, 'iron', (x, y, z-.13*q-.05), (0, 0, 90*(q % 2)), caps=False)
        oil_lantern(k, (x, y, z-L-.62), .55, True)
    for x, y in ((.2, -.4), (.85, -.55), (-.5, -.35), (1.5, -1.3), (-1.4, -1.2), (2.5, -.4), (2.1, .3), (-2.5, .1), (-2.0, -.5), (-.6, .7), (1.4, 1.6), (.3, -1.8), (-1.3, 1.9), (.4, .9)): p = drop(k, x, y)[0]; droplet(k, (p.x, p.y, p.z), k.u(.13, .20))
    return k
@asset('Tree_Smokestack', 2048)
def f():
    k = Kit(231); s = Kit(231)                                         # Its trunk grew into a chimney; embers breathe inside.
    s.tube([(0, 0, -.1), (.08, 0, .8), (-.1, 0, 2.0), (.05, 0, 3.2), (.0, 0, 3.9), (.0, 0, 4.4)], [.95, .72, .60, .56, .78, .9], 14); roots(s, .72, 7, 1.0)
    for a, z, L in ((.3, 2.5, 1.9), (2.9, 2.9, 1.7), (4.6, 2.2, 1.5), (1.6, 3.0, 1.5)): limb(s, (math.cos(a)*.4, math.sin(a)*.4, z), (math.cos(a), math.sin(a), .35), L, .2, 5, .25, .16, .3)
    k.organic(s, 1700, 'barkblack', voxel=.07, deform=twist(.05, 8)); k.lathe([(.78, 0), (.74, .1)], 14, 'coal', (0, 0, 4.36)); k.lathe([(.5, 0), (.36, .14)], 10, 'glowfire', (0, 0, 4.4))
    for z, r in ((1.35, .71), (2.55, .65), (3.55, .74)): k.lathe([(r*.96, -.1), (r*1.1, -.06), (r*1.1, .06), (r*.96, .1)], 14, 'barkpale', (.0, 0, z), caps=False); [k.lathe([(.07, 0), (.05, .07)], 6, 'barkpale', (r*1.08*math.cos(a), r*1.08*math.sin(a), z), (0, 90, math.degrees(a))) for a in [i*math.pi/4 for i in range(8)]]
    for x, z in ((-.18, .8), (.2, 1.75), (-.1, 2.15)): k.box((.12, .16, .42), (x, k.front(x, z)+.02, z), 'glowfire', (0, k.u(-20, 20), 0), b=.03)
    for x, y, z, r in ((2.0, .5, 3.6, .8), (-1.9, .4, 3.9, .75), (-.2, -1.6, 3.2, .62), (.0, 1.7, 4.0, .8), (1.3, -.6, 3.2, .5)): k.leaves((x, y, z), (r, r*.95, r*.5), 'ember', int(150*r), .30, wide=.5, flat_bottom=.5)
    return k
@asset('Tree_TicketBirch', 2048)
def f():
    k = Kit(232); s = Kit(232); s.tube([(0, 0, -.1), (.12, 0, 1.2), (-.05, 0, 2.4), (.12, 0, 3.6), (.05, 0, 4.8)], [.3, .23, .2, .16, .07], 10); roots(s, .26, 5, .6); E = []
    for i in range(11): a = i*2.399; z = 2.1+.25*i; P = limb(s, (.02, 0, z), (math.cos(a), math.sin(a), .55), 1.9-.10*i, .1, 5, .22, .08, .25); E += P[2:]
    k.organic(s, 900, 'barkpale', voxel=.045, deform=ground); C = [(0, 0, 5.0, .85), (1.2, -.1, 3.9, .8), (-1.1, .2, 4.1, .8), (.1, -1.05, 3.7, .72), (.1, 1.1, 4.1, .75)]
    for x, y, z, r in C: k.leaves((x, y, z), (r, r*.95, r*.72), 'leafdry', int(150*r), .26, wide=.5, lump=.2)
    for x, y, z, r in C:                                               # Its fruit is tickets, turned to the sky.
        for i in range(8):
            a = i*2.399+x; e = .25+.16*i; d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); q = Vector((x, y, z))+Vector((d.x*r, d.y*r*.95, d.z*r*.72))*1.30; u = d.to_track_quat('-Y', 'Z').to_euler(); ticket(k, q, .34, .56, [math.degrees(v)+k.u(-9, 9) for v in u], ('ticket', 'ticket', 'clothred')[i % 3], 'pipe' if i % 3 < 2 else 'trimgold', .04)
    for z in (.7, 1.3, 1.9, 2.7): y = k.front(.03, z); k.box((.24, .08, .07), (.04, y, z), 'barkblack', b=.01)
    for i in range(6): a = i*1.1+3.4; ticket(k, (1.1*math.cos(a), 1.0*math.sin(a), .04), .3, .46, (-88, 0, k.u(0, 360)))
    return k
@asset('Plant_EmberBush', 512)
def f():
    k = Kit(233); C = ((0, 0, .46, .60), (.58, -.1, .32, .44), (-.52, -.12, .32, .42), (.08, -.48, .26, .36), (.1, .45, .34, .42))
    for x, y, z, r in C: k.leaves((x, y, z), (r, r, r*.86), 'ember', lump=.12, flat_bottom=.35, up=.12)
    for i in range(26):                                        # Glowing berries on the clumps' own surface, and a few flame buds on top.
        a = i*2.399; r = .16*math.sqrt(i); p, m = drop(k, r*math.cos(a), r*math.sin(a)*.9)
        if p.z < .12: continue
        if i in (1, 7, 12): droplet(k, (p.x, p.y, p.z+.02), .085)
        else: berry(k, tuple(p+m*.11), k.u(.066, .092))
    return k
@asset('Plant_WheelBloom', 512)
def f():
    k = Kit(234)                                                       # Flowers that open as wheels.
    for i in range(9): a = i*.7; k.blade((0, 0, 0), (math.cos(a), math.sin(a), .7), .75, .22, 'leafteal', .9, 4, .25, .04)
    for x, y, h, r, ax, ay in ((0, .05, 1.15, .36, 22, 4), (.5, -.15, .8, .28, 26, 22), (-.45, -.2, .85, .29, 28, -20), (.1, -.5, .5, .22, 34, 5)):
        k.tube([(x*.2, y*.2, 0), (x*.7, y*.7, h*.6), (x, y, h)], [.035, .03, .025], 5, 'bamboo')
        with k.at(T(x, y, h)@R(ax, ay, 0)):
            plate(k, [(r*math.cos(math.pi*j/9), r*math.sin(math.pi*j/9)) for j in range(18)], [opening(math.radians(90+72*j), r) for j in range(5)], 0, .05, 'petal', .006); k.lathe([(r*.26, 0), (r*.2, .1)], 8, 'glowamber')
            for j in range(5): b = math.radians(126+72*j); k.blade((r*.9*math.cos(b), r*.9*math.sin(b), .02), (math.cos(b), math.sin(b), .15), r*.6, r*.95, 'blossom', .1, 3, .1, .1, .5)
    return k
@asset('Plant_SpikeThorn', 512)
def f():
    k = Kit(235)                                                       # Thorns hardened into rail spikes.
    for i in range(13):
        a = i*2.399; t = 8+3.2*i; r = .035*i; L = 1.25-.055*i; c, s_ = math.cos(a), math.sin(a)
        with k.at(T(r*c, r*s_*.9, -.05)@R(-t*s_, t*c, k.u(0, 90))): k.box((.13, .13, L), (0, 0, 0), 'barkblack', base=True, b=.02, taper=.75); k.box((.25, .28, .11), (0, -.04, L), 'rust' if i % 3 else 'brass', b=.025)
    k.leaves((0, 0, .08), (.65, .6, .14), 'leafdry', 60, .2); return k
@asset('Rock_FossilWheel')
def f():
    k = Kit(236); P, F = mv(sit(*rock(1.7, 574, 13, squash=(1.35, .85, 1.1), boxy=.6, cut=(.72, .98))), 0, .3); k.organic(([tuple(p) for p in P], F), 1200, 'sandstone2', voxel=.085); stone(k, .6, 571, 'sandstone', 300, pos=(-1.9, -.7, 0)); stone(k, .42, 572, 'sandstone', 220, pos=(1.7, -.8, 0))
    h = _tree(k).ray_cast(Vector((.1, -8, 7.5)), Vector((0, 1, -.75)).normalized()); n = (Vector((0, -1, .75)).normalized()+h[1]*(1 if h[1].y < 0 else -1)*.6).normalized(); e = n.to_track_quat('Z', 'Y').to_euler(); wheel(k, tuple(h[0]-n*.09), 1.05, [math.degrees(q) for q in e], 10, .34, p='karst', hub='greyrock', glow='glowteal'); return k
@asset('Rock_RailRibs', 2048)
def f():
    k = Kit(237)                                                       # Rails that grew out of the ground like ribs.
    for i in range(5):
        x = -3.2+1.6*i; h = (1.7, 2.7, 3.2, 2.6, 1.5)[i]; w = (1.2, 1.6, 1.8, 1.55, 1.1)[i]
        for s_ in (-1, 1): P = [Vector((x+.18*math.sin(i+t*3), s_*w*math.cos(t*1.25)*(1.0), -.15+h*math.sin(t*1.45))) for t in [j/7 for j in range(8)]]; k.tube(P, [.21-.019*j for j in range(8)], 6, 'rust' if (i+s_) % 3 else 'iron')
        stone(k, .42, 580+i, 'sandstone', 200, (1.2, 1, .7), (x+.1, -w-.05, 0)); stone(k, .38, 590+i, 'sandstone', 200, (1.2, 1, .7), (x, w+.05, 0))
    for i in range(7): x = -3.7+i*1.2; k.box((.34, 1.9, .2), (x, 0, .02), 'barkpale', (k.u(-5, 5), k.u(-5, 5), k.u(-8, 8)), b=.05)
    return k, .05
@asset('Rock_Boiler')
def f():
    k = Kit(238); s = Kit(238)                                         # A boulder that has begun to turn into a boiler.
    P, F = rock(1.0, 600, 12, rough=.06, squash=(2.0, 1.15, 1.2), cut=(.72, .95), boxy=.75); P = P+np.array([0, 0, .85]); P[:, 2] = np.maximum(P[:, 2], -.12); k.organic(([tuple(p) for p in P], F), 1000, 'greyrock', voxel=.075)
    for x in (-1.05, -.1, .85):
        Q = []
        for j in range(15):
            a = math.pi*(-.12+1.24*j/14); d = Vector((0, math.cos(a), math.sin(a))); h = _tree(k).ray_cast(Vector((x, 0, .85))+d*6, -d); Q.append((h[0] if h[0] else Vector((x, 0, .85))+d*1.1)+d*.03)
        k.tube(Q, [.11]*15, 6, 'rust'); [k.lathe([(.08, 0), (.05, .08)], 6, 'brass', tuple(q+(q-Vector((x, 0, .85))).normalized()*.08), [math.degrees(v) for v in (q-Vector((x, 0, .85))).to_track_quat('Z', 'Y').to_euler()]) for q in Q[2:-2:2]]
    q = drop(k, .4, 0)[0]; k.lathe([(.42, -.2), (.32, .1), (.3, .55), (.44, .75), (.38, .75), (.3, .6)], 10, 'greyrock', tuple(q), caps=False); k.lathe([(.33, 0), (.3, .05)], 9, 'glowfire', (q.x, q.y, q.z+.6))
    for i, (x, y, r) in enumerate(((-2.1, -.7, .45), (1.9, -.9, .5), (.3, -1.5, .3))): stone(k, r, 610+i, 'greyrock', 220, pos=(x, y, 0))
    return k

# --- signs added to the first set -------------------------------------------------------------
@deco('House_TallGable')
def f(k): ridge(k, [(0, y) for y in (-2.6, -1.7, -.8, .1, 1.0, 1.9, 2.8)]); doorstep(k, 0, -3.3); ticket(k, (-2.2, -3.4, 1.75), .3, .5)
@deco('House_Pipeworks')
def f(k): ridge(k, [(x, 0) for x in (-3.4, -2.5, -.6, .3, 1.2, 2.1, 3.4)]); doorstep(k, -2.1, -3.95); stack(k, (2.9, .9, 7.4), 3.2, .42, 0); ticket_string(k, (-.2, -3.05, 3.1), (3.4, -3.05, 3.1), 5, .2, .34, .5)
@deco('House_CornerInn')
def f(k): ridge(k, [(1.6, .6+y) for y in (-2.4, -1.6, -.8, 0, 1.6, 2.4)]); doorstep(k, -2.3, -3.3); doorstep(k, 2.3, -2.4, 1.7); ticket_string(k, (-.3, -2.5, 3.4), (2.9, -2.5, 3.6), 5, .4, .36, .56)
@deco('House_WatchTower')
def f(k): doorstep(k, 0, -2.95); [spike(k, (2.3*math.cos(a), 2.3*math.sin(a), 9.55), .9, .16) for a in [math.radians(d) for d in (-108, -72, -36, 0, -144, 180)]]
@deco('House_Workshop')
def f(k): track(k, (-1, -2.9, 0), 3.4, 0, 1.5, .55); ridge(k, [(x, 0) for x in (-3.0, -2.0, -.3, 1.0)], .7, .15)
@deco('House_TeaPagoda')
def f(k): doorstep(k, 0, -5.45, 1.7, 1.1); [ticket(k, (s*3.4, -3.4, 1.85), .34, .56, p='clothred', mark='trimgold') for s in (-1, 1)]; [spike(k, (s*(1.3+.6*i), -4.35, .55), .7, .13) for s in (-1, 1) for i in range(3)]
@deco('House_CourtyardHall')
def f(k):
    ridge(k, [(s*x, 0) for s in (-1, 1) for x in (1.45, 2.05, 2.65)], .7, .14); doorstep(k, 0, -4.95, 1.7, 1.3); ticket_string(k, (-4.4, -3.05, 3.45), (-1.2, -3.05, 3.45), 5, .2, .34, .54); ticket_string(k, (1.2, -3.05, 3.45), (4.4, -3.05, 3.45), 5, .2, .34, .54)
@deco('House_WindCatcher')
def f(k): doorstep(k, -.6, -3.05); ticket_string(k, (-2.0, -4.05, 2.62), (.8, -4.05, 2.62), 5, .1, .32, .5)
@deco('House_DomedBazaar')
def f(k): track(k, (0, -4.6, 0), 2.6, 0, 1.4, .5); [spike(k, (x, -4.0, 5.1), .75, .15) for x in (-1.7, -.85, .85, 1.7)]
@deco('House_Yurt')
def f(k): doorstep(k, 0, -3.75, 1.6); [ticket_string(k, (2.9*math.cos(a), 2.9*math.sin(a), 1.75), (2.9*math.cos(a+.75), 2.9*math.sin(a+.75), 1.75), 3, .12, .32, .5, yaw=math.degrees(a+.37)+90) for a in (-2.75, -1.15)]
@deco('House_CliffShrine')
def f(k): z = max(p.z for p in k.v); wheel(k, (0, 0, z+.45), .7, rays=8, d=.2); wheel(k, (0, wall(k, 0, 3.6)-.1, 3.62), .42, p='brass', n=8, d=.12); wheel(k, (0, 1.25, 2.55), .55, d=.14, glow='glowlamp'); doorstep(k, 0, -4.7, 1.9, 1.3); [spike(k, (s*x, -3.0, .25), .75, .14) for s in (-1, 1) for x in (1.35, 1.8)]
@deco('Town_Windmill')
def f(k): doorstep(k, 0, -3.15)
@deco('Rail_StationHall')
def f(k):
    [stack(k, (s*7.4, 2.75, 4.35), 5.4, .42, 0) for s in (-1, 1)]; ticket_string(k, (-6.6, -2.1, 7.6), (-2.5, -2.1, 7.6), 6, .3, .42, .66); ticket_string(k, (2.5, -2.1, 7.6), (6.6, -2.1, 7.6), 6, .3, .42, .66); ridge(k, [(s*x, .25) for s in (-1, 1) for x in (2.2, 3.1, 4.0, 4.9)], .8, .15)
@deco('Rail_TownGate')
def f(k): wheel(k, (0, -1.95, 10.4), 1.95, rays=8, d=.34); [wheel(k, (s*10.5, 0, 16.8), .7, rays=8, d=.2) for s in (-1, 1)]; [spike(k, (s*x, -1.45, 11.9), 1.5, .28) for s in (-1, 1) for x in (3.6, 5.4)]; [stack(k, (s*12.5, -2.1, 11.2), 2.2, .42, 1.0) for s in (-1, 1)]
@deco('Rail_CoalHopper')
def f(k): wheel(k, (0, -2.1, 8.0), .95, (70, 0, 0), rays=8, d=.2); ticket_string(k, (-2.2, -2.15, 6.2), (2.2, -2.15, 6.2), 6, .25, .38, .6)
@deco('Rail_WaterTower')
def f(k): wheel(k, (0, 0, 11.3), .6, rays=8, d=.18); wheel(k, (0, -2.2, 7.35), .62, d=.16); ridge(k, [(1.75*math.cos(a), 1.75*math.sin(a)) for a in [i*math.pi/4 for i in range(8)]], .55, .13)
@deco('Town_Paifang')
def f(k): z = drop(k, 0, 0)[0].z; wheel(k, (0, 0, z+.7), .75, rays=8, d=.2); [vane(k, s*3.6, 0, .32, .1, rays=0) for s in (-1, 1)]; ticket_string(k, (-1.9, -.3, 4.9), (1.9, -.3, 4.9), 5, .2, .36, .56)
@deco('Town_MoonGate')
def f(k): vane(k, 0, 0, .5, .15); ridge(k, [(s*x, 0) for s in (-1, 1) for x in (1.2, 2.2, 3.2)], .45, .11); [wheel(k, (s*2.55, -.36, 2.2), .45, p='brass', d=.12) for s in (-1, 1)]
@deco('Town_StreetLamp')
def f(k): wheel(k, (0, 0, 4.25), .3, n=6, d=.1, rays=8); ticket(k, (.35, -.12, 2.55), .28, .44)
@deco('Town_StoneLantern')
def f(k): wheel(k, (0, 0, 2.95), .28, n=6, d=.1, rays=8)
@deco('Town_Fountain')
def f(k): wheel(k, (0, 0, .92), 1.78, (0, 0, 0), 8, .2, p='brass', hub='brass')
@deco('Town_Well')
def f(k): wheel(k, (1.35, 0, 2.2), .55, (90, 0, 90), 6, .13); ridge(k, [(x, 0) for x in (-1.1, -.4, .4, 1.1)], .38, .09)
@deco('Town_Banner')
def f(k): wheel(k, (0, -.38, 3.55), .5, d=.08, rays=8, p='trimgold', hub='trimgold')
@deco('Town_SignPost')
def f(k): wheel(k, (0, 0, 3.65), .32, n=6, d=.1, rays=8)
@deco('Town_Fence')
def f(k): [spike(k, (-2.4+1.6*i, 0, 1.1+.12*(i % 2)), .36, .16) for i in range(4)]
@deco('Town_WallSegment')
def f(k): wheel(k, (-.6, wall(k, -.6, 1.9)-.08, 1.85), .85, p='rust', d=.18); [spike(k, (-1.6+1.6*i, .1, 3.3), .8, .15) for i in range(3)]
@deco('Prop_RuneCrate')
def f(k): ticket(k, (.42, -.86, 1.28), .26, .4, (0, 10, 0))
@deco('Prop_CrateStack')
def f(k): ticket(k, (0, -.62, .55), .42, .64, (0, 8, 8)); roofwheel(k, .1, .05, .27, .03, n=6, d=.07, sides=12)
@deco('Ruin_Stairs')
def f(k): track(k, (0, 2.3, 2.02), 2.3, 0, 1.3, .5); track(k, (.2, -4.0, 0), 2.0, 14, 1.3, .55)
@deco('Ruin_GuardianHead')
def f(k): wheel(k, (0, .75, 1.75), 2.15, (84, 0, 0), 12, .32, 12, 'rust'); votive(k, 5, 1.7, 2.1, 3.9)
