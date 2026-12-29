"""Modelling helpers for the environment set. A Kit collects parts, then build() makes one mesh. Units are metres."""
import math, random
import numpy as np
from mathutils import Matrix, Vector, Euler, noise
import nt_look as look, foliage

def R(x=0, y=0, z=0): return Euler([math.radians(a) for a in (x, y, z)]).to_matrix().to_4x4()
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def S(x=1, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))

class Kit:
    def __init__(s, seed=1):
        s.v, s.f, s.paint, s.uv, s.rnd, s.cn, s.grad = [], [], [], [], [], [], []
        s.stack = [Matrix()]; s.r = random.Random(seed); s.tubes = []; s.part, s.np = [], 0; s.L = foliage.Leaves(s)
        s.rooms, s.solids, s.doors, s.indoors = [], [], [], []      # Notes from assets_rooms.py: rooms, furniture, door leaves and the parts that are only seen indoors.
    def at(s, m): return _At(s, m)
    def inside(s): return _Mark(s, s.indoors)
    def leaf(s, swing):
        """Parts added inside this block become one door leaf that turns round the current origin."""
        M = s.stack[-1]; return _Mark(s, s.doors, hinge=M@Vector(), swing=swing*(1 if M.determinant() > 0 else -1))
    def carve(s, lo, hi):
        """Takes out every part that reaches into a box, to clear a doorway of posts and rails."""
        B = {}
        for f, n in zip(s.f, s.part): B.setdefault(n, []).extend(f)
        out = {n for n, q in B.items() if all(min(s.v[i][a] for i in q) < hi[a] and max(s.v[i][a] for i in q) > lo[a] for a in range(3))}
        for n in ('f', 'uv', 'rnd', 'cn', 'paint', 'part'): setattr(s, n, [x for x, y in zip(getattr(s, n), s.part if n != 'part' else list(s.part)) if y not in out])
    def u(s, a, b): return s.r.uniform(a, b)
    def add(s, V, F, paint, uv=None, smooth=False, fix=False, normal=None, grad=None, rnd=None, wood=None):
        """Adds one part. fix turns faces outward, for convex parts only."""
        M = s.stack[-1]; o = len(s.v); V = [Vector(p) for p in V]
        if fix:
            c = sum(V, Vector())/len(V); G = []
            for f in F:
                nn = _norm(V, f); fc = sum((V[i] for i in f), Vector())/len(f)
                G.append(f if nn.dot(fc-c) >= 0 else f[::-1])
            F = G
        if M.determinant() < 0: F = [f[::-1] for f in F]; uv = [x[::-1] for x in uv] if uv else None
        rd = s.r.random() if rnd is None else rnd; s.np += 1
        for i, f in enumerate(F):
            if uv: q = uv[i]
            else:
                n = _norm(V, f); a = max(range(3), key=lambda k: abs(n[k]))
                ax = [(1, 2), (0, 2), (0, 1)][a]
                if wood is not None and wood in ax: ax = (wood, ax[0] if ax[1] == wood else ax[1])
                q = [(V[j][ax[0]]+rd*7, V[j][ax[1]]+(rd*5 if wood is not None else 0)) for j in f]
            s.f.append(tuple(j+o for j in f)); s.paint.append(paint); s.part.append(s.np); s.uv.append(q); s.rnd.append(rd); s.cn.append(normal[i] if normal else None)
        s.v += [M@p for p in V]; s.grad += list(grad) if grad else [None]*len(V)
    # --- hard-surface parts -------------------------------------------------
    def box(s, size, loc=(0, 0, 0), paint='wood', rot=(0, 0, 0), b=.03, taper=1.0, base=False):
        """Chamfered box. base puts the origin at the bottom; taper scales the top."""
        hx, hy, hz = [d/2 for d in size]; b = min(b, .45*min(hx, hy, hz)*2/2); V = []; ix = {}
        C = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for c in C:
            for a in range(3):
                p = [c[0]*(hx-b), c[1]*(hy-b), c[2]*(hz-b)]; p[a] += c[a]*b
                if c[2] > 0: p[0] *= taper; p[1] *= taper
                if base: p[2] += hz
                ix[c, a] = len(V); V.append(p)
        F = []
        for a in range(3):
            o = [k for k in range(3) if k != a]
            for sg in (-1, 1):
                q = []
                for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    c = [0]*3; c[a] = sg; c[o[0]] = s1; c[o[1]] = s2; q.append(ix[tuple(c), a])
                F.append(tuple(q))
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    c0 = [0]*3; c0[a] = -1; c0[o[0]] = s1; c0[o[1]] = s2; c1 = list(c0); c1[a] = 1
                    F.append((ix[tuple(c0), o[0]], ix[tuple(c1), o[0]], ix[tuple(c1), o[1]], ix[tuple(c0), o[1]]))
        F += [tuple(ix[c, a] for a in range(3)) for c in C]
        w = max(range(3), key=lambda k: size[k]) if look.PAINTS.get(paint, ('',)*4)[3] == 'grain' else None
        with s.at(T(*loc)@R(*rot)): s.add(V, F, paint, fix=True, wood=w)
    def lathe(s, prof, n=12, paint='stoneblock', loc=(0, 0, 0), rot=(0, 0, 0), a0=0, caps=True, wob=0, flute=0):
        """Spins (radius, height) points round Z. Listed bottom to top."""
        V, F, U = [], [], []; L = 0; rm = max(r for r, _ in prof)
        for i, (r, z) in enumerate(prof):
            if i: L += math.hypot(r-prof[i-1][0], z-prof[i-1][1])
            for k in range(n):
                a = 2*math.pi*k/n+math.radians(a0); q = r*(1+s.u(-wob, wob))*(1-(flute if k % 2 else 0))
                V.append((q*math.cos(a), q*math.sin(a), z))
        L = [0]
        for i in range(1, len(prof)): L.append(L[-1]+math.hypot(prof[i][0]-prof[i-1][0], prof[i][1]-prof[i-1][1]))
        c = 2*math.pi*rm/n
        for i in range(len(prof)-1):
            for k in range(n):
                k2 = (k+1) % n
                F.append((i*n+k, i*n+k2, (i+1)*n+k2, (i+1)*n+k)); U.append([(k*c, L[i]), ((k+1)*c, L[i]), ((k+1)*c, L[i+1]), (k*c, L[i+1])])
        if caps:
            m = len(prof)-1
            for i, rv in ((0, True), (m, False)):
                if prof[i][0] > .001:
                    f = tuple(i*n+k for k in range(n)); f = f[::-1] if rv else f; F.append(f); U.append([(V[j][0], V[j][1]) for j in f])
        with s.at(T(*loc)@R(*rot)): s.add(V, F, paint, uv=U)
    def cyl(s, r, h, loc=(0, 0, 0), paint='wood', n=10, r2=None, rot=(0, 0, 0), b=.02):
        r2 = r if r2 is None else r2; b = min(b, r*.4, r2*.4, h*.3)
        wood = look.PAINTS.get(paint, ('',)*4)[3] == 'grain'
        with s.at(T(*loc)@R(*rot)):
            k = len(s.uv); s.lathe([(r-b, 0), (r, b), (r2, h-b), (r2-b, h)], n, paint)
            if wood:
                for i in range(k, len(s.uv)): s.uv[i] = [(q[1], q[0]) for q in s.uv[i]]
    def beam(s, p, q, w=.16, d=None, paint='wood', b=.02, round_=0):
        """Timber from p to q; round_ gives a pole with that many sides."""
        p, q = Vector(p), Vector(q); L = (q-p).length; d = d or w
        m = (q-p).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        with s.at(Matrix.Translation(p)@m):
            if round_: s.cyl(w/2, L, paint=paint, n=round_, r2=d/2)
            else: s.box((w, d, L), paint=paint, b=b, base=True)
    def prism(s, poly, depth, paint, loc=(0, 0, 0), rot=(0, 0, 0)):
        """Extrudes an outline in XZ along Y, centred. Concave outlines are fine."""
        n = len(poly); A = sum(poly[i][0]*poly[(i+1) % n][1]-poly[(i+1) % n][0]*poly[i][1] for i in range(n))
        if A < 0: poly = poly[::-1]
        V = [(x, -depth/2, z) for x, z in poly]+[(x, depth/2, z) for x, z in poly]
        F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
        with s.at(T(*loc)@R(*rot)): s.add(V, F, paint)
    def grid(s, fn, nu, nv, paint, thick=.12, under=None, uvs=None):
        """A sheet p=fn(u,v), u and v from 0 to 1, given thickness downward. Used for roofs and cloth."""
        P = [[Vector(fn(i/nu, j/nv)) for i in range(nu+1)] for j in range(nv+1)]; w = nu+1; V = [p for r in P for p in r]
        F, U = [], []; lu = max(sum((r[i+1]-r[i]).length for i in range(nu)) for r in P); lv = sum((P[j+1][nu//2]-P[j][nu//2]).length for j in range(nv))
        for j in range(nv):
            for i in range(nu):
                f = (j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i); F.append(f); U.append([((k % w)/nu*lu, (k//w)/nv*lv) for k in f])
        N = [Vector() for _ in V]
        for f in F:
            n = _norm(V, f)
            for k in f: N[k] += n
        up = sum((n.z for n in N)) >= 0
        if not up: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]; N = [-n for n in N]
        rd = s.r.random(); s.add(V, F, paint, uv=U, rnd=rd)
        o = len(V); B = [v-n.normalized()*thick for v, n in zip(V, N)]
        ring = [i for i in range(w)]+[j*w+nu for j in range(1, nv+1)]+[nv*w+i for i in range(nu-1, -1, -1)]+[j*w for j in range(nv-1, 0, -1)]
        E = []
        for a, b in zip(ring, ring[1:]+ring[:1]): E.append((b, a, a+o, b+o) if up else (a, b, b+o, a+o))
        s.add(V+B, [tuple(k+o for k in f[::-1]) for f in F]+E, under or paint, rnd=rd)
    def tube(s, pts, rad, n=8, paint='bark', cap=True):
        """Tapered tube along points; rad is one radius per point."""
        P = [Vector(p) for p in pts]; V, F, U = [], [], []; x = None; L = 0; f0 = len(s.f)
        for i, p in enumerate(P):
            t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized()
            x = (Vector((1, 0, 0)) if abs(t.x) < .9 else Vector((0, 1, 0))) if x is None else x
            x = (x-t*x.dot(t)).normalized(); y = t.cross(x)
            for k in range(n): a = 2*math.pi*k/n; V.append(p+(x*math.cos(a)+y*math.sin(a))*rad[i])
        for i in range(len(P)-1):
            l2 = L+(P[i+1]-P[i]).length; c = 2*math.pi*rad[0]/n
            for k in range(n):
                k2 = (k+1) % n; F.append((i*n+k, i*n+k2, (i+1)*n+k2, (i+1)*n+k)); U.append([(L, k*c), (L, k*c+c), (l2, k*c+c), (l2, k*c)])
            L = l2
        if cap:
            m = (len(P)-1)*n
            for f in (tuple(range(n))[::-1], tuple(m+k for k in range(n))): F.append(f); U.append([(0, 0)]*n)
        s.add(V, F, paint, uv=U); s.tubes.append((f0, len(s.f), P, rad, n))
    # --- roofs --------------------------------------------------------------
    def gable(s, w, d, h, z, paint='tilered', over=.6, thick=.22, sag=.2, wall=None, trim='wooddark'):
        """Ridge along X, sagging in the middle. w along X, d along Y."""
        W, D = w/2+over, d/2+over; dz = h*over/(d/2); z0 = z; z = z+sag*.5+.075*h+thick*.8
        for sg in (-1, 1):
            def fn(u, v, sg=sg):
                x = -W+2*W*u; k = sag*(1-(x/W)**2)
                return x, sg*D*(1-v), z-dz+(h+dz)*v-k*(.4+.6*v)-.10*h*math.sin(math.pi*v)
            s.grid(fn, 8, 5, paint, thick, trim)
        for sx in (-1, 1):
            if wall: s.prism([(-d/2, z0-.02), (d/2, z0-.02), (d/2-.02, z-.22), (d/4, z+h*.40-sag-thick*.6), (0, z+h-sag-thick), (-d/4, z+h*.40-sag-thick*.6), (-d/2+.02, z-.22)], .12, wall, (sx*(w/2-.06), 0, 0), (0, 0, 90))
            for sg in (-1, 1): s.beam((sx*W, sg*(D+.04), z-dz-.08), (sx*W, 0, z+h+.02), .2, .34, trim)
        for sx in (-1, 1): s.beam((sx*(W+.3), 0, z+h+.16), (0, 0, z+h+.12-sag), .34, .3, trim, b=.06)
    def hip(s, w, d, h, z, paint='tileteal', over=.8, lift=.55, top=.0, thick=.14, trim='woodred', cap='trimgold', ridge=.3, n=10):
        """Curved East Asian roof with raised corners. ridge is the flat top length as a share of w; top the flat depth."""
        W, D = w/2+over, d/2+over; tw, td = w/2*ridge, d/2*top
        def pt(side, u, v):
            a = 2*u-1; prof = v**1.0*.45+.55*v**2.2
            ex, ey = W+(tw-W)*v, D+(td-D)*v; zz = z+h*prof+lift*abs(a)**3*(1-v)**2; k = 1+.05*abs(a)**4*(1-v)
            return {0: (a*ex*k, -ey*k, zz), 1: (ex*k, a*ey*k, zz), 2: (-a*ex*k, ey*k, zz), 3: (-ex*k, -a*ey*k, zz)}[side]
        for sd in range(4): s.grid(lambda u, v, sd=sd: pt(sd, u, v), n, 5, paint, thick, trim)
        for sd in range(4):
            P = [Vector(pt(sd, 0, v/6))+Vector((0, 0, .05)) for v in range(7)]
            o = P[0]-P[1]; P.insert(0, P[0]+Vector((o.x*.35, o.y*.35, .16))); s.tube(P, [.09, .16]+[.15]*6, 6, cap)
        if ridge > .02:
            s.box((tw*2+.4, .34, .4), (0, 0, z+h+.12), cap, b=.06)
            for sx in (-1, 1): s.tube([(sx*tw, 0, z+h+.1), (sx*(tw+.22), 0, z+h+.4), (sx*(tw+.18), 0, z+h+.95)], [.24, .2, .07], 6, cap)
    def dome(s, r, z, paint='domeblue', bulge=1.12, point=1.35, n=20, finial='trimgold', loc=(0, 0)):
        """Onion or pointed dome."""
        P = []
        for i in range(11):
            t = i/10; a = t*math.pi/2; rr = r*(math.cos(a)**.85)*(1+(bulge-1)*math.sin(min(1, t*2.4)*math.pi)); P.append((max(rr, .02), z+r*point*(math.sin(a)*.86+.14*t**4)))
        s.lathe(P, n, paint, (loc[0], loc[1], 0)); zt = z+r*point
        if finial: s.lathe([(.05, 0), (.05, .2), (.17, .32), (.05, .46), (.04, .55), (.10, .64), (.02, .95)], 8, finial, (loc[0], loc[1], zt-.06))
    # --- openings and lights ------------------------------------------------
    def arch(s, w, h, d, paint, glow=None, frame=.16, loc=(0, 0, 0), rot=(0, 0, 0), point=1.0, fill='wooddark', n=8):
        """Arched door or window. Stands on loc, faces -Y. point above 1 makes a pointed arch."""
        r = w/2; zs = h-r*point
        def out(g): return [(-r-g, 0)]+[(-(r+g)*math.cos(math.pi*i/n), zs+(r*point+g)*math.sin(math.pi*i/n)**(1/point)) for i in range(n+1)]+[(r+g, 0)]
        if glow == 'glowamber': glow = 'glowwindow'
        with s.at(T(*loc)@R(*rot)):
            if glow or fill: s.prism(out(0), d, glow or fill)
            a, b = out(frame), out(0); m = len(a); V = []
            for q in (a, b):
                for y in (-d/2-.07, d/2): V += [(x, y, z) for x, z in q]
            F = []
            for i in range(m-1): F += [(i, i+1, 2*m+i+1, 2*m+i), (i, m+i, m+i+1, i+1), (2*m+i, 2*m+i+1, 3*m+i+1, 3*m+i)]
            V = [Vector(p) for p in V]; G = []
            for k, f in enumerate(F):                        # Front, outer side, inner side.
                nn = _norm(V, f); c = sum((V[i] for i in f), Vector())/4; ctr = Vector((0, 0, h*.45))
                want = Vector((0, -1, 0)) if k % 3 == 0 else ((c-ctr) if k % 3 == 1 else (ctr-c)); want.y = -1 if k % 3 == 0 else 0
                G.append(f if nn.dot(want) > 0 else f[::-1])
            s.add(V, G, paint)
    def window(s, w, h, loc, rot=(0, 0, 0), frame='wooddark', glow='glowamber', bars=(1, 1), f=.1, shutter=None):
        """Square window with glazing bars, centred on loc, facing -Y."""
        if glow == 'glowamber': glow = 'glowwindow'
        with s.at(T(*loc)@R(*rot)):
            s.box((w, .06, h), (0, -.02, 0), glow, b=0.005)
            for sx in (-1, 1): s.box((f, .16, h+2*f), (sx*(w/2+f/2), -.05, 0), frame, b=.015)
            for sz in (-1, 1): s.box((w+2*f+.1, .2, f), (0, -.06, sz*(h/2+f/2)), frame, b=.015)
            for i in range(bars[0]): s.box((.045, .08, h), (-w/2+w*(i+1)/(bars[0]+1), -.04, 0), frame, b=.005)
            for i in range(bars[1]): s.box((w, .08, .045), (0, -.04, -h/2+h*(i+1)/(bars[1]+1)), frame, b=.005)
            if shutter:
                for sx in (-1, 1): s.box((w*.55, .06, h+.06), (sx*(w*.5+f+w*.27), -.12, 0), shutter, (0, 0, sx*-14), b=.015)
    def door(s, w, h, loc, rot=(0, 0, 0), paint='wood', frame='wooddark'):
        with s.at(T(*loc)@R(*rot)):
            n = 4
            for i in range(n): s.box((w/n-.01, .1, h), (-w/2+w*(i+.5)/n, 0, 0), paint, b=.015, base=True)
            for z in (.22, .78): s.box((w*.96, .05, .1), (0, -.07, h*z), 'iron', b=.01)
            s.lathe([(.05, 0), (.05, .06)], 6, 'trimgold', (w*.32, -.05, h*.48), (90, 0, 0))
            for sx in (-1, 1): s.box((.16, .22, h+.16), (sx*(w/2+.08), -.02, 0), frame, base=True)
            s.box((w+.5, .26, .2), (0, -.03, h+.2), frame)
    def lantern(s, loc, r=.16, h=.4, glow='glowamber', frame='iron', kind='box'):
        glow = 'glowlamp'                        # Smooth light. The older flame and glass textures made lanterns look like fires.
        with s.at(T(*loc)):
            if kind == 'paper':
                s.lathe([(r*.5, -h/2), (r, -h*.28), (r*1.1, 0), (r, h*.28), (r*.5, h/2)], 10, glow)
                for z in (-h/2-.03, h/2-.03): s.cyl(r*.55, .07, (0, 0, z), 'wooddark', 8)
                s.cyl(.015, .22, (0, 0, -h/2-.24), 'trimgold', 5); s.cyl(.012, .2, (0, 0, h/2), 'iron', 5)
            else:
                s.box((r*1.5, r*1.5, h*.8), (0, 0, 0), glow, b=.01)
                for x in (-1, 1):
                    for y in (-1, 1): s.box((.035, .035, h), (x*r*.8, y*r*.8, 0), frame, b=.006)
                s.box((r*2.1, r*2.1, .05), (0, 0, -h/2), frame, b=.01); s.lathe([(r*1.6, h/2-.03), (r*1.5, h/2+.02), (r*.4, h/2+.16), (.03, h/2+.24)], 4, frame, a0=45)
    # --- plants -------------------------------------------------------------
    def leaves(s, c, rad, paint, n=130, size=None, core=True, droop=None, wide=.5, lump=.16, flat_bottom=.0, **kw):
        """A clump of painted leaves. See foliage.py; n, size and wide only mattered for the old solid leaves."""
        s.L.clump(c, rad, paint, kw.pop('tuft', None), None, min(.2, lump), max(.2, flat_bottom), None, core=core, **kw)
    def blade(s, base, dir_, L, w, paint, bend=.5, seg=4, fold=.25, tip=.05, grad0=.1, thick=0):
        """One long leaf or frond spine, folded down the middle."""
        if paint in foliage.RAMP and (paint == 'agave' or not thick): return s.L.frond(base, dir_, L, w*1.25, paint, 'petal' if paint in ('petal', 'blossom') else 'blade', bend, max(2, seg), grad0, grad0+.7, fold)
        b = Vector(base); d = Vector(dir_).normalized(); sd = d.cross(Vector((0, 0, 1))); sd = sd.normalized() if sd.length > .01 else Vector((1, 0, 0)); V, G = [], []; p = b.copy()
        for i in range(seg+1):
            t = i/seg; ww = w*(tip+(1-tip)*math.sin(math.pi*min(1, .22+t*.78)))*.5; up = sd.cross(d).normalized()
            V += [p-sd*ww+up*ww*fold*2, p-up*thick, p+sd*ww+up*ww*fold*2]; G += [grad0+.8*t]*3
            p = p+d*L/seg; d = (d+Vector((0, 0, -bend/seg*(.5+t)))).normalized()
        F = []
        for i in range(seg):
            for k in (0, 1): F.append((i*3+k, i*3+k+1, i*3+k+4, i*3+k+3))
        s.add(V, F, paint, grad=G)
        s.add(V, [f[::-1] for f in F], paint, grad=[g*.6 for g in G])
    # --- organic, retopologised ---------------------------------------------
    def organic(s, sub, faces, paint, voxel=.08, deform=None, sharp=True):
        """Fuses the parts in kit `sub`, then rebuilds them as an even quad mesh with QuadriFlow and fits it to the original form."""
        if LITE: return
        if isinstance(sub, tuple): V, F = sub
        else:                                   # Remeshing eats thin twigs, so those stay as the clean tubes they already are.
            thin = [t for t in sub.tubes if max(t[3]) < 3.6*voxel]; skip = {i for t in thin for i in range(t[0], t[1])}
            V, F = [tuple(p) for p in sub.v], [f for i, f in enumerate(sub.f) if i not in skip]
            for _, _, P, rad, n in thin: s.tube([deform(p) if deform else p for p in P], rad, n, paint)
        V, F = retopo(V, F, faces, voxel, deform, sharp); s.add(V, F, paint, rnd=.5)
    def front(s, x, z, x2=None):
        """First surface met when looking along +Y at (x, z). Lets glow marks sit on organic shapes."""
        from mathutils.bvhtree import BVHTree
        if getattr(s, '_n', 0) != len(s.f) and not getattr(s, '_lock', 0): s._t = BVHTree.FromPolygons(s.v, s.f); s._n = len(s.f)
        h = s._t.ray_cast(Vector((x, -20, z)), Vector((0, 1, 0))); return h[0].y if h[0] else 0
    def finish(s, wonk):
        """Splits glow faces from painted ones and bends everything a little, so nothing looks machine-made."""
        zs = [p.z for p in s.v]+[p.z for p in s.L.v] or [1.]; H = s.H = max(zs)-min(0, min(zs))
        def w(p): q = p/max(1.5, H*.35); return p+Vector((noise.noise(q+Vector((3, 0, 0))), noise.noise(q+Vector((0, 7, 0))), .6*noise.noise(q+Vector((0, 0, 11)))))*wonk*min(1, max(p.z, 0)/.6)
        if wonk: s.v = [w(p) for p in s.v]; s.L.v = [w(p) for p in s.L.v]; [d.update(hinge=w(d['hinge'])) for d in s.doors]
        g = [p in look.GLOWS for p in s.paint]; s.glow = [(s.f[i], s.paint[i], s.part[i]) for i in range(len(g)) if g[i]]; s.gv = s.v
        for n in ('f', 'uv', 'rnd', 'cn', 'part', 'paint'): setattr(s, n, [x for x, y in zip(getattr(s, n), g) if not y])
    def build_glow(s, name):
        """Every glowing part gets a place in the shared glow texture: hot at its foot, darker at its tip."""
        import bpy
        from atlas import GLOW
        if not s.glow: return None
        B = {}
        for f, p, n in s.glow:
            q = B.setdefault(n, [Vector((1e9,)*3), Vector((-1e9,)*3)])
            for i in f:
                for a in range(3): q[0][a] = min(q[0][a], s.gv[i][a]); q[1][a] = max(q[1][a], s.gv[i][a])
        V, F, U, veil = [], [], [], []
        for f, p, n in s.glow:
            lo, hi = B[n]; z = hi-lo; ax = (0 if z.x >= z.y else 1, 2) if z.z > .25*max(z.x, z.y) else (0, 1); c = GLOW[{'glowdim': 'dim', 'glowdimviolet': 'dimviolet', 'glowwindow': f'window{n % 4}'}.get(p, p[4:])]; e = .03
            F.append(tuple(range(len(V), len(V)+len(f)))); V += [s.gv[i] for i in f]; veil.append(p == 'glowmist')
            for i in f: u, v = [min(1, max(0, (s.gv[i][a]-lo[a])/max(1e-4, z[a]))) for a in ax]; U += [(c[0]+c[2]*(e+(1-2*e)*u))/1024, 1-(c[1]+c[3]*(1-e-(1-2*e)*v))/1024]
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); ob['veil'] = any(veil)
        import bmesh
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(me); b.free(); me.shade_smooth(); s.veil = [veil[i] for i in range(len(veil))]; return ob
    def lights(s):
        """Fires near leaves: (middle, reach)."""
        P = {}
        for f, p, n in s.glow:
            if p in ('glowfire', 'glowamber', 'glowberry', 'glowlamp', 'glowwindow'): P.setdefault(n, []).extend(s.gv[i] for i in f)
        out = []
        for q in P.values(): c = sum(q, Vector())/len(q); r = max((v-c).length for v in q); out.append((c, max(.16, min(1.1, r*2.6))))
        return out
    def build(s, name, smooth_angle=32):
        import bpy
        H = s.H
        if not s.f: return None
        used = sorted({i for f in s.f for i in f}); at = {j: i for i, j in enumerate(used)}
        s.v = [s.v[i] for i in used]; s.grad = [s.grad[i] for i in used]; s.f = [tuple(at[i] for i in f) for f in s.f]
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in s.v], [], s.f)
        for p in dict.fromkeys(s.paint): me.materials.append(look.paint_material(p, H))
        idx = {p: i for i, p in enumerate(dict.fromkeys(s.paint))}
        me.polygons.foreach_set('material_index', [idx[p] for p in s.paint])
        uv = me.uv_layers.new(name='UVMap'); q = me.uv_layers.new(name='puv'); q.data.foreach_set('uv', [c for f in s.uv for u in f for c in u])
        a = me.attributes.new('rnd', 'FLOAT', 'FACE'); a.data.foreach_set('value', s.rnd)
        a = me.attributes.new('grad', 'FLOAT', 'POINT'); a.data.foreach_set('value', [p.z/H if g is None else g for p, g in zip(s.v, s.grad)])
        for n, V in (('leaf', [next((i+1 for i, d in enumerate(s.doors) if d['a'] < q <= d['b']), 0) for q in s.part]), ('indoors', [int(any(d['a'] < q <= d['b'] for d in s.indoors)) for q in s.part])): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', V)
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        if any(s.cn):
            loops = []
            for f, n in zip(s.f, s.cn): loops += [n or (0, 0, 0)]*len(f)
            me.normals_split_custom_set(loops)
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); ob['paints'] = list(idx); ob['height'] = H
        return ob

class _At:
    def __init__(s, k, m): s.k, s.m = k, m
    def __enter__(s): s.k.stack.append(s.k.stack[-1]@s.m)
    def __exit__(s, *a): s.k.stack.pop()

class _Mark:
    """Remembers which parts were added while it was open: the ones numbered above a, up to b."""
    def __init__(s, k, out, **note): s.k, s.out, s.note = k, out, note
    def __enter__(s): s.a = s.k.np
    def __exit__(s, *q): s.out.append(dict(s.note, a=s.a, b=s.k.np))

def _norm(V, f):
    n = Vector()
    for i in range(len(f)): a, b = V[f[i]], V[f[(i+1) % len(f)]]; n += Vector(((a[1]-b[1])*(a[2]+b[2]), (a[2]-b[2])*(a[0]+b[0]), (a[0]-b[0])*(a[1]+b[1])))
    return n.normalized() if n.length > 1e-12 else n

_IC = {}
def _ico(n):
    import bmesh
    if n not in _IC:
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1); b.verts.ensure_lookup_table()
        _IC[n] = ([tuple(v.co) for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]); b.free()
    return _IC[n]

def rock(r, seed, cuts=16, rough=.10, squash=(1, 1, 1), cut=(.46, .80), steps=0, detail=5, boxy=1.0):
    """A chiselled stone: noise for mass, then flat planes struck off it. steps adds desert ledges."""
    rr = random.Random(seed); V, F = _ico(detail); P = np.array(V); P = np.sign(P)*np.abs(P)**boxy; off = Vector((seed*3.1, seed*1.7, 0))
    P = P*np.array([1+rough*2*noise.noise(Vector(p)*1.1+off)+rough*.6*noise.noise(Vector(p)*2.9+off) for p in P])[:, None]
    for _ in range(cuts):
        n = np.array([rr.gauss(0, 1) for _ in range(3)]); n /= np.linalg.norm(n); d = rr.uniform(*cut); o = P@n-d; P -= np.outer(np.clip(o, 0, None), n)
    P = P*np.array(squash)*r
    if steps:
        z = P[:, 2]; hh = (z.max()-z.min())/steps; t = (z-z.min())/hh; fr = t-np.floor(t); P[:, :2] *= (1+.10*np.where(fr > .72, 1, -.3)*(1+.5*np.sin(np.floor(t)*2.4)))[:, None]
    return P, F

def merge(parts):
    V, F, o = [], [], 0
    for P, G in parts: V.append(np.asarray(P)); F += [tuple(i+o for i in f) for f in G]; o += len(P)
    return [tuple(p) for p in np.concatenate(V)], F

def lost(a, b, voxel):
    """Share of the original surface that the rebuilt mesh misses by more than 2.5 voxels. Finds pinched trunks, which the size check can't see."""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([v.co.copy() for v in b.vertices], [tuple(p.vertices) for p in b.polygons]); q = list(a.vertices)[::max(1, len(a.vertices)//3000)]
    return sum(t.find_nearest(v.co)[3] > voxel*2.5 for v in q)/len(q)

def retopo(V, F, faces, voxel, deform=None, sharp=True):
    import bpy
    from mathutils.bvhtree import BVHTree
    me = bpy.data.meshes.new('hi'); me.from_pydata([tuple(p) for p in V], [], F); ob = bpy.data.objects.new('hi', me); bpy.context.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    e = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = e
    if deform:
        for v in e.vertices: v.co = deform(v.co)
    tree = BVHTree.FromPolygons([v.co.copy() for v in e.vertices], [tuple(p.vertices) for p in e.polygons])
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    n0 = len(e.polygons)
    if n0 > faces*1.15:
        import bmesh
        def span(m): c = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3); return np.concatenate([c.min(0), c.max(0)])
        src = ob.data.copy(); want = span(src); size = np.ptp(want.reshape(2, 3), 0).max()
        for a in range(14 if STRICT else 5):    # QuadriFlow can refuse a mesh or drop a limb, so each try is measured against the original.
            ob.data = src.copy()
            if a: m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel*(1+(.05 if STRICT else .09)*a); bpy.ops.object.modifier_apply(modifier='r')
            bm = bmesh.new(); bm.from_mesh(ob.data); bad = {v for x in bm.edges if len(x.link_faces) != 2 for v in x.verts}
            bmesh.ops.delete(bm, geom=list(bad), context='VERTS'); bmesh.ops.holes_fill(bm, edges=[x for x in bm.edges if x.is_boundary]); bmesh.ops.triangulate(bm, faces=bm.faces)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
            n1 = len(ob.data.polygons); bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=int(faces*(1+(.10 if STRICT else .15)*a)), use_preserve_sharp=sharp and a < 2, use_mesh_symmetry=False, seed=1+a)
            if len(ob.data.polygons) != n1 and np.abs(span(ob.data)-want).max() < max(.07*size, voxel*2.2) and (not STRICT or lost(src, ob.data, voxel) < .012): break
        else:                                   # Last resort: an even, coarser voxel mesh, which is still all quads.
            FAILED.append((n0, faces)); ob.data = src.copy(); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel*min(2.2, math.sqrt(n0/faces)); bpy.ops.object.modifier_apply(modifier='r')
    P = []
    for v in ob.data.vertices:
        h = tree.find_nearest(v.co); P.append(tuple(h[0]) if h[0] else tuple(v.co))
    G = [tuple(p.vertices) for p in ob.data.polygons]
    if sum(_norm(P, f).z*sum(P[i][2] for i in f) for f in G) < 0: G = [f[::-1] for f in G]
    RETOPO.append((n0, len(G))); bpy.data.objects.remove(ob); return P, G
RETOPO, FAILED = [], []
STRICT = False    # Also compare the whole surface, not just the size. The wild models use it.
LITE = False      # Only the leaves are wanted: skip the slow rebuilding of trunks.
