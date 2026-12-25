"""Turns the unwrapped, painted meshes into game objects: joins, materials, collision, sockets, master file and FBX.
Usage: 05_finish.py -- WORK DELIVERY_DIR"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from nt_kit import collection
from nt_dims import *
WORK, OUT = [os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2]]
TEX, FBX = OUT + "/Textures", OUT + "/FBX"
os.makedirs(FBX, exist_ok=True)
SETS = ["Engine", "Carriage", "TrainParts", "DeckParts", "StationCamp", "StationForge", "StationWorkshop"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "METRIC"
low, col_c, soc_c = collection("LOW"), collection("COLLISION"), collection("SOCKETS")


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = objs[0]; o.name = o.data.name = name
    return o


def game_material(s):
    m = bpy.data.materials.new("M_Train_" + s)
    t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.85
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load("%s/T_Train_%s_D.png" % (TEX, s)); t.links.new(i.outputs[0], b.inputs["Base Color"])
    p = "%s/T_Train_%s_E.png" % (TEX, s)
    if os.path.exists(p):
        e = t.nodes.new("ShaderNodeTexImage"); e.image = bpy.data.images.load(p); t.links.new(e.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    p = "%s/T_Train_%s_ORM.png" % (TEX, s)
    if os.path.exists(p):                                     # green is roughness, blue is metal, as glTF wants it
        o = t.nodes.new("ShaderNodeTexImage"); o.image = bpy.data.images.load(p); o.image.colorspace_settings.name = "Non-Color"
        q = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(o.outputs[0], q.inputs[0])
        t.links.new(q.outputs[1], b.inputs["Roughness"]); t.links.new(q.outputs[2], b.inputs["Metallic"])
    return m


for s in SETS:
    with bpy.data.libraries.load("%s/uv_%s.blend" % (WORK, s)) as (src, dst):
        dst.objects = [o for o in src.objects]
    obs = [o for o in dst.objects if o]
    for o in obs:
        low.objects.link(o); o.hide_render = False
    sh = [o for o in obs if o.name.endswith("_SHELL")]
    if sh:
        pt = next(o for o in obs if o.name.endswith("_PARTS"))
        bm = bmesh.new(); bm.from_mesh(sh[0].data)            # the snap step can put two corners of one quad on the same point
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.005)
        print("SM_shell %s: %d faces, %d not quads, %d open edges" % (s, len(bm.faces), sum(len(f.verts) != 4 for f in bm.faces), sum(len(e.link_faces) != 2 for e in bm.edges)))
        bm.to_mesh(sh[0].data); bm.free()
        obs = [o for o in obs if o not in (sh[0], pt)] + [join([sh[0], pt], "SM_%s_Hull" % s)]
    mat = game_material(s)
    for o in obs:
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me)                   # triangles whose corners lie on one line cover nothing, and engines warn about them
        def flat(f):                                            # does this face hold a corner that lies on the line between its neighbours?
            return len(f.verts) > 3 and any((l.link_loop_prev.vert.co - l.vert.co).cross(l.link_loop_next.vert.co - l.vert.co).length < 4e-7 for l in f.loops)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if flat(f)], quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context="FACES")
        bm.to_mesh(me); bm.free()
        me.materials.clear(); me.materials.append(mat)
        for q in me.polygons:
            q.material_index = 0
        if "tint_f" in me.attributes:
            me.attributes.remove(me.attributes["tint_f"])
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        o.data.name = o.name


# ---------------------------------------------------------------- spirit aura: flat glowing ribbons on the ground, separate so the game can animate or hide them
def aura(name, edge):
    """edge lists (inner, hull edge, outer) points for the +Y side. The texture slides along U, so it can stream past the train."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); z = -0.1
    mid = [Vector(e[1]) for e in edge]; run = [0.0]
    for a, b in zip(mid, mid[1:]):
        run.append(run[-1] + (b - a).length)
    for s in (1, -1):
        rows = []
        for (i, m, o), u in zip(edge, run):
            i, m, o = Vector(i), Vector(m), Vector(o)
            pts = [(Vector((i.x, 0)), 0.0), (i, 0.02), (i.lerp(m, 0.5), 0.2), (m, 0.4), (m.lerp(o, 0.35), 0.61), (m.lerp(o, 0.7), 0.82), (o, 1.0)]
            rows.append([(bm.verts.new((q.x, s * q.y, z)), (u / 16.8, 1 - v)) for q, v in pts])
        for A, B in zip(rows, rows[1:]):
            for k in range(6):
                q = [A[k], B[k], B[k + 1], A[k + 1]]
                if s < 0: q = q[::-1]
                if len({tuple(round(c, 4) for c in x[0].co) for x in q}) < 3: continue
                f = bm.faces.new([x[0] for x in q])
                for l, x in zip(f.loops, q): l[uv].uv = x[1]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); low.objects.link(o)
    if "M_Train_Aura" not in bpy.data.materials:
        m = bpy.data.materials.new("M_Train_Aura"); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(TEX + "/T_Train_Aura.png")
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        t.links.new(i.outputs[0], b.inputs["Emission Color"]); t.links.new(i.outputs[1], b.inputs["Alpha"]); b.inputs["Emission Strength"].default_value = 1.0
    me.materials.append(bpy.data.materials["M_Train_Aura"])


L2 = (CAR_LEN + GAP) / 2
aura("SM_Aura_Carriage", [((x, 3.0), (x, 6.0), (x, 10.5)) for x in [-L2 + 2 * L2 * i / 4 for i in range(5)]])
aura("SM_Aura_Engine", [((x, 3.0), (x, 6.0), (x, 10.5)) for x in (-L2, -L2 / 2, 0.0, 4.2, 7.0)] +
     [((7.6, 2.4), (8.8, 5.4), (9.8, 10.1)), ((8.6, 1.7), (11.0, 3.9), (13.2, 8.6)), ((9.5, 0.9), (13.3, 2.3), (16.6, 6.2)), ((10.2, 0.4), (15.2, 0.9), (18.9, 3.2)), ((10.4, 0.0), (15.9, 0.0), (19.7, 0.0))])
for m in list(bpy.data.materials):
    if m.name.startswith("R_"):
        bpy.data.materials.remove(m)


# ---------------------------------------------------------------- collision: simple closed convex shapes, named the way Unreal reads them
count = {}


def ucx(owner, pts):
    count[owner] = count.get(owner, 0) + 1
    n = "UCX_%s_%02d" % (owner, count[owner])
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(n, me); col_c.objects.link(o); o.parent = bpy.data.objects[owner]; o.display_type = "WIRE"


def ubox(owner, x0, x1, y0, y1, z0, z1):
    ucx(owner, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


E, C = "SM_Engine_Hull", "SM_Carriage_Hull"
b, w, d = engine_rings()
cut = PIT_Z + 0.3
lerp_ring = lambda lo, hi, z: [p.lerp(q, (z - p.z) / (q.z - p.z)) for p, q in zip(lo, hi)]
mid = lerp_ring(w, d, cut)
ucx(E, b + w + mid)                                          # hull below the coal bed
hx0, hx1, hw = HATCH_X - HATCH_LX, HATCH_X + HATCH_LX, HATCH_HW
clip = lambda pts, f: [p for p in pts if f(p)]
rear = [p for p in mid + d if p.x < 0]
ucx(E, rear + [V(hx0, s * DECK_HW, DECK_Z) for s in (1, -1)] + [V(hx0, s * 5.8, cut) for s in (1, -1)])
ucx(E, [p for p in mid + d if p.x > 0] + [V(hx1, s * DECK_HW, DECK_Z) for s in (1, -1)] + [V(hx1, s * 5.8, cut) for s in (1, -1)])
for s in (1, -1):
    ucx(E, [V(x, s * y, z) for x in (hx0, hx1) for y, z in ((hw, cut), (5.8, cut), (DECK_HW, DECK_Z), (hw, DECK_Z))])
    rx, ry = HATCH_LX + HATCH_RIM, hw + HATCH_RIM
    ubox(E, HATCH_X - rx, HATCH_X + rx, *sorted((s * hw, s * ry)), DECK_Z, DECK_Z + RIM_H)
    ubox(E, *sorted((HATCH_X + s * HATCH_LX, HATCH_X + s * rx)), -hw, hw, DECK_Z, DECK_Z + RIM_H)
    k = HATCH_RIM / 2                                         # the fence stands on the middle of the rim, on all four sides
    ubox(E, HATCH_X - HATCH_LX - k - 0.08, HATCH_X + HATCH_LX + k + 0.08, *sorted((s * (hw + k - 0.08), s * (hw + k + 0.08))), DECK_Z, DECK_Z + 1.02)
    ubox(E, *sorted((HATCH_X + s * (HATCH_LX + k - 0.08), HATCH_X + s * (HATCH_LX + k + 0.08))), -hw, hw, DECK_Z, DECK_Z + 1.02)
both = lambda pts: [q for p in pts for q in (p, mir(p))]
ucx(E, both([HEAD_To, HEAD_Tc, HEAD_Bo, HEAD_Bc, V(6.4, 3.6, DECK_Z), V(6.4, 4.3, 2.9)]))
ucx(E, both([HEAD_Bo, HEAD_Bc, BEAK_TIP, BEAK_TIP2, BEAK_Co, BEAK_Co2, V(6.4, 4.3, 2.9), V(6.4, 5.35, 0.8)]))
ucx(E, [V(STACK_X + r * math.cos(k * math.pi / 5), r * math.sin(k * math.pi / 5), z) for k in range(10) for r, z in ((1.3, DECK_Z), (1.2, 9.9))])
for s in (1, -1):
    ubox(E, STACK_X - 1.85, STACK_X - 0.4, *sorted((s * 0.6, s * 1.95)), DECK_Z, DECK_Z + 2.6)      # elbow pipes
ubox(E, STACK_X + 1.2, STACK_X + 2.35, -0.42, 0.42, DECK_Z, DECK_Z + 1.0)                            # head lamp
b, w, d = car_rings()
ucx(C, b + w + d)
for s in (1, -1):
    ucx(C, [V(x, s * y, z) for x in (-DORMER_HW, DORMER_HW) for y, z in ((DORMER_Y, DORMER_Z0), (DORMER_Y, DORMER_Z1), (5.12, DORMER_Z1 + 0.6), (5.5, DORMER_Z0))])
for o, front in ((E, 6.6), (C, None)):                       # rails, with gaps at the ladders
    ex = end_x(DECK_HW)
    for s in (1, -1):
        y = s * (DECK_HW - 0.16)
        for a, q in ((-ex, -LADDER_X - 0.5), (-LADDER_X + 0.5, LADDER_X - 0.5), (LADDER_X + 0.5, front or ex)):
            ubox(o, a, q, y - 0.1, y + 0.1, DECK_Z, DECK_Z + 1.0)
        for sx in ((-1,) if front else (-1, 1)):
            p0, p1 = V(sx * (ex - 0.12), y, 0), V(sx * (end_x(OPEN_HW) - 0.12), s * OPEN_HW, 0)
            n = V(p1.y - p0.y, p0.x - p1.x, 0).normalized() * 0.1
            ucx(o, [p + k * n + V(0, 0, z) for p in (p0, p1) for k in (1, -1) for z in (DECK_Z, DECK_Z + 1.0)])
g = "SM_Train_Gangway"
ubox(g, -1.25, 1.25, -2.2, 2.2, -0.12, 0.05)
for s in (1, -1):
    ubox(g, -0.85, 0.85, *sorted((s * 2.18, s * 2.34)), 0, 1.05)
ubox("SM_Train_EndRail", -0.1, 0.1, -OPEN_HW, OPEN_HW, 0, 1.0)
ubox("SM_Carriage_Door", -0.8, 0.8, -0.04, 0.09, 0, 2.1)
ubox("SM_Carriage_Ramp", -1.55, 1.55, 0, 2.5, -0.06, 0.08)
G = "SM_Train_DeckBoiler"
ucx(G, [V(x, 1.5 * math.cos(k * math.pi / 5), max(0.0, 0.86 + 1.5 * math.sin(k * math.pi / 5))) for x in (-3.8, 3.8) for k in range(10)])
ucx(G, [V(0.35 + 0.85 * math.cos(k * math.pi / 4), 0.85 * math.sin(k * math.pi / 4), z) for k in range(8) for z in (2.1, 5.45)])
ubox(G, 1.8, 3.05, -1.95, 1.95, 0, 1.4); ubox(G, -2.9, -1.6, -0.62, 0.62, 2.0, 3.4)
ubox("SM_Train_SignalLamp", -0.24, 0.24, -0.24, 0.24, 0, 2.4)
ubox("SM_Train_Crates", -1.1, 1.06, -0.6, 0.52, 0, 0.95)
ucx("SM_Train_Ballista_Base", [V(1.0 * math.cos(k * math.pi / 4), 1.0 * math.sin(k * math.pi / 4), z) for k in range(8) for z in (0, 1.05)])
ubox("SM_Train_Ballista_Head", -1.0, 1.4, -0.5, 0.5, -0.5, 0.6)
ubox("SM_Train_Bogie", -1.5, 1.5, -1.15, 1.15, 0.1, 0.9)
ucx("SM_Train_Wheelset", [V((WHEEL_R - 0.03) * math.cos(k * math.pi / 5), y, (WHEEL_R - 0.03) * math.sin(k * math.pi / 5)) for k in range(10) for y in (-0.9, 0.9)])
S = "SM_Station_Camp"
for y in (3.25, -3.25):
    ucx(S, [(x, y + q, z) for x in (-2.3, 0.8) for q, z in ((-1.35, 0), (1.35, 0), (0, 1.9))])
ubox(S, 0.95, 2.4, 1.65, 3.1, 0, 0.5); ubox(S, 2.0, 2.4, -4.65, -2.85, 0, 1.6); ubox(S, 0.7, 1.94, -3.35, -2.55, 0, 1.6); ubox(S, 0.7, 1.94, -4.5, -3.7, 0, 1.6); ubox(S, 1.0, 2.4, 3.1, 4.6, 0, 0.8)
S = "SM_Station_Forge"
ubox(S, -1.8, 0.4, 2.4, 4.4, 0, 2.6); ubox(S, 0.4, 1.7, 3.1, 4.1, 0, 1.4); ubox(S, 0.05, 1.3, 1.95, 2.65, 0, 1.4); ubox(S, 1.65, 2.35, 1.72, 2.98, 0, 0.6)
ubox(S, -0.6, 1.7, -3.95, -2.85, 0, 1.1)
ubox(S, -2.3, -2.0, -4.6, -2.1, 0, 1.95); ubox(S, -1.45, -0.55, -4.3, -3.5, 0, 1.1); ubox(S, 1.6, 2.4, -4.6, -3.85, 0, 0.95); ubox(S, 1.65, 2.35, -2.45, -1.75, 0, 0.65)
S = "SM_Station_Workshop"
ubox(S, -2.1, -1.1, 3.1, 4.1, 0, 3.0); ubox(S, 0.2, 1.75, 3.45, 4.45, 0, 1.6); ubox(S, -1.35, 1.35, -3.0, -2.0, 0, 1.0); ubox(S, -2.4, -1.65, -4.65, -3.0, 0, 1.9); ubox(S, 1.55, 2.4, 3.65, 4.5, 0, 1.3); ubox(S, 1.75, 2.25, -3.85, -2.95, 0, 0.5)


# ---------------------------------------------------------------- sockets: where code attaches things
def socket(owner, name, loc, yaw=0.0):
    o = bpy.data.objects.new("SOCKET_" + name, None)
    o.empty_display_type, o.empty_display_size = "ARROWS", 0.5
    o.location, o.rotation_euler = loc, (0, 0, math.radians(yaw))
    soc_c.objects.link(o); o.parent = bpy.data.objects[owner]; o["owner"] = owner


sockets = {E: [("FuelDrop", (HATCH_X, 0, DECK_Z + 0.3), 0), ("MainSmoke", (STACK_X, 0, 9.9), 0), ("Steam", (STACK_X - 0.7, 1.62, DECK_Z + 3.05), 0),
               ("Engine_Gangway", (-(CAR_LEN + GAP) / 2, 0, DECK_Z + 0.02), 0)],
           C: [("DeckBoiler", (0.2, 0.3, DECK_Z + 0.015), 0), ("SignalLamp", (6.2, 4.45, DECK_Z), 0), ("Crates", (3.2, 4.1, DECK_Z + 0.015), 0), ("Station", (-4.6, 0, DECK_Z + 0.015), 0), ("Carriage_Gangway", (-(CAR_LEN + GAP) / 2, 0, DECK_Z + 0.02), 0), ("EndRail", (-end_x(OPEN_HW) + 0.12, 0, DECK_Z), 0),
               ("RearBallista_L", (-6.1, 3.3, DECK_Z + 0.015), 180), ("RearBallista_R", (-6.1, -3.3, DECK_Z + 0.015), 180),
               ("Door_L", (0, DORMER_Y + 0.1, DOOR_Z0 + 0.02), 0), ("Door_R", (0, -DORMER_Y - 0.1, DOOR_Z0 + 0.02), 180), ("Ramp_L", (0, DORMER_Y + 0.24, DOOR_Z0 - 0.02), 0), ("Ramp_R", (0, -DORMER_Y - 0.24, DOOR_Z0 - 0.02), 180)],
           "SM_Train_DeckBoiler": [("Smoke", (0.35, 0, 5.45), 0), ("Steam_F", (2.9, 0.35, 3.1), 0), ("Steam_R", (-2.25, 0, 3.5), 0)],
           "SM_Train_Bogie": [("Axle_F", (0.85, 0, WHEEL_R - 0.03), 0), ("Axle_R", (-0.85, 0, WHEEL_R - 0.03), 0)],
           "SM_Train_Ballista_Base": [("BallistaHead", (0, 0, 1.605), 0)]}
for o, pre in ((E, "Engine"), (C, "Carriage")):
    for fx, x in (("F", 4.9), ("R", -4.9)):
        for sy, y in (("L", TRACK_Y), ("R", -TRACK_Y)):
            sockets[o].append(("%s_Bogie_%s%s" % (pre, fx, sy), (x, y, 0), 0))
for o, l in sockets.items():
    for n, p, yaw in l:
        socket(o, n, p, yaw)

bpy.ops.file.make_paths_relative() if bpy.data.filepath else None
master = OUT + "/VH_NightTrain_master.blend"
bpy.ops.wm.save_as_mainfile(filepath=master)
bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()

# ---------------------------------------------------------------- FBX, one file per game object
man = []
for ob in sorted(low.objects, key=lambda o: o.name):
    kids = list(ob.children)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [ob] + kids:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ob
    t = ob.modifiers.new("tri", "TRIANGULATE")
    bpy.ops.export_scene.fbx(filepath="%s/%s.fbx" % (FBX, ob.name), use_selection=True, object_types={"MESH", "EMPTY"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             use_mesh_modifiers=True, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False, path_mode="RELATIVE", axis_forward="-Z", axis_up="Y", use_tspace=False)
    ob.modifiers.remove(t)
    me = ob.data
    bb = [Vector(c) for c in ob.bound_box]
    man.append(dict(name=ob.name, tris=sum(len(q.vertices) - 2 for q in me.polygons), quads=sum(len(q.vertices) == 4 for q in me.polygons), faces=len(me.polygons),
                    size_m=[round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)], material=me.materials[0].name,
                    collision=sum(k.type == "MESH" for k in kids), sockets=[k.name for k in kids if k.type == "EMPTY"]))
json.dump(dict(units="1 Blender unit = 1 m", forward="+X", up="+Z", objects=man), open(OUT + "/asset-manifest.json", "w"), indent=1)
for m in man:
    print("%-26s tris %6d quads %5.1f%% size %s ucx %d sockets %d" % (m["name"], m["tris"], 100 * m["quads"] / m["faces"], m["size_m"], m["collision"], len(m["sockets"])))
