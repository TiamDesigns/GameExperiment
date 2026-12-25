"""Unwraps each texture set, paints it with procedural brush work and bakes the paint to one image per set.
Usage: 04_paint.py -- WORK SET RES SAMPLES. Writes uv_SET.blend, SET_D_raw.png and SET_E_raw.png."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from nt_kit import ROLES
from nt_dims import *
WORK, SET, RES, SPP = sys.argv[sys.argv.index("--") + 1:][:4]
RES, SPP = int(RES), int(SPP)
SETS = {
    "Engine": ["Engine_SHELL", "Engine_PARTS"],
    "Carriage": ["Carriage_SHELL", "Carriage_PARTS", "SM_Carriage_Door", "SM_Carriage_Ramp"],
    "TrainParts": ["SM_Train_Wheelset", "SM_Train_Bogie", "SM_Train_Gangway", "SM_Train_EndRail", "SM_Train_Ballista_Base", "SM_Train_Ballista_Head"],
    "DeckParts": ["SM_Train_DeckBoiler", "SM_Train_SignalLamp", "SM_Train_Crates"],
    "StationCamp": ["SM_Station_Camp"], "StationForge": ["SM_Station_Forge"], "StationWorkshop": ["SM_Station_Workshop"],
}
# sRGB hex: gunmetal, aged brass, copper pipe and dark timber, sampled from the second concept. Values follow the top-down readability rules.
PAL = dict(Iron="69665f", IronDark="464648", Bronze="8b6431", Wood="8a5a34", WoodDark="54362a", Canvas="988667", Glow="ff8a1e", Coal="2b2630",
           Stone="78747a", ClothRed="8f3530", Leather="7a4a30", Steel="a9b2bd", Deck="67615d", Dark="2c2028", Flame="ffe9a8", Hazard="c4922a",
           ClothTeal="2f6a70", AccentRed="e2483a", AccentOrange="ff9a2e", AccentTeal="45d3c4",
           Copper="6d4d38", RailTop="7c593c", Plate="66666e")   # these two stay duller than heroes on purpose
UP_BOOST = dict(Deck=0.0, Glow=0.0, Flame=0.0, Dark=0.0)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


bpy.ops.wm.open_mainfile(filepath=WORK + "/built.blend")
scn = bpy.context.scene
objs = [bpy.data.objects[n] for n in SETS[SET]]
shell = objs[0] if objs[0].name.endswith("_SHELL") else None
for ob in bpy.data.objects:
    ob.hide_render = True

# ---------------------------------------------------------------- UVs
bpy.ops.object.select_all(action="DESELECT")
for ob in objs:
    ob.select_set(True)
    while ob.data.uv_layers:
        ob.data.uv_layers.remove(ob.data.uv_layers[0])
    ob.data.uv_layers.new(name="UVMap")
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.0, area_weight=0.6, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
# The game camera never sees the underside, so those faces give their texture space to the top.
for ob in objs:
    bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.active
    for f in bm.faces:
        k = 1.0
        if shell:
            hull = ob is shell
            zc = f.calc_center_median().z
            if f.normal.z < -0.6:
                k = 0.12 if hull else 0.5
            elif hull and f.normal.z > 0.9 and zc > 4:
                k = 1.25
            elif hull and abs(f.normal.x) > 0.9 and f.calc_center_median().x < 7:
                k = 0.7
        if k != 1.0:
            for l in f.loops:
                l[uv].uv *= k
    bm.to_mesh(ob.data); bm.free()
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=2.5 / RES * (RES / 2048) ** 0.5, shape_method="AABB")
bpy.ops.object.mode_set(mode="OBJECT")


# ---------------------------------------------------------------- paint
class N:
    """Tiny node-graph writer: every method returns an output socket."""

    def __init__(self, tree):
        self.t = tree

    def new(self, kind, inputs=None, out=0, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            s = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v
        return n.outputs[out]

    def m(self, op, a, b=0.0, c=0.0, clamp=False):
        return self.new("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp)

    def step(self, x, lo, hi):
        return self.new("ShaderNodeMapRange", {0: x, 1: lo, 2: hi, 3: 0.0, 4: 1.0}, interpolation_type="SMOOTHSTEP")

    def mix(self, f, a, b, mode="MIX"):
        n = self.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v if i == 0 else (*v, 1)
        return n.outputs[2]


AO_LOCAL = []


def paint(role):
    m = bpy.data.materials["R_" + role]
    t = m.node_tree; t.nodes.clear(); g = N(t)
    base = lin(PAL[role])
    geo = t.nodes.new("ShaderNodeNewGeometry")
    pos, nor = geo.outputs["Position"], geo.outputs["Normal"]
    sep = g.new("ShaderNodeSeparateXYZ", {0: pos}); z = sep.node.outputs[2]
    nz = g.new("ShaderNodeSeparateXYZ", {0: nor}).node.outputs[2]
    tint = g.new("ShaderNodeAttribute", attribute_name="tint_f", out=2)
    if role in ("Glow", "Flame"):
        # Fire: hot yellow core, orange body, red-violet rim. No light needed.
        no = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 1.5, "Detail": 1.0, "Distortion": 1.2})
        ao = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.5}, out=1, samples=4); AO_LOCAL.append(ao.node)
        f = g.m("ADD", g.m("MULTIPLY", no, 1.0), g.m("MULTIPLY", ao, 0.25))
        r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(f, r.inputs[0]); r.color_ramp.interpolation = "EASE"
        cs = ("7a1a18", "f0520c", "ff9a22", "ffcf62") if role == "Glow" else ("ff9a3a", "ffc65a", "ffe79a", "fff8dc")
        e = r.color_ramp.elements
        e[0].position, e[0].color = 0.35, (*lin(cs[0]), 1); e[1].position, e[1].color = 1.0, (*lin(cs[3]), 1)
        for p, c in ((0.55, cs[1]), (0.78, cs[2])):
            q = e.new(p); q.color = (*lin(c), 1)
        col = r.outputs[0]
        glow = col
    else:
        # Broad strokes, at least 13 cm wide, that follow the form. Quantised noise gives them edges like paint.
        warp = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 0.9, "Detail": 1.0}, out=1)
        p2 = g.new("ShaderNodeVectorMath", {0: pos, 1: g.new("ShaderNodeVectorMath", {0: warp, 3: 0.9}, operation="SCALE")}, operation="ADD")
        st = dict(Deck=(0.55, 1.5, 1.5), Canvas=(1.6, 0.7, 0.7)).get(role, (1.5, 1.5, 0.5))
        p3 = g.new("ShaderNodeVectorMath", {0: p2, 1: st}, operation="MULTIPLY")
        big = g.new("ShaderNodeTexNoise", {"Vector": p3, "Scale": 0.8, "Detail": 0.0})
        mid = g.new("ShaderNodeTexVoronoi", {"Vector": p3, "Scale": 2.2, "Randomness": 1.0}, out=1, feature="F1")
        midv = g.new("ShaderNodeSeparateColor", {0: mid}, out=0)
        amp = {"Deck": 0.10, "Canvas": 0.12, "Dark": 0.06, "Iron": 0.13, "IronDark": 0.13}.get(role, 0.2)
        if role.startswith("Accent"):
            amp = 0.08
        stroke = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", g.step(big, 0.38, 0.62), 0.5), amp), g.m("MULTIPLY", g.m("SUBTRACT", midv, 0.5), amp * 0.8))
        stroke = g.m("ADD", stroke, g.m("MULTIPLY", g.m("SUBTRACT", tint, 0.5), 0.10 if role == "Deck" else 0.26))
        light = [min(1, c * 1.55 + 0.02) for c in base]
        dark = [c * k for c, k in zip(base, (0.45, 0.42, 0.56))]
        hi_c = g.mix(g.m("MULTIPLY", stroke, 1.6, clamp=True), base, light)
        col = g.mix(g.m("MULTIPLY", stroke, -1.6, clamp=True), hi_c, dark)
        if role in ("Iron", "IronDark"):
            # Rust washes that run down the plates.
            an = g.new("ShaderNodeVectorMath", {0: nor}, operation="ABSOLUTE")
            sa = g.new("ShaderNodeSeparateXYZ", {0: an}).node.outputs
            side = g.m("GREATER_THAN", sa[1], sa[0])                      # streaks always run down the slope of the plate
            rp = g.mix(side, g.new("ShaderNodeVectorMath", {0: p2, 1: (0.3, 3.0, 0.2)}, operation="MULTIPLY"), g.new("ShaderNodeVectorMath", {0: p2, 1: (3.0, 0.3, 0.2)}, operation="MULTIPLY"))
            rn = g.new("ShaderNodeTexNoise", {"Vector": rp, "Scale": 1.1, "Detail": 2.0})
            col = g.mix(g.m("MULTIPLY", g.step(rn, 0.56, 0.68), 0.68 if role == "Iron" else 0.3), col, lin("83502f"))
            gs = g.new("ShaderNodeTexNoise", {"Vector": g.new("ShaderNodeVectorMath", {0: rp, 1: (3.7, 9.1, 1.3)}, operation="ADD"), "Scale": 1.9, "Detail": 1.0})
            col = g.mix(g.m("MULTIPLY", g.step(gs, 0.52, 0.64), 0.38), col, lin("2b2a30"))
            cn = g.new("ShaderNodeTexNoise", {"Vector": g.new("ShaderNodeVectorMath", {0: p2, 1: (7.1, 3.3, 9.2)}, operation="ADD"), "Scale": 0.55, "Detail": 1.0})
            col = g.mix(g.m("MULTIPLY", g.step(cn, 0.55, 0.68), 0.28), col, lin("5f7079"))
        if role == "Deck":
            # Faint rust stains, kept weak because heroes are read against this floor.
            rn = g.new("ShaderNodeTexNoise", {"Vector": p2, "Scale": 0.55, "Detail": 2.0})
            col = g.mix(g.m("MULTIPLY", g.step(rn, 0.6, 0.72), 0.2), col, lin("7d5336"))
        if role in ("Hazard", "Bronze", "Copper"):
            # Chipped paint on the rim, tarnish on the metals.
            rn = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 2.4 if role == "Hazard" else 1.6, "Detail": 3.0})
            col = g.mix(g.m("MULTIPLY", g.step(rn, 0.57, 0.66), 0.6 if role == "Hazard" else 0.42), col, lin("4a3326"))
        # Painted light: tops catch warm light, undersides fall to violet.
        if role not in UP_BOOST:
            col = g.mix(g.m("MULTIPLY", g.step(nz, 0.35, 0.95), 0.42), col, light)
            col = g.mix(g.m("MULTIPLY", g.step(g.m("MULTIPLY", nz, -1.0), 0.05, 0.9), 0.6), col, dark)
        # Dark, calm base and clear top: hulls fade by height above the rails, props by height above the deck.
        z0, z1 = (0.6, 4.2) if shell or SET == "TrainParts" and False else (0.0, 1.1)
        if role != "Deck":
            fade = g.m("SUBTRACT", 1.0, g.step(z, z0, z1))
            col = g.mix(g.m("MULTIPLY", fade, 0.55 if shell else 0.35), col, g.mix(0.75, dark, lin("2a2440")))
        # Contact shade and painted ink in the tight gaps.
        ao = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.9}, out=1, samples=5); AO_LOCAL.append(ao.node)
        col = g.mix(g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(ao, 0.25, 0.9)), 0.62), col, lin("2a1f33"))
        ink = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.07}, out=1, samples=5); AO_LOCAL.append(ink.node)
        # Worn light edges, wide enough to survive the camera distance.
        bev = g.new("ShaderNodeBevel", {"Radius": 0.045 if shell else 0.035}, samples=6)
        d = g.new("ShaderNodeVectorMath", {0: bev, 1: nor}, operation="DISTANCE", out=1)
        edge = g.m("MULTIPLY", g.step(d, 0.12, 0.4), g.step(ink, 0.72, 0.95))
        wear = [min(1, c * 1.9 + 0.10) for c in base]
        col = g.mix(g.m("MULTIPLY", edge, {"Deck": 0.35, "Dark": 0.0, "Coal": 0.35}.get(role, 0.75)), col, wear)
        col = g.mix(g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(ink, 0.45, 0.8)), 0.55 if role == "Deck" else 0.85), col, lin("1a1220"))
        glow = None
    e = g.new("ShaderNodeEmission", {0: col}); e.node.name = "PAINT"
    k = g.new("ShaderNodeEmission", {0: glow if glow else (0, 0, 0, 1)}); k.node.name = "GLOW"
    o = t.nodes.new("ShaderNodeOutputMaterial"); o.name = "OUT"; t.links.new(e, o.inputs[0])


used = {ob.data.materials[p.material_index].name[2:] for ob in objs for p in ob.data.polygons}
if shell:
    hi = bpy.data.objects[SET + "_HIGH"]
    used |= {hi.data.materials[p.material_index].name[2:] for p in hi.data.polygons}
for r in used:
    paint(r)


def wire(which):
    for r in used:
        t = bpy.data.materials["R_" + r].node_tree
        t.links.new(t.nodes[which].outputs[0], t.nodes["OUT"].inputs[0])


# ---------------------------------------------------------------- bake
scn.render.engine = "CYCLES"
scn.cycles.device, scn.cycles.samples, scn.cycles.use_denoising = "CPU", SPP, False
scn.cycles.use_adaptive_sampling = False
scn.render.threads_mode = "AUTO"
world = scn.world or bpy.data.worlds.new("w"); scn.world = world
scn.render.bake.margin = max(4, RES // 256)


def bake(img, target, source=None, clear=False):
    for ob in bpy.data.objects:
        ob.select_set(False)
    for m in {ms.material for o in ([target] if not source else [target]) for ms in o.material_slots}:
        n = m.node_tree.nodes.get("IMG") or m.node_tree.nodes.new("ShaderNodeTexImage")
        n.name, n.image = "IMG", img
        m.node_tree.nodes.active = n
    target.hide_render = False; target.select_set(True)
    if source:
        source.hide_render = False; source.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.bake(type="EMIT", use_selected_to_active=bool(source), cage_extrusion=0.1, max_ray_distance=0.25, use_clear=clear, margin=scn.render.bake.margin)


t0 = time.time()
for tag, which in (("D", "PAINT"), ("E", "GLOW")):
    img = bpy.data.images.new(SET + "_" + tag, RES, RES, alpha=True); img.generated_color = (0, 0, 0, 0)
    wire(which)
    if tag == "E":
        scn.cycles.samples = 2
        if not used & {"Glow", "Flame"}:
            continue
    for i, ob in enumerate(objs):
        for q in bpy.data.objects:
            q.hide_render = True
        if ob is shell:
            if tag == "E":
                continue
            # The painted plates come from HIGH, together with a copy of the parts so contact shade lands under them.
            src = hi.copy(); src.data = hi.data.copy(); parts = objs[1].copy(); parts.data = objs[1].data.copy()
            for o in (src, parts):
                scn.collection.objects.link(o); o.select_set(True)
            for o in bpy.data.objects:
                o.select_set(o in (src, parts))
            bpy.context.view_layer.objects.active = src; bpy.ops.object.join()
            for n in AO_LOCAL: n.only_local = True
            bake(img, ob, src)
            for n in AO_LOCAL: n.only_local = False
            bpy.data.objects.remove(src)
        else:
            if shell and i == 1:
                shell.hide_render = False
            bake(img, ob)
        print("baked", tag, ob.name, "%.0fs" % (time.time() - t0), flush=True)
    img.filepath_raw = "%s/%s_%s_raw.png" % (WORK, SET, tag); img.file_format = "PNG"; img.save()

# Keep the unwrapped meshes for the delivery step.
for ob in list(bpy.data.objects):
    if ob not in objs:
        bpy.data.objects.remove(ob)
bpy.ops.wm.save_as_mainfile(filepath="%s/uv_%s.blend" % (WORK, SET))
