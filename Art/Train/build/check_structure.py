"""Does every piece of the train rest on something? Finds pieces that hang in the air.
03_build.py calls loose() before it deletes hidden faces, because those faces are where pieces touch.

A piece is one connected bit of mesh. Starting from the hull (or, for a loose prop, from whatever stands on the floor),
every piece that touches a held piece is held too. Whatever is left over is reported."""
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from nt_kit import R
TOUCH = 0.02          # plates and painted seams sit up to 2 cm off the surface below


def pieces(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen, out = set(), []
    skip = {R["RivetGold"], R["RivetIron"]}
    for f0 in bm.faces:
        if f0.index in seen: continue
        stack, fs = [f0], []; seen.add(f0.index)
        while stack:
            f = stack.pop(); fs.append(f)
            for v in f.verts:
                for g in v.link_faces:
                    if g.index not in seen: seen.add(g.index); stack.append(g)
        if fs[0].material_index in skip: continue                       # rivets have their own check
        ids = {}; vs, ps = [], []
        for f in fs:
            ps.append([ids.setdefault(v.index, len(ids)) for v in f.verts])
            for v in f.verts:
                if ids[v.index] == len(vs): vs.append(v.co.copy())
        lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
        out.append(dict(v=vs, t=BVHTree.FromPolygons(vs, ps), lo=lo, hi=hi, mat=fs[0].material_index, held=False))
    bm.free()
    return out


def touch(a, b):
    if any(a["lo"][i] > b["hi"][i] + TOUCH or b["lo"][i] > a["hi"][i] + TOUCH for i in range(3)): return False
    if a["t"].overlap(b["t"]): return True
    for p, q in ((a, b), (b, a)):
        if len(p["v"]) < 4000 and any(q["t"].find_nearest(v, TOUCH)[0] is not None for v in p["v"]): return True
    return False


def loose(me, base=None, floor=None):
    """Pieces of `me` that nothing holds. base: mesh that holds everything. floor: height that a loose prop stands on."""
    ps = pieces(me); todo = []
    if base:
        todo = [dict(h, held=True) for h in pieces(base)]
    for p in ps:
        if floor is not None and p["lo"].z <= floor + TOUCH: p["held"] = True; todo.append(p)
    if not todo:
        big = max(ps, key=lambda p: (p["hi"] - p["lo"]).length); big["held"] = True; todo = [big]
    while todo:
        a = todo.pop()
        for p in ps:
            if not p["held"] and touch(a, p): p["held"] = True; todo.append(p)
    return [p for p in ps if not p["held"]], len(ps)


def open_ends(me, base, ends):
    """Pipe ends that stop in the open. A good end runs through a surface: the line down the middle of the pipe crosses another piece there."""
    ps = pieces(me) + (pieces(base) if base else []); out = []
    for c, d, r in ends:
        a, l = c - d * 3 * r, 3.7 * r                       # from a little way inside the pipe to just past its end
        ok = False
        for p in ps:
            if any(p["lo"][i] > c[i] + 3 * r or p["hi"][i] < c[i] - 3 * r for i in range(3)): continue
            hit = p["t"].ray_cast(a, d, l)[0]
            if hit is not None and (hit - c).length > 0.003: ok = True; break     # a hit right at the end is the pipe's own cap
        if not ok: out.append(c)
    return out


def report(name, me, base=None, floor=None, ends=()):
    left, n = loose(me, base, floor); names = {i: r for r, i in R.items()}
    op = open_ends(me, base, ends)
    print("STRUCTURE %-26s %4d pieces, %d held by nothing, %d of %d pipe ends open" % (name, n, len(left), len(op), len(ends)))
    for p in left:
        c = (p["lo"] + p["hi"]) / 2
        print("   LOOSE", name, names[p["mat"]], "at", [round(x, 2) for x in c], "size", [round(x, 2) for x in p["hi"] - p["lo"]])
    for c in op: print("   LOOSE pipe end", name, [round(x, 2) for x in c])
