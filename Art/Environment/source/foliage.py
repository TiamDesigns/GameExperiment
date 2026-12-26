"""Leaves as painted, cut-out cards. Every plant shares one texture (atlas.py) and gets its color from vertex colors.
A Leaves object belongs to a Kit and becomes its own mesh, so the game can treat leaves apart from trunks."""
import math, colorsys
from mathutils import Vector, noise
from atlas import CELLS
from atlas2 import CELLS2
LIGHT = False      # run.py turns this on for the light copies that forests are filled with: fewer, larger cards.
# dark, mid, light (sRGB). Undersides fall to the dark one, tops catch the light one.
RAMP = {'willow': ('1b2d22','486a36','9cb05a'), 'ember': ('222c1f','56632f','aa9a48'), 'leafteal': ('12302f','2c6156','7fb09a'), 'fernteal': ('14413f','2b7a70','86cdb4'),
        'leaf': ('1f2f2a','4a6637','a3ac58'), 'leafdry': ('35351f','77733c','c8b970'), 'sage': ('33473f','6c8673','b9c9a4'), 'pine': ('10262b','264f45','6f9a68'), 'cypress': ('12292a','28493a','668a55'),
        'palm': ('23392f','557a3f','b7bd62'), 'blossom': ('5c2a4c','b75d80','f2b9b4'), 'maple': ('4a1c22','a8442a','ec9a4a'), 'grass': ('4a3f28','94803f','dcc77a'), 'petal': ('7a2440','cf5148','f7ae62'), 'agave': ('1f4650','4f8b86','b4dcb4'), 'bamboo': ('3a5230','71903f','c5cc74'),
        'spruce': ('11282a','2c5644','7fa56e'), 'pineboreal': ('1b3029','466a42','9fb468'), 'birch': ('33452a','7a9a40','d0d670'), 'beech': ('20382a','4f7c3a','a9c25c'), 'jungle': ('10302a','2f7040','8fc060'), 'junglepale': ('1f4a30','58963e','bfd668'), 'meadow': ('2c4a2a','649040','bccf68'), 'hay': ('5a4a2c','a48d4a','ead594'),
        'moss': ('2f4426','6c8a38','bcc860'), 'mosscool': ('24423a','4f7f5c','a2c48a'), 'lichen': ('6f7a6c','aab8a0','eceedd'), 'heath': ('34402c','6d7d42','b7b468'), 'heathred': ('4a2630','96503c','dc9a58'), 'litter': ('4a3024','93623a','d6a65e'), 'litterdark': ('2c241e','5c4630','94744a'),
        'snow': ('7f98c2','b9cbe4','e9f1fa'), 'white': ('a9adc0','e6e4e6','fffdf6'), 'yellow': ('a8741e','eebc3c','ffe88a'), 'violet': ('4c3a7c','8c70bc','cdb6ea'), 'poppy': ('7c2028','d8493a','f89a62'), 'pad': ('1d4632','4c8a4a','a8c868')}
STYLE = {'willow': 'droop', 'ember': 'point', 'leafteal': 'point', 'leaf': 'round', 'leafdry': 'point', 'sage': 'point', 'pine': 'needle', 'cypress': 'needle', 'blossom': 'round', 'maple': 'maple', 'petal': 'round', 'fernteal': 'point', 'palm': 'point', 'grass': 'grass', 'bamboo': 'point', 'birch': 'birch', 'beech': 'birch', 'jungle': 'broad', 'junglepale': 'broad', 'heath': 'heath', 'heathred': 'heath', 'spruce': 'conifer', 'pineboreal': 'conifer', 'moss': 'heath', 'snow': 'conifer'}
# lift: how far tips stand off the surface. bend: how much they fall. size: card height against clump radius.
LOOK = {'birch': dict(cells=('birch', 'birch_b'), lift=.50, bend=.45, size=.74, squash=1.0, dens=1.0), 'broad': dict(cells=('broad', 'broad_b'), lift=.42, bend=.45, size=.80, squash=1.0, dens=.9), 'heath': dict(cells=('heath', 'heath_b'), lift=.7, bend=.2, size=.9, squash=1.0, dens=1.0),
        'conifer': dict(cells=('spruce_a', 'spruce_b'), lift=.30, bend=.35, size=.80, squash=.9, dens=.95),
        'droop': dict(cells=('droop_a', 'droop_b'), lift=.22, bend=.95, size=.86, squash=1.0, dens=1.25), 'point': dict(cells=('point_a', 'point_b'), lift=.66, bend=.22, size=.90, squash=1.0, dens=1.0),
        'round': dict(cells=('round_a', 'round_b'), lift=.45, bend=.35, size=.60, squash=1.0, dens=1.1), 'needle': dict(cells=('needle', 'needle'), lift=.40, bend=.25, size=.66, squash=1.05, dens=1.1),
        'maple': dict(cells=('maple', 'maple'), lift=.50, bend=.4, size=.72, squash=1.0, dens=1.55), 'grass': dict(cells=('grass', 'grass'), lift=.9, bend=.3, size=.8, squash=1., dens=1.)}
def lin(h): return [(lambda x: x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (0, 2, 4)]
def ramp(p, t):
    d, m, l = [lin(x) for x in RAMP[p]]; t = max(0, min(1, t)); a, b, f = (d, m, t*2) if t < .5 else (m, l, t*2-1); return [x+(y-x)*f for x, y in zip(a, b)]
def cell(n, u, v):
    """Position inside a cell; v 0 is the foot of the tuft."""
    x, y, w, h = CELLS[n] if n in CELLS else CELLS2[n]; e = .004; return ((x+w*(e+(1-2*e)*u))/2048, 1-(y+h*(e+(1-2*e)*(1-v)))/2048)
class Leaves:
    def __init__(s, kit): s.k = kit; s.v, s.f, s.uv, s.col, s.n = [], [], [], [], []; s.sheet = []; s.pv, s.pf = [], []
    def quadstrip(s, P, sd, W, cname, C, N, flip=False, v0=0., v1=1., fold=0):
        """A bent ribbon through points P, W wide, along direction sd. fold raises both sides, so it catches light."""
        N = [Vector(q) for q in N] if isinstance(N, list) else Vector(N); M = s.k.stack[-1]; m3 = M.to_3x3(); o = len(s.v); n = len(P)-1; cols = 3 if fold else 2
        for i, p in enumerate(P):
            t = i/n; q = sd if not isinstance(sd, list) else sd[i]
            for j in range(cols):
                a = j/(cols-1)*2-1; s.v.append(M@(Vector(p)+q*(a*W/2)+(N[i] if isinstance(N, list) else N)*(abs(a)*fold*W/2))); s.uv.append(cell(cname, (1-a)/2 if flip else (1+a)/2, v0+(v1-v0)*t)); s.col.append(C[i]); s.n.append((m3@(N[i] if isinstance(N, list) else N)).normalized())
        for i in range(n):
            for j in range(cols-1): a = o+i*cols+j; s.f.append((a, a+1, a+1+cols, a+cols)); s.sheet.append(cname in CELLS2)
    def clump(s, c, rad, paint, size=None, style=None, lump=.16, flat_bottom=.3, droop=None, lift=None, dens=1., core=True, up=0., low=1.75):
        """A rounded mass of tufts laid like thatch from the top down, over a solid painted middle."""
        k = s.k; r = k.r; st = LOOK[style or STYLE[paint]]; c = Vector(c); rad = Vector((rad,)*3 if isinstance(rad, (int, float)) else rad); R_ = (rad.x+rad.y)/2; seed = Vector((r.uniform(0, 99), 0, 0))
        H = max(.08 if size else .16, min(1.25, size or st['size']*(.35+.62*R_)*1.15)); bend = st['bend'] if droop is None else droop; lf = st['lift'] if lift is None else lift
        bump = lambda d: 1+lump*2*noise.noise(d*1.6+seed)
        def surf(d):
            p = Vector([d[i]*rad[i] for i in range(3)])*bump(d)
            if d.z < 0: p.z *= 1-flat_bottom
            return p
        nrm = lambda d: (Vector([d[i]/rad[i] for i in range(3)]).normalized()+Vector((0, 0, .30))).normalized()
        tone = lambda d, e=0: .10+.72*(d.z*.5+.5)**1.15+e
        M = k.stack[-1]; m3 = M.to_3x3()
        if LIGHT: H *= 1.65; dens *= .62
        if core:
            n, m = (8, 4) if LIGHT else (12, 6); cv = 'carpet2' if st['cells'][0] in CELLS2 else 'carpet'; o = len(s.v)
            for j in range(m+1):
                th = math.pi*j/m*(.98)+.02
                for i in range(n+1):
                    a = 2*math.pi*i/n; d = Vector((math.sin(th)*math.cos(a), math.sin(th)*math.sin(a), math.cos(th))); s.v.append(M@(c+surf(d)*.84)); q = min(.47, th/math.pi*.62); s.uv.append(cell(cv, .5+q*math.sin(a)*.98, .5+q*math.cos(a)*.98)); s.col.append([x*.78 for x in ramp(paint, tone(d, -.06))]); s.n.append((m3@nrm(d)).normalized())
            for j in range(m):
                for i in range(n): a = o+j*(n+1)+i; s.f.append((a, a+n+1, a+n+2, a+1)); s.sheet.append(cv == 'carpet2')
        o = len(s.pv)                                      # An unseen outer shell, so buds and berries can find the surface.
        for j in range(7):
            for i in range(12): th = math.pi*j/6*.98+.02; a = 2*math.pi*i/12; d = Vector((math.sin(th)*math.cos(a), math.sin(th)*math.sin(a), math.cos(th))); s.pv.append(M@(c+surf(d)*1.02))
        s.pf += [(o+j*12+i, o+j*12+(i+1) % 12, o+(j+1)*12+(i+1) % 12, o+(j+1)*12+i) for j in range(6) for i in range(12)]
        L = sum(rad)/3; rows = max(2, round(low*L/(H*.44)*dens**.5)); turn = r.uniform(0, 6)
        for j in range(rows+1):
            th = low*(j+.15)/(rows+.6)
            if j == 0: th = .16
            m = max(3, round(2*math.pi*math.sin(th)*R_/(H*.60)*st['dens']*dens)) if j else 4
            for i in range(m):
                a = turn+2*math.pi*(i+(j % 2)*.5)/m+r.uniform(-.14, .14); t2 = th+r.uniform(-.06, .06); d = Vector((math.sin(t2)*math.cos(a), math.sin(t2)*math.sin(a), math.cos(t2))); N0 = nrm(d)
                out = Vector((math.cos(a), math.sin(a), 0)); td = (out*math.cos(t2)-Vector((0, 0, math.sin(t2)))).normalized(); lf2 = lf*r.uniform(.8, 1.25)*(1.35 if j == 0 else 1); dr = (td*math.cos(lf2)+N0*math.sin(lf2)+Vector((0, 0, up))).normalized(); h = H*r.uniform(.84, 1.14); w = h*st['squash']*r.uniform(.94, 1.1)
                sd = dr.cross(N0).normalized(); p = c+surf(d)*.90-dr*h*.20; P = [p]; q = dr.copy(); sg = 1 if LIGHT else 3 if h > .5 else 2
                for _ in range(sg): p = p+q*h/sg; P.append(p); q = (q+Vector((0, 0, -bend/sg))).normalized()
                e = r.uniform(-.09, .09); hue = r.uniform(.93, 1.07); C = []
                for x in range(sg+1): z = ramp(paint, tone(d, e-.13+.24*x/sg)); C.append([z[0]*hue, z[1], z[2]/hue])
                s.quadstrip(P, sd, w, st['cells'][r.random() > .5], C, N0, r.random() > .5)
    def strands(s, c, rad, paint, n, L, w=.26, z=-.1):
        """Willow ropes hanging from the rim of a clump: two crossed ribbons each."""
        r = s.k.r; c = Vector(c)
        for i in range(n):
            a = 2*math.pi*(i+r.uniform(-.25, .25))/n; q = r.uniform(.80, .98); p = c+Vector((math.cos(a)*rad[0]*q, math.sin(a)*rad[1]*q, rad[2]*z)); l = L*r.uniform(.62, 1.15); out = Vector((math.cos(a), math.sin(a), 0)); sg = 4; P = [p+out*(.10*math.sin(t*2.2/sg)*l)-Vector((0, 0, l*t/sg)) for t in range(sg+1)]; b = r.uniform(0, 3.1); e = r.uniform(-.06, .10); cn = ('strand_a', 'strand_b')[i % 2]
            for k_ in (0, 1): sd = Vector((math.cos(b+k_*1.57), math.sin(b+k_*1.57), 0)); s.quadstrip(P, sd, w, cn, [ramp(paint, .36+e+.50*t/sg) for t in range(sg+1)], [(out+Vector((0, 0, .5))).normalized()]*(sg+1), v0=1., v1=1-min(1, max(.45, l/1.5)) if 0 else 0.)
    def frond(s, base, d, L, W, paint, cname='frond', bend=1.0, seg=5, t0=.15, t1=.85, fold=.35):
        if LIGHT: seg = max(1, seg//2); fold = 0
        p = Vector(base); d = Vector(d).normalized(); P, N, S_ = [p.copy()], [], []
        for i in range(seg+1):
            sd = d.cross(Vector((0, 0, 1))); sd = sd.normalized() if sd.length > .02 else Vector((1, 0, 0)); S_.append(sd); N.append(sd.cross(d).normalized())
            if i < seg: p = p+d*L/seg; P.append(p.copy()); d = (d+Vector((0, 0, -bend/seg*(.5+1.2*i/seg)))).normalized()
        e = s.k.r.uniform(-.08, .08); s.quadstrip(P, S_, W, cname, [ramp(paint, t0+(t1-t0)*i/seg+e) for i in range(seg+1)], N, s.k.r.random() > .5, fold=fold)
    def tuft(s, base, H, paint, n=3, cname='grass', lean=.25, t0=.1, t1=.9, w=1.):
        r = s.k.r; b = Vector(base); a0 = r.uniform(0, 3)
        for i in range(n):
            a = a0+math.pi*i/n; sd = Vector((math.cos(a), math.sin(a), 0)); o = Vector((-sd.y, sd.x, 0))*r.uniform(-lean, lean); h = H*r.uniform(.85, 1.1); s.quadstrip([b-Vector((0, 0, h*.05)), b+Vector((0, 0, h*.5))+o*h*.35, b+Vector((0, 0, h))+o*h], sd, h*w, cname, [ramp(paint, t0+(t1-t0)*q) for q in (0, .5, 1)], Vector((0, -.2, 1)).normalized())
    def cone(s, c, r, h, paint, n=9, rows=3, t0=.05, t1=.5, wave=.0):
        """The dark middle of a conifer: a cone of needles, foot at c."""
        c = Vector(c); n = 6 if LIGHT else n; o = len(s.v); M = s.k.stack[-1]; m3 = M.to_3x3()
        for j in range(rows+1):
            t = j/rows; q = r*(1-t)**.85+.01
            for i in range(n+1): a = 2*math.pi*i/n; e = q*(1+wave*math.sin(a*3+j)); s.v.append(M@(c+Vector((e*math.cos(a), e*math.sin(a), h*t)))); s.uv.append(cell('carpet2', .02+.96*(i/n), .02+.96*(1-t))); s.col.append(ramp(paint, t0+(t1-t0)*t)); s.n.append((m3@Vector((math.cos(a), math.sin(a), .5))).normalized())
        for j in range(rows):
            for i in range(n): a = o+j*(n+1)+i; s.f.append((a, a+1, a+n+2, a+n+1)); s.sheet.append(True)
    def flat(s, c, r, paint, cname, tone=.6, up=.12, tilt=(0, 0), spread=.25, turn=None):
        """A patch on the ground, slightly domed, seen from above."""
        k = s.k.r; c = Vector(c); a = k.uniform(0, 6.28) if turn is None else turn; o = len(s.v); M = s.k.stack[-1]; m = 1 if LIGHT else 2; rx, ry = (r, r) if isinstance(r, (int, float)) else r
        for j in range(m+1):
            for i in range(m+1):
                u, v = i/m, j/m; x, y = (u*2-1), (v*2-1); d = max(0, 1-(x*x+y*y)/1.7); X, Y = x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)
                s.v.append(M@(c+Vector((X*rx, Y*ry, up*d+X*rx*tilt[0]+Y*ry*tilt[1])))); s.uv.append(cell(cname, u, v)); s.col.append(ramp(paint, tone+spread*(d-.5))); s.n.append((X*.35, Y*.35, 1))
        for j in range(m):
            for i in range(m): b = o+j*(m+1)+i; s.f.append((b, b+1, b+m+2, b+m+1)); s.sheet.append(cname in CELLS2)
    def cross(s, base, H, W, paint, cname, n=2, lean=.12, t0=.15, t1=.95):
        """n upright cards through one point, as light as grass can get."""
        r = s.k.r; b = Vector(base); a0 = r.uniform(0, 3.1)
        for i in range(n):
            a = a0+math.pi*i/n; sd = Vector((math.cos(a), math.sin(a), 0)); o = Vector((-sd.y, sd.x, 0))*r.uniform(-lean, lean)*H; h = H*r.uniform(.88, 1.08); s.quadstrip([b-Vector((0, 0, h*.04)), b+Vector((0, 0, h))+o], sd, W, cname, [ramp(paint, t0), ramp(paint, t1)], Vector((0, -.15, 1)).normalized())
    def build(s, name, lights=()):
        """lights: (point, radius) of small fires. Leaves close to one pick up its color."""
        import bpy
        if not s.f: return None
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in s.v], [], s.f); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for f in s.f for i in f for c in s.uv[i]]); C = []
        for p, c in zip(s.v, s.col):
            g = 0
            for q, R_ in lights:
                d = (p-q).length_squared/(R_*R_)
                if d < 6: g += math.exp(-d)
            g = min(1, g*.30); C += [min(1, c[0]*(1+.9*g)+.30*g), min(1, c[1]*(1+.35*g)+.095*g), c[2]*(1-.35*g), 1]
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C); me.color_attributes.active_color = a; me.polygons.foreach_set('material_index', [int(x) for x in s.sheet]); me.shade_smooth(); me.normals_split_custom_set_from_vertices([tuple(Vector(n).normalized()) for n in s.n]); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob
