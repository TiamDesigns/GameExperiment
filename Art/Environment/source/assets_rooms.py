"""Rooms inside the buildings: hollow walls with a real doorway, a floor, furniture and a door that swings.

room() replaces the solid box that used to be a building's ground floor. It also writes down where the room, the door and the way out are.
run.py puts those notes into the model, so the game knows them:
- RoomN  an empty node on the floor. Its extras hold the size, a place inside, a place outside and the kind of light.
- DoorN  the door leaf. Its origin is the hinge, so turning it opens the door.
- SM_<Name>_Upper  everything above chest height. The game hides it while a hero is inside.
collision.py reads the same notes to leave the room and the doorway open.
Everything here is in Blender's axes: x right, y back, z up, metres."""
import math
from mathutils import Vector
from nt_kit import *

T_WALL = .26          # Thickness of a wall.
CUT = 1.35            # Height above the floor where the upper part begins.
FLOOR = .15           # The floor is level with the doorstep.

def _quad(k, a, b, c, d, p, rnd=None, to=(0, 0, 1)):
    """One rectangle, turned to face the way `to` points."""
    n = (Vector(b)-Vector(a)).cross(Vector(d)-Vector(a)); k.add([a, b, c, d], [(0, 1, 2, 3) if n.dot(Vector(to)) >= 0 else (3, 2, 1, 0)], p, rnd=rnd)
def _arch(r, zs, point, n=8, g=0.): return [(-(r+g)*math.cos(math.pi*i/n), zs+(r*point+g)*math.sin(math.pi*i/n)**(1/point)) for i in range(n+1)]

def _face(k, x0, x1, z0, z1, hole, y, p, flip=False, rnd=.5):
    """An upright rectangle facing -Y with a doorway cut out. hole is (left, right, top) or None."""
    R_ = [(x0, x1, z0, z1)]
    if hole:
        a, b, t = hole; t = min(t, z1); R_ = [(x0, a, z0, z1), (b, x1, z0, z1)]+([(a, b, max(t, z0), z1)] if t < z1 else [])
    V, F = [], []
    for a, b, c, d in R_:
        if b-a < 1e-4 or d-c < 1e-4: continue
        o = len(V); V += [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]; F.append((o, o+1, o+2, o+3) if not flip else (o+3, o+2, o+1, o))
    if F: k.add(V, F, p, rnd=rnd)

def boards(k, x0, x1, y0, y1, z, p='wood', step=.42):
    n = max(1, round((y1-y0)/step))
    for i in range(n): a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; _quad(k, (x0, a+.012, z), (x1, a+.012, z), (x1, b-.012, z), (x0, b-.012, z), p)
    _quad(k, (x0, y0, z-.015), (x1, y0, z-.015), (x1, y1, z-.015), (x0, y1, z-.015), 'barkblack')

def note(k, x0, x1, y0, y1, z, door, front, out, light, inside=None, foot=0., only=False, half=.6, deep=.45):
    """Writes a room down in the model's own axes. door is the middle of the doorway in x, front the outer face of the wall, out how far in front of it people arrive."""
    q = lambda x, y, h: [round(v, 3) for v in k.stack[-1]@Vector((x, y, h))]
    a, b = q(x0, y0, z), q(x1, y1, z); c, d = q(door-half, front-deep, z), q(door+half, y0+.05, z)
    k.rooms.append(dict(lo=[min(a[0], b[0]), min(a[1], b[1])], hi=[max(a[0], b[0]), max(a[1], b[1])], floor=a[2], cut=round(a[2]+CUT, 3), inside=inside and q(*inside, z) or q(door, min(y0+1.15, (y0+y1)/2+.2), z), sill=q(door, front, z), outside=q(door, front-out, foot), way=[min(c[0], d[0]), min(c[1], d[1]), max(c[0], d[0]), max(c[1], d[1])], light=light, only=only))      # only: see run.py. Parts beside the room, such as a shed or a boiler, stay whole when the upper part is taken off.

def room(k, w, d, h, wall, door, z=0., zf=FLOOR, inner='plaster', wains='wood', floor='wood', arched=1., t=T_WALL, out=1.9, light='warm', foot=0., only=False, base=.1, inside=None, deep=.45, note_=True):
    """Four hollow walls round (0, 0), from z to z+h, with the doorway in the -Y wall.
    wall is a paint, or a list of (paint, top) from the ground up. door is (x, width, height). arched rounds the doorway's top; 0 keeps it square."""
    X, Y = w/2, d/2; x, dw, dh = door; hole = (x-dw/2, x+dw/2, z+dh); bands = wall if isinstance(wall, list) else [(wall, h)]; z0 = z-base; top = z+h; low = z0
    for p, up in bands:
        hi = z+up
        for rot, W, D in ((0, X, Y), (90, Y, X), (180, X, Y), (270, Y, X)):
            with k.at(R(0, 0, rot)): _face(k, -W, W, low, hi, hole if rot == 0 else None, -D, p)
        low = hi
    main = bands[0][0]; xi, yi = X-t, Y-t; f = z+zf
    for s in (-1, 1): _quad(k, *[(x+s*dw/2, y, h_) for y, h_ in ((-Y, z0), (-yi, z0), (-yi, z+dh), (-Y, z+dh))], main, .5, (-s, 0, 0))
    _quad(k, (x-dw/2, -Y, z+dh), (x-dw/2, -yi, z+dh), (x+dw/2, -yi, z+dh), (x+dw/2, -Y, z+dh), main, .5, (0, 0, -1))
    if arched:
        r = dw/2; A = _arch(r, dh-r*arched, arched)
        for s in (-1, 1): half = [q for q in A if q[0]*s >= -1e-6]; half = half if s < 0 else half[::-1]; k.prism([(s*r, dh)]+[(q[0], q[1]) for q in half]+([(0, dh)] if half[-1][1] < dh-1e-4 else []), t-.04, main, (x, -Y+t/2, z))
    for c in (f+CUT-.02, top-.01):                     # Closes the hollow wall where the upper part is taken off.
        if c < top:
            for a, b, e, g in ((-X, X, yi, Y), (-X, -xi, -yi, yi), (xi, X, -yi, yi), (-X, x-dw/2 if c < z+dh else X, -Y, -yi))+(((x+dw/2, X, -Y, -yi),) if c < z+dh else ()): _quad(k, (a+.01, e+.01, c), (b-.01, e+.01, c), (b-.01, g-.01, c), (a+.01, g-.01, c), 'ruin')
    with k.inside():
        for rot, W, D in ((0, xi, yi), (90, yi, xi), (180, xi, yi), (270, yi, xi)):
            with k.at(R(0, 0, rot)):
                for a, b, p in ((f-.02, f+.95, wains), (f+.95, top, inner)): _face(k, -W, W, a, b, hole if rot == 0 else None, -D, p, True)
                if rot: k.box((2*W, .07, .1), (0, -D+.03, f+.95), 'wooddark', b=.015)
        boards(k, -xi, xi, -yi, yi, f, floor)
    _quad(k, (x-dw/2, -Y-.02, f-.004), (x+dw/2, -Y-.02, f-.004), (x+dw/2, -yi+.02, f-.004), (x-dw/2, -yi+.02, f-.004), 'ruin'); _quad(k, (x-dw/2, -Y-.02, z0), (x+dw/2, -Y-.02, z0), (x+dw/2, -Y-.02, f-.004), (x-dw/2, -Y-.02, f-.004), 'ruin', None, (0, -1, 0))
    if note_: note(k, -xi, xi, -yi, yi, f, x, -Y, out, light, inside, foot, only, dw/2, deep)
    return xi, yi, f

def round_room(k, prof, ri, h, wall, door, n=14, zf=FLOOR, inner='plaster', floor='wood', out=2.0, front=None, gap=2, light='warm', inside=(0, -.4)):
    """A round room. prof lists (radius, height) of the outer wall from the ground up to h. The door stands in a flat piece of wall in front."""
    dw, dh = door; a0 = -math.pi/2+gap*math.pi/n; m = n-gap; A = [a0+2*math.pi*i/n for i in range(m+1)]; f = zf; P = lambda r, a, z: (r*math.cos(a), r*math.sin(a), z); V, F, U = [], [], []
    for r, z in prof: V += [P(r, a, z) for a in A]
    for j in range(len(prof)-1):
        for i in range(m): F.append((j*(m+1)+i, j*(m+1)+i+1, (j+1)*(m+1)+i+1, (j+1)*(m+1)+i)); c = 2*math.pi*prof[0][0]/n; U.append([(i*c, prof[j][1]), ((i+1)*c, prof[j][1]), ((i+1)*c, prof[j+1][1]), (i*c, prof[j+1][1])])
    k.add(V, F, wall, uv=U, rnd=.5)
    at = lambda z: next(b[0]+(a[0]-b[0])*(b[1]-z)/(b[1]-a[1]) for a, b in zip(prof, prof[1:]) if z <= b[1]+1e-6)
    for c in (f+CUT-.02, h-.01):
        for i in range(m): ro = at(c)-.01; _quad(k, P(ri+.01, A[i], c), P(ro, A[i], c), P(ro, A[i+1], c), P(ri+.01, A[i+1], c), 'ruin')
    with k.inside():
        for a, b, p in ((f-.02, f+.95, 'wood'), (f+.95, h, inner)):
            k.add([P(ri, q, z) for z in (a, b) for q in A], [(i+1, i, m+1+i, m+2+i) for i in range(m)], p, uv=[[((i+1)*.8, a), (i*.8, a), (i*.8, b), ((i+1)*.8, b)] for i in range(m)], rnd=.5)
        nb = 8; k.add([P(ri, 2*math.pi*i/18, f-.015) for i in range(18)], [tuple(range(18))], 'barkblack', rnd=.5)
        for i in range(nb):
            y0, y1 = -ri+2*ri*i/nb, -ri+2*ri*(i+1)/nb; g = lambda y: math.sqrt(max(0, ri*ri-y*y))
            if i == 0: g = lambda y: max(dw/2, .96*math.sqrt(max(0, ri*ri-y*y)))
            _quad(k, (-g(y0), y0+.012, f), (g(y0), y0+.012, f), (g(y1), y1-.012, f), (-g(y1), y1-.012, f), floor)
    # The flat front, from the ends of the round wall to the door.
    R0 = max(at(z) for z in (.3, 1.0)); ex = R0*math.sin(gap*math.pi/n)+.12; ey = ri*math.cos(gap*math.pi/n)-.1; y0 = -(front or R0+.02)
    for s in (-1, 1):
        a, b = sorted((s*dw/2, s*ex)); k.box((b-a, -ey-y0, h+.1), ((a+b)/2, (y0-ey)/2, -.1), wall, base=True, b=.03); _quad(k, (a+.02, y0+.02, f+CUT-.02), (b-.02, y0+.02, f+CUT-.02), (b-.02, -ey-.02, f+CUT-.02), (a+.02, -ey-.02, f+CUT-.02), 'ruin')
    k.box((dw+.06, -ey-y0-.02, h-dh), (0, (y0-ey)/2, dh), wall, base=True, b=.02); r = dw/2; Q = _arch(r, dh-r, 1.)
    for s in (-1, 1): half = [q for q in Q if q[0]*s >= -1e-6]; half = half if s < 0 else half[::-1]; k.prism([(s*r, dh)]+half, .24, wall, (0, y0+.13, 0))
    _quad(k, (-dw/2, y0-.02, f-.004), (dw/2, y0-.02, f-.004), (dw/2, -ey+.1, f-.004), (-dw/2, -ey+.1, f-.004), 'ruin')
    e = ri*.72; note(k, -e, e, -e, e, f, 0, y0, out, light, inside, 0., False, dw/2); k.rooms[-1]['round'] = ri
    return ri, y0, f

def leaf(k, w, h, hinge, side=-1, paint='wood', arched=1., band='iron', d=.09, knob='brass', swing=105):
    """A door leaf that turns round hinge, a place at its foot. side -1 hangs it on the left. It opens into the room."""
    e = .025; r = w/2-e; hh = h-e; mid = -side*w/2; P = ([(-r, .02)]+_arch(r, hh-r*arched, arched)+[(r, .02)]) if arched else [(-r, .02), (-r, hh), (r, hh), (r, .02)]
    with k.at(T(*hinge)), k.leaf(swing*(1 if side < 0 else -1)):
        k.prism(P, d, paint, (mid, 0, 0)); zt = hh-(r*arched if arched else .3)
        for z in (.35, zt-.05):
            for s in (-1, 1): k.box((2*r-.06, .035, .12), (mid, s*(d/2+.012), z), band, b=.008)
        for s in (-1, 1): k.box((.07, .07, .3), (mid-side*(r-.16), s*(d/2+.03), h*.45), knob, b=.015)

# --- furniture ---------------------------------------------------------------------------------
# Few and simple: it is seen for a moment through a door, or from 25 m above. Heroes and townspeople walk round it.
def _s(k, x0, x1, y0, y1, h): a, b = [k.stack[-1]@Vector(q) for q in ((x0, y0, 0), (x1, y1, h))]; k.solids.append([round(v, 3) for v in (min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), a.z, b.z)])
def table(k, x, y, w=1.3, d=.8, h=.78, top='woodpale', food=True, lamp=True):
    k.box((w, d, .1), (x, y, h-.05), top, b=.02); [k.box((.12, .12, h-.08), (x+s*(w/2-.12), y+q*(d/2-.12), 0), 'wooddark', base=True, b=.01) for s in (-1, 1) for q in (-1, 1)]; _s(k, x-w/2, x+w/2, y-d/2, y+d/2, h)
    if food: k.lathe([(.05, 0), (.17, .05), (.19, .09)], 8, 'clay', (x-w*.26, y+.06, h)); k.lathe([(.07, 0), (.08, .16), (.05, .2)], 7, 'glaze', (x+w*.3, y-.1, h))
    if lamp: k.lathe([(.07, 0), (.07, .1), (.05, .22), (.02, .3)], 7, 'glowlamp', (x+.04, y+.02, h+.02))
def stool(k, x, y, p='wooddark'): k.lathe([(.14, 0), (.12, .38), (.2, .4), (.2, .47)], 8, p, (x, y, 0))
def bed(k, x, y, cloth='clothred', w=1.0, L=1.9, rot=0):
    with k.at(T(x, y, 0)@R(0, 0, rot)): k.box((w, L, .34), (0, 0, 0), 'wooddark', base=True, b=.02); k.box((w-.08, L*.68, .16), (0, -L*.14, .32), cloth, base=True, b=.05); k.box((w-.2, .36, .16), (0, L*.33, .34), 'clothcream', base=True, b=.05); k.box((w+.06, .1, .8), (0, L/2, 0), 'wooddark', base=True, b=.02); _s(k, -w/2, w/2, -L/2, L/2, .5)
def shelf(k, x, y, w=1.6, h=1.9, rot=0, goods=('clay', 'glaze', 'clothgold', 'brass', 'clothteal')):
    with k.at(T(x, y, 0)@R(0, 0, rot)):
        for s in (-1, 1): k.box((.08, .36, h), (s*w/2, 0, 0), 'wooddark', base=True, b=.01)
        for j, z in enumerate((.3, .85, 1.4)):
            k.box((w, .36, .06), (0, 0, z), 'woodpale', b=.01); q = -w/2+.2
            while q < w/2-.12: a = k.u(.16, .28); b = k.u(.18, .36); k.box((a, .22, b), (q, -.02, z+.03), goods[k.r.randrange(len(goods))], base=True, b=.03); q += a+k.u(.06, .2)
        _s(k, -w/2, w/2, -.18, .18, h)
def rug(k, x, y, w=1.7, d=1.2, p='clothred', edge='clothgold'): _quad(k, (x-w/2, y-d/2, .012), (x+w/2, y-d/2, .012), (x+w/2, y+d/2, .012), (x-w/2, y+d/2, .012), edge); e = .13; _quad(k, (x-w/2+e, y-d/2+e, .02), (x+w/2-e, y-d/2+e, .02), (x+w/2-e, y+d/2-e, .02), (x-w/2+e, y+d/2-e, .02), p)
def hearth(k, x, y, w=1.4, h=2.4, rot=0, p='brick'):
    """A fireplace with a low bed of embers, not a blaze."""
    with k.at(T(x, y, 0)@R(0, 0, rot)):
        for s in (-1, 1): k.box((.3, .6, 1.0), (s*(w/2-.15), 0, 0), p, base=True, b=.02)
        k.box((w, .6, h-1.0), (0, 0, 1.0), p, base=True, b=.02); k.box((w+.2, .74, .12), (0, -.03, 1.06), 'ruin', b=.02); k.box((w-.6, .06, 1.0), (0, .24, 0), 'barkblack', base=True); k.box((w-.62, .4, .12), (0, 0, 0), 'coal', base=True, b=.03); [k.lathe([(.11, 0), (.09, .08), (.02, .13)], 6, 'glowember', (q, -.02, .1)) for q in (-.2, .02, .22)]; _s(k, -w/2, w/2, -.3, .3, h)
def counter(k, x, y, w=2.2, d=.6, p='wood', top='woodpale', rot=0):
    with k.at(T(x, y, 0)@R(0, 0, rot)): k.box((w, d, .92), (0, 0, 0), p, base=True, b=.02); k.box((w+.16, d+.14, .1), (0, 0, .96), top, b=.02); k.lathe([(.09, 0), (.09, .12), (.06, .26), (.02, .34)], 7, 'glowlamp', (w*.32, 0, 1.02)); k.box((.4, .28, .06), (-w*.2, 0, 1.03), 'ticket', (0, 0, 9), b=.01); _s(k, -w/2, w/2, -d/2, d/2, 1.0)
def bench(k, x, y, w=1.6, rot=0, p='wood'):
    with k.at(T(x, y, 0)@R(0, 0, rot)): k.box((w, .38, .09), (0, 0, .42), p, b=.015); [k.box((.1, .32, .4), (s*(w/2-.15), 0, 0), 'wooddark', base=True, b=.01) for s in (-1, 1)]; _s(k, -w/2, w/2, -.19, .19, .46)
def cases(k, x, y, big=.8): s = big; k.box((s, s*.6, s*.62), (x, y, 0), 'rust', base=True, b=.04); k.box((s*.7, s*.5, s*.34), (x+.03, y, s*.62), 'woodteal', (0, 0, 8), base=True, b=.04); k.box((s*1.02, .06, s*.64), (x-.0, y-s*.12, 0), 'brass', base=True, b=.01); _s(k, x-s/2, x+s/2, y-s*.3, y+s*.3, s)
def sacks(k, x, y): [k.lathe([(.18*q, 0), (.27*q, .14*q), (.24*q, .38*q), (.1*q, .5*q), (.13*q, .56*q)], 8, 'clothcream', (x+a, y+b, 0)) for a, b, q in ((0, 0, 1.2), (.42, .08, 1.), (.18, -.32, .9))]; _s(k, x-.3, x+.7, y-.5, y+.3, .6)
def furnish(k, floor):
    """Use as: with furnish(k, f): ... Puts the origin on the floor and marks the parts as indoors, so they get less of the texture."""
    class _F:
        def __enter__(s): s.a = k.at(T(0, 0, floor)); s.b = k.inside(); s.a.__enter__(); s.b.__enter__()
        def __exit__(s, *q): s.b.__exit__(*q); s.a.__exit__(*q)
    return _F()

__all__ = [n for n in globals() if not n.startswith("__")]          # _s and _quad too.
