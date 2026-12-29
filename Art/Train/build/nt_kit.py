"""Small modelling kit for the Night Train. 1 unit = 1 m, Z up, the train faces +X (the game moves cars along +X)."""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROLES = ["Iron", "IronDark", "Bronze", "Wood", "WoodDark", "Canvas", "Glow", "Coal", "Stone", "ClothRed", "Leather",
         "Steel", "Deck", "Dark", "Flame", "Hazard", "ClothTeal", "AccentRed", "AccentOrange", "AccentTeal", "RailTop", "Plate", "Copper", "RivetGold", "RivetIron", "Glass", "Tie", "Ballast", "Gravel", "Embers", "WindowFire", "FireBrick"]
R = {n: i for i, n in enumerate(ROLES)}


def V(*a):
    return Vector(a[0] if len(a) == 1 else a)


def role_material(name):
    m = bpy.data.materials.get("R_" + name)
    return m or bpy.data.materials.new("R_" + name)


class Part:
    """Collects quads for one game object. Every primitive gets a random tint that the paint shader reads."""

    def __init__(self, name, seed=0):
        self.name, self.bm = name, bmesh.new()
        self.tint = self.bm.faces.layers.float.new("tint_f")
        self.rng = random.Random(name + str(seed))
        self.xf = Matrix.Identity(4)
        self.queue, self.late, self.under = [], [], None

    # ---- low level
    def _finish(self, faces, role, tint=None):
        t = self.rng.random() if tint is None else tint
        for f in faces:
            f.material_index = R[role]
            f[self.tint] = t
        return faces

    def _verts(self, pts):
        return [self.bm.verts.new(self.xf @ Vector(p)) for p in pts]

    def poly(self, pts, role, tint=None):
        return self._finish([self.bm.faces.new(self._verts(pts))], role, tint)

    def _closed(self, faces):
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)

    def prism(self, bottom, top, role, bev=0.0, tint=None):
        """Closed solid between two rings with the same number of points."""
        a, b = self._verts(bottom), self._verts(top)
        n = len(a)
        fs = [self.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        caps = []
        for ring in (a[::-1], b):
            if n <= 4:
                caps.append(self.bm.faces.new(ring))
            elif n % 2 == 0:
                # Quad strips across the cap, so no face has more than four corners.
                h = n // 2
                for i in range(h - 1):
                    q = [ring[i], ring[i + 1], ring[n - 2 - i], ring[n - 1 - i]]
                    q = [v for k, v in enumerate(q) if v not in q[:k]]
                    if len(q) >= 3:
                        caps.append(self.bm.faces.new(q))
            else:
                caps += [self.bm.faces.new((ring[0], ring[i], ring[i + 1])) for i in range(1, n - 1)]
        fs += caps
        self._closed(fs)
        if bev > 0:
            self._finish(fs, role, tint)
            edges = {e for f in fs for e in f.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.6}
            res = bmesh.ops.bevel(self.bm, geom=list(edges), offset=bev, segments=1, affect="EDGES", profile=0.5)
            seen = set(v for f in fs if f.is_valid for v in f.verts)
            fs = [f for f in set(res["faces"]) | {f for f in fs if f.is_valid} if f.is_valid]
        return self._finish(fs, role, tint)

    def box(self, c, s, role, rot=None, bev=0.0, tint=None, taper=(1, 1)):
        c, h = Vector(c), Vector(s) / 2
        M = (rot or Matrix.Identity(3)).to_3x3()
        b = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        lo = [c + M @ V(x * h.x, y * h.y, -h.z) for x, y in b]
        hi = [c + M @ V(x * h.x * taper[0], y * h.y * taper[1], h.z) for x, y in b]
        return self.prism(lo, hi, role, bev, tint)

    def beam(self, p0, p1, w, d, role, up=(0, 0, 1), bev=0.0, tint=None):
        """Square bar from p0 to p1. w is across, d is along `up`."""
        p0, p1 = Vector(p0), Vector(p1)
        z = (p1 - p0).normalized()
        up = Vector(up)
        if abs(z.dot(up.normalized())) > 0.98:
            up = V(1, 0, 0)
        x = z.cross(up).normalized()
        y = x.cross(z).normalized()
        ring = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        return self.prism([p0 + x * a + y * b for a, b in ring], [p1 + x * a + y * b for a, b in ring], role, bev, tint)

    def cyl(self, p0, p1, r, role, n=12, r2=None, bev=0.0, tint=None):
        p0, p1 = Vector(p0), Vector(p1)
        z = (p1 - p0).normalized()
        x = z.orthogonal().normalized()
        if abs(z.z) < 0.5:
            x = z.cross(V(0, 0, 1)).normalized()
        y = z.cross(x)
        r2 = r if r2 is None else r2
        ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
        return self.prism([p0 + (x * math.cos(a) + y * math.sin(a)) * r for a in ang],
                          [p1 + (x * math.cos(a) + y * math.sin(a)) * r2 for a in ang], role, bev, tint)

    def lathe(self, base, axis, prof, role, n=16, tint=None, close=False):
        """prof is a list of (radius, distance along the axis). Radius 0 closes the shape with triangles."""
        base, z = Vector(base), Vector(axis).normalized()
        x = z.orthogonal().normalized()
        y = z.cross(x)
        rings = []
        for r, h in prof:
            if r < 1e-6:
                rings.append(self._verts([base + z * h]))
            else:
                rings.append(self._verts([base + z * h + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)) * r for i in range(n)]))
        if close:
            rings.append(rings[0])
        fs = []
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
                q = [v for k, v in enumerate(q) if v not in q[:k]]
                if len(q) >= 3:
                    fs.append(self.bm.faces.new(q))
        self._closed(fs)
        return self._finish(fs, role, tint)

    def tube(self, pts, r, role, n=8, tint=None):
        pts = [Vector(p) for p in pts]
        rings, up = [], None
        for i, p in enumerate(pts):
            t = ((pts[min(i + 1, len(pts) - 1)] - p).normalized() + (p - pts[max(i - 1, 0)]).normalized()).normalized()
            x = t.orthogonal().normalized() if up is None else (up - t * up.dot(t)).normalized()
            up = x
            y = t.cross(x)
            rings.append(self._verts([p + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * r for k in range(n)]))
        fs = [self.bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(rings, rings[1:]) for k in range(n)]
        for ring in (rings[0][::-1], rings[-1]):
            for i in range(n // 2 - 1):
                q = [ring[i], ring[i + 1], ring[n - 2 - i], ring[n - 1 - i]]
                q = [v for k, v in enumerate(q) if v not in q[:k]]
                fs.append(self.bm.faces.new(q))
        self._closed(fs)
        return self._finish(fs, role, tint)

    def hull(self, pts, role, bev=0.0, tint=None):
        vs = self._verts(pts)
        res = bmesh.ops.convex_hull(self.bm, input=vs)
        fs = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        for v in {v for v in vs if v.is_valid and not v.link_faces}:
            self.bm.verts.remove(v)
        es = list({e for f in fs for e in f.edges})
        res = bmesh.ops.dissolve_limit(self.bm, angle_limit=0.01, verts=list({v for f in fs for v in f.verts}), edges=es)
        fs = list({f for v in vs if v.is_valid for f in v.link_faces})
        self._closed(fs)
        return self._finish(fs, role, tint)

    def slab(self, poly, normal, th, role, bev=0.02, tint=None, lift=0.0):
        """Plate: a planar polygon pushed out along its normal, with a chamfered rim."""
        n = Vector(normal).normalized()
        return self.prism([Vector(p) + n * (lift - 0.02) for p in poly], [Vector(p) + n * (lift + th) for p in poly], role, bev, tint)

    def rivet(self, p, n, r=0.05, role="Iron", tint=None):
        """Domed head. It gets its own darker metal, so it stands out from the plate under it the way it does in the art.
        Heads are only noted here. obj() sets them once every plate and pipe is in place, so each one can be seated properly."""
        role = {"Bronze": "RivetGold", "Copper": "RivetGold", "RailTop": "RivetGold", "Iron": "RivetIron", "IronDark": "RivetIron", "Plate": "RivetIron"}.get(role, role)
        self.queue.append((self.xf @ Vector(p), (self.xf.to_3x3() @ Vector(n)).normalized(), r * self.xf.median_scale, role, tint))

    def set_rivets(self):
        """Seats every noted rivet flat on the surface below it, and leaves out those that would hang over an edge, sit on a seam,
        hide under a fitting or touch their neighbour."""
        self.xf = Matrix.Identity(4)
        def tree():
            vs, fs, mats = [], [], []
            for f in self.bm.faces:
                k = len(vs); vs += [v.co.copy() for v in f.verts]; fs.append(list(range(k, len(vs)))); mats.append(f.material_index)
            if self.under:
                k = len(vs); vs += [v.co.copy() for v in self.under.vertices]
                fs += [[k + i for i in f.vertices] for f in self.under.polygons]; mats += [R["Iron"]] * len(self.under.polygons)
            return BVHTree.FromPolygons(vs, fs), mats
        if self.late:
            T = tree()
            for job in self.late: job(*T)
        T = tree(); done, why = [], {}
        for p, n, r, role, tint in sorted(self.queue, key=lambda q: -q[2]):
            s = seat(*T, p, n, r * 1.06)          # a little stricter than check_rivets.py
            if not isinstance(s, str) and any((s[0] - q).length < r + k + 0.03 for q, k in done):
                s = "on another rivet"
            if isinstance(s, str):
                why[s] = why.get(s, 0) + 1
                if os.environ.get("RIVET_LOG"): print("LEFT", self.name, s, [round(c, 2) for c in p], [round(c, 1) for c in n], round(r, 3))
                continue
            done.append((s[0], r))
            self.lathe(s[0], s[1], [(r, -0.01), (r * 0.8, r * 0.42), (0, r * 0.72)], role, n=8 if r > 0.055 else 6, tint=tint)
        if done: print("rivets", self.name, len(done), "set, left out", why)

    def rivets(self, a, b, n, step=0.45, r=0.05, role="Iron", inset=0.15):
        a, b = Vector(a), Vector(b)
        length = (b - a).length - 2 * inset
        k = max(1, round(length / step))
        d = (b - a).normalized()
        for i in range(k + 1):
            self.rivet(a + d * (inset + length * i / k), n, r, role, tint=0.5)

    # ---- output
    def obj(self, col, loc=(0, 0, 0), merge=False):
        old = bpy.data.objects.get(self.name)
        if old:
            bpy.data.objects.remove(old)
        self.set_rivets()
        me = bpy.data.meshes.new(self.name)
        ng = [f for f in self.bm.faces if len(f.verts) > 4]
        if ng:
            bmesh.ops.triangulate(self.bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")
        if merge:
            bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        self.bm.to_mesh(me)
        self.bm.free()
        for r in ROLES:
            me.materials.append(role_material(r))
        ob = bpy.data.objects.new(self.name, me)
        ob.location = loc
        collection(col).objects.link(ob)
        return ob


def collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def add_mesh(part, me, role=None, tint=None, xf=None):
    """Adds an existing mesh (such as a retopologised one) to a Part."""
    n0 = len(part.bm.faces)
    tmp = me.copy()
    if xf:
        tmp.transform(xf)
    tmp.transform(part.xf)
    part.bm.from_mesh(tmp)
    part.bm.faces.ensure_lookup_table()
    fs = part.bm.faces[n0:]
    if role:
        part._finish(fs, role, tint)
    bpy.data.meshes.remove(tmp)
    return fs


def boolean(a, b, op):
    m = a.modifiers.new("b", "BOOLEAN")
    m.object, m.operation, m.solver = b, op, "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear()
    old = a.data
    a.data = me
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(b)
    return a


def seat(tree, mats, p, n, r):
    """Finds the spot on the surface where a rivet of radius r can sit. Returns (point, normal), or a word that says why it can't."""
    down = lambda q, d, l: tree.ray_cast(q, -d, l)
    h = down(p + n * 0.05, n, 0.13)
    if h[0] is None:
        return "off the plate"
    q, m = h[0], h[1]
    if m.dot(n) < 0.8:
        return "covered"
    if mats[h[2]] == R["Dark"]:
        return "on a seam"
    x = m.orthogonal().normalized(); y = m.cross(x)
    ring = [(x * math.cos(i * math.pi / 4) + y * math.sin(i * math.pi / 4)) * r for i in range(8)]
    for d in ring:
        e = down(q + d * 1.1 + m * 0.045, m, 0.09)
        if e[0] is None:
            return "over an edge"
        if mats[e[2]] == R["Dark"]:
            return "on a seam"
        if e[1].dot(m) < 0.9 or abs((e[0] - q - d * 1.1).dot(m)) > 0.022:
            return "over an edge"
    for d in ring + [Vector()]:
        if tree.ray_cast(q + d * 0.9 + m * 0.012, m, 0.1)[0] is not None:
            return "covered"
    return q, m
