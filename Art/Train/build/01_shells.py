"""Builds the watertight hull shells and the tent canvas, before retopology. Writes shells.blend and one OBJ each."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from nt_kit import *
from nt_dims import *
from mathutils import noise
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)


def loft(name, rings):
    p = Part(name)
    vs = [p._verts(r) for r in rings]
    n = len(vs[0])
    fs = [p.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(vs, vs[1:]) for i in range(n)]
    fs += [p.bm.faces.new(vs[0][::-1]), p.bm.faces.new(vs[-1])]
    p._closed(fs)
    return p.obj("SHELL")


def solid(name, fn):
    p = Part(name)
    fn(p)
    return p.obj("SHELL")


car = loft("Carriage", car_rings())
for s in (1, -1):
    y = lambda v: s * v
    hw = DORMER_HW
    car = boolean(car, solid("d", lambda p: p.hull([(x, y(a), z) for x in (-hw, hw) for a, z in
          ((DORMER_Y, DORMER_Z0), (DORMER_Y, DORMER_Z1), (5.05, DORMER_Z1 + 0.42), (5.0, DORMER_Z0))], "Iron")), "UNION")
    car = boolean(car, solid("c", lambda p: p.box((0, y(DORMER_Y - 0.9 + 0.5), (DOOR_Z0 + DOOR_Z1) / 2), (2 * DOOR_HW, 2.8, DOOR_Z1 - DOOR_Z0), "Iron")), "DIFFERENCE")

eng = loft("Engine", engine_rings())
both = lambda pts: [q for p in pts for q in (p, mir(p))]
eng = boolean(eng, solid("h", lambda p: p.hull(both([HEAD_To, HEAD_Tc, HEAD_Bo, HEAD_Bc, V((5.5, 3.6, DECK_Z)), V((5.5, 4.3, 2.9))]), "Iron")), "UNION")
eng = boolean(eng, solid("b", lambda p: p.hull(both([HEAD_Bo, HEAD_Bc, BEAK_TIP, BEAK_TIP2, BEAK_Co, BEAK_Co2,
      V((6, 4.3, 2.9)), V((6, 5.7, 1.15)), V((6, 5.35, 0.8))]), "Iron")), "UNION")
nv = (HEAD_Tc - HEAD_Bc).cross(HEAD_Bo - HEAD_Bc).normalized()
nv = nv if nv.x > 0 else -nv
for s in (1, -1):
    n = nv if s > 0 else mir(nv)
    ring = [visor(u, v, s) for u, v in WINDOW]
    eng = boolean(eng, solid("w", lambda p: p.prism([q - n * 0.38 for q in ring], [q + n * 0.5 for q in ring], "Iron")), "DIFFERENCE")
hw = HATCH_HW
eng = boolean(eng, solid("f", lambda p: p.prism([(HATCH_X + a * (HATCH_LX - 0.12), b * (hw - 0.12), PIT_Z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
      [(HATCH_X + a * (HATCH_LX + 0.05), b * (hw + 0.05), 4.7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "Iron")), "DIFFERENCE")

# Tent canvas: a ridge tent whose cloth sags between the poles and creases at the pegs. Thick enough to be a closed solid.
def tent(p, L=3.0, W=2.6, Hh=1.75):
    nx, ny = 36, 40
    def P(i, j, off):
        u, v = i / nx, j / ny * 2 - 1
        a = abs(v)
        x = (u - 0.5) * L
        sag = 0.16 * math.sin(math.pi * a) * (0.55 + 0.45 * math.sin(math.pi * u))
        ridge = 0.12 * (4 * (u - 0.5) ** 2 - 1)
        flare = 0.13 * a ** 3 * math.cos(u * math.pi * 6)
        z = Hh * (1 - a) - sag + ridge * (1 - a)
        yy = v * W / 2 * (1 + flare * 0.5)
        fold = 0.035 * math.sin(u * 23 + 3 * a) * a * (1 - a) * 4
        n = V(0, Hh * (1 if v >= 0 else -1), W / 2).normalized()
        q = V(x, yy, max(z, 0.02)) + n * (fold - off)
        return q
    top = [p._verts([P(i, j, 0) for j in range(ny + 1)]) for i in range(nx + 1)]
    bot = [p._verts([P(i, j, 0.05) for j in range(ny + 1)]) for i in range(nx + 1)]
    f = p.bm.faces.new
    fs = []
    for i in range(nx):
        for j in range(ny):
            fs += [f((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])), f((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))]
        for j in (0, ny):
            fs.append(f((top[i][j], top[i + 1][j], bot[i + 1][j], bot[i][j])))
    for i in (0, nx):
        for j in range(ny):
            fs.append(f((top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j])))
    p._closed(fs)
t = Part("Tent"); tent(t); tent_ob = t.obj("SHELL")

stats = {}
for ob in (car, eng, tent_ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    if ob is not tent_ob:
        bmesh.ops.dissolve_limit(bm, angle_limit=0.005, verts=bm.verts, edges=bm.edges)
    print(ob.name, "faces", len(bm.faces), "open edges", sum(len(e.link_faces) != 2 for e in bm.edges), "volume %.1f" % bm.calc_volume(), "area %.1f" % sum(f.calc_area() for f in bm.faces))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    with open(os.path.join(OUT, ob.name + ".obj"), "w") as f:
        f.writelines("v %.6f %.6f %.6f\n" % v.co[:] for v in ob.data.vertices)
        f.writelines("f %d %d %d\n" % tuple(i + 1 for i in q.vertices) for q in ob.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "shells.blend"))
