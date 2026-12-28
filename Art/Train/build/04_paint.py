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
    "Track": ["Track_Sleeper_A", "Track_Sleeper_B", "Track_Sleeper_C", "Track_Sleeper_D", "Track_Rail", "Track_Joint", "Track_Rod", "Track_Bed_A", "Track_Bed_B"],
}
# sRGB hex: gunmetal, aged brass, copper pipe and dark timber, sampled from the second concept. Values follow the top-down readability rules.
PAL = dict(Iron="5f615f", IronDark="424547", Bronze="a87832", Wood="8a5a34", WoodDark="54362a", Canvas="988667", Glow="ff8a1e", Coal="2b2630",
           Stone="78747a", ClothRed="8f3530", Leather="7a4a30", Steel="a9b2bd", Deck="67615d", Dark="2c2028", Flame="ffe9a8", Hazard="c4922a",
           ClothTeal="2f6a70", AccentRed="e2483a", AccentOrange="ff9a2e", AccentTeal="45d3c4",
           Copper="8f6438", RailTop="94683a", Plate="8c8c88",
           RivetGold="7a5228", RivetIron="50545a", Glass="c8702a", Tie="6a4835", Ballast="685c4c", Gravel="74695a", Embers="2a2226", WindowFire="ffe9a8", FireBrick="6b4436")   # these two stay duller than heroes on purpose
METAL = ("Bronze", "Copper", "RailTop", "RivetGold")
UP_BOOST = dict(Deck=0.0, Glow=0.0, Flame=0.0, Dark=0.0, Glass=0.0, Embers=0.0, WindowFire=0.0, FireBrick=0.0, **{k: 0.0 for k in METAL})
# (metal, roughness) of every material that isn't plain cloth, wood or paint
ORM = dict(Bronze=(1, .5), Copper=(1, .45), RailTop=(1, .45), RivetGold=(1, .3), RivetIron=(.6, .5), Iron=(.5, .8), IronDark=(.5, .75), Steel=(.6, .5), Plate=(.5, .7), Deck=(.15, .9), Hazard=(.3, .6))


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
    if role == "Embers":
        # Lumps of coal with a dark crust. The gaps between them glow, and the hottest patches glow all over.
        wp = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 5.0, "Detail": 2.0}, out=1)
        wp = g.new("ShaderNodeVectorMath", {0: pos, 1: g.new("ShaderNodeVectorMath", {0: wp, 3: 0.09}, operation="SCALE")}, operation="ADD")
        gap = g.new("ShaderNodeTexVoronoi", {"Vector": wp, "Scale": 4.0}, feature="DISTANCE_TO_EDGE")
        hair = g.new("ShaderNodeTexVoronoi", {"Vector": wp, "Scale": 13.0}, feature="DISTANCE_TO_EDGE")
        hot = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 1.6, "Detail": 3.0, "Roughness": 0.65})
        ao = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.35}, out=1, samples=6); AO_LOCAL.append(ao.node)
        crack = g.m("SUBTRACT", 1.0, g.step(gap, 0.0, 0.10))
        thin = g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(hair, 0.0, 0.05)), g.m("MULTIPLY", g.step(hot, 0.5, 0.66), 0.5))
        heat = g.m("MAXIMUM", crack, thin)
        heat = g.m("MULTIPLY", heat, g.m("ADD", 0.12, g.m("MULTIPLY", g.step(hot, 0.38, 0.66), 0.72)))
        heat = g.m("ADD", heat, g.m("MULTIPLY", g.step(hot, 0.55, 0.75), 0.24))
        heat = g.m("ADD", heat, g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(ao, 0.25, 0.8)), 0.38), clamp=True)
        r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(heat, r.inputs[0]); r.color_ramp.interpolation = "EASE"
        e = r.color_ramp.elements
        e[0].position, e[0].color = 0.08, (0, 0, 0, 1); e[1].position, e[1].color = 1.0, (*lin("ffd878"), 1)
        for p, c in ((0.3, "5a0f08"), (0.5, "c8320a"), (0.74, "ff8a1e")):
            q = e.new(p); q.color = (*lin(c), 1)
        glow = r.outputs[0]
        ash = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 9.0, "Detail": 3.0})
        crust = g.mix(g.m("MULTIPLY", g.step(ash, 0.52, 0.66), g.m("MULTIPLY", g.step(nz, 0.3, 0.9), 0.5)), lin("241c20"), lin("7d7370"))
        col = g.mix(g.step(heat, 0.12, 0.55), crust, glow)
    elif role == "FireBrick":
        # Sooty bricks, 45 x 16 cm. The glow is the light of the coal: strong at the bottom and gone near the deck.
        flat = g.new("ShaderNodeCombineXYZ", {0: g.m("ADD", sep, sep.node.outputs[1]), 1: z})
        br = t.nodes.new("ShaderNodeTexBrick"); t.links.new(flat, br.inputs["Vector"])
        for k, v in dict(Color1=(*lin("7a4c3a"), 1), Color2=(*lin("54372f"), 1), Mortar=(*lin("241a1c"), 1)).items(): br.inputs[k].default_value = v
        br.inputs["Scale"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value, br.inputs["Mortar Size"].default_value = 1.0, 0.45, 0.16, 0.014
        soot = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 1.4, "Detail": 3.0})
        col = g.mix(g.m("MULTIPLY", g.step(soot, 0.42, 0.62), 0.6), br.outputs[0], lin("201a1e"))
        up = g.m("SUBTRACT", 1.0, g.step(g.m("ADD", z, g.m("MULTIPLY", soot, 0.7)), 2.75, 4.35))
        glow = g.mix(1.0, g.mix(up, (0, 0, 0), lin("ff7a22")), g.mix(0.45, col, lin("c08a6a")), mode="MULTIPLY")
    elif role in ("Glow", "Flame", "Glass", "WindowFire"):
        # Fire: hot yellow core, orange body, red-violet rim. No light needed.
        no = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 1.5, "Detail": 1.0, "Distortion": 1.2})
        ao = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.5}, out=1, samples=4); AO_LOCAL.append(ao.node)
        f = g.m("ADD", g.m("MULTIPLY", no, 1.0), g.m("MULTIPLY", ao, 0.25))
        r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(f, r.inputs[0]); r.color_ramp.interpolation = "EASE"
        cs = ("7a1a18", "f0520c", "ff9a22", "ffcf62") if role == "Glow" else ("7a2a10", "c8581c", "ee8c30", "ffc766") if role == "Glass" else ("ff9a3a", "ffc65a", "ffe79a", "fff8dc")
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
        st = dict(Deck=(0.55, 1.5, 1.5), Canvas=(1.6, 0.7, 0.7), Iron=(2.2, 2.2, 0.8), IronDark=(2.2, 2.2, 0.8), Tie=(5.0, 0.8, 3.0)).get(role, (1.5, 1.5, 0.5))
        p3 = g.new("ShaderNodeVectorMath", {0: p2, 1: st}, operation="MULTIPLY")
        big = g.new("ShaderNodeTexNoise", {"Vector": p3, "Scale": 0.8, "Detail": 0.0})
        mid = g.new("ShaderNodeTexVoronoi", {"Vector": p3, "Scale": 2.2, "Randomness": 1.0}, out=1, feature="F1")
        midv = g.new("ShaderNodeSeparateColor", {0: mid}, out=0)
        amp = {"Deck": 0.10, "Canvas": 0.12, "Dark": 0.06, "Iron": 0.13, "IronDark": 0.13, "Ballast": 0.12, "Gravel": 0.1}.get(role, 0.2)
        if role.startswith("Accent"):
            amp = 0.08
        stroke = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", g.step(big, 0.38, 0.62), 0.5), amp), g.m("MULTIPLY", g.m("SUBTRACT", midv, 0.5), amp * 0.8))
        stroke = g.m("ADD", stroke, g.m("MULTIPLY", g.m("SUBTRACT", tint, 0.5), 0.10 if role == "Deck" else 0.26))
        light = [min(1, c * 1.55 + 0.02) for c in base]
        dark = [c * k for c, k in zip(base, (0.45, 0.45, 0.5))]
        hi_c = g.mix(g.m("MULTIPLY", stroke, 1.6, clamp=True), base, light)
        col = g.mix(g.m("MULTIPLY", stroke, -1.6, clamp=True), hi_c, dark)
        an = g.new("ShaderNodeVectorMath", {0: nor}, operation="ABSOLUTE")
        sa = g.new("ShaderNodeSeparateXYZ", {0: an}).node.outputs
        side = g.m("GREATER_THAN", sa[1], sa[0])                          # streaks always run down the slope of the plate
        along = lambda f, k: g.mix(side, g.new("ShaderNodeVectorMath", {0: pos, 1: (k, f, k)}, operation="MULTIPLY"), g.new("ShaderNodeVectorMath", {0: pos, 1: (f, k, k)}, operation="MULTIPLY"))
        if role in ("Iron", "IronDark", "Plate"):
            near = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.35}, out=1, samples=4); AO_LOCAL.append(near.node)
            crowd = g.m("MULTIPLY", g.m("SUBTRACT", 1.0, near), 0.42)       # rust gathers round rivets, seams and fittings
            # Bluish steel showing through where the paint has worn thin.
            cn = g.new("ShaderNodeTexNoise", {"Vector": g.new("ShaderNodeVectorMath", {0: pos, 1: (7.1, 3.3, 9.2)}, operation="ADD"), "Scale": 0.8, "Detail": 3.0})
            col = g.mix(g.m("MULTIPLY", g.step(cn, 0.5, 0.64), 0.36), col, lin("596a70"))
            # Dark grime, then short rust runs with a brighter heart.
            gs = g.new("ShaderNodeTexNoise", {"Vector": along(2.6, 0.55), "Scale": 1.7, "Detail": 3.0, "Roughness": 0.6})
            col = g.mix(g.m("MULTIPLY", g.step(g.m("ADD", gs, crowd), 0.55, 0.66), 0.42), col, lin("2c2d31"))
            rn = g.new("ShaderNodeTexNoise", {"Vector": along(3.4, 0.5), "Scale": 1.3, "Detail": 4.0, "Roughness": 0.62})
            rv = g.m("ADD", rn, crowd)
            k = {"Iron": 0.95, "IronDark": 0.6, "Plate": 0.7}[role]
            col = g.mix(g.m("MULTIPLY", g.step(rv, 0.55, 0.62), k * 0.8), col, lin("66401f"))
            col = g.mix(g.m("MULTIPLY", g.step(rv, 0.63, 0.68), k), col, lin("a0602f"))
            # Pale dry-brush strokes and scratches.
            sc = g.new("ShaderNodeTexNoise", {"Vector": along(9.0, 0.9), "Scale": 1.6, "Detail": 2.0})
            br = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 0.9, "Detail": 1.0})
            col = g.mix(g.m("MULTIPLY", g.m("MULTIPLY", g.step(sc, 0.6, 0.66), g.step(br, 0.48, 0.6)), 0.5), col, lin("9a9f9c"))
        if role == "Deck":
            # Faint rust stains, kept weak because heroes are read against this floor.
            rn = g.new("ShaderNodeTexNoise", {"Vector": p2, "Scale": 0.55, "Detail": 2.0})
            col = g.mix(g.m("MULTIPLY", g.step(rn, 0.57, 0.68), 0.3), col, lin("7d5336"))
        if role == "Tie":
            # Long dark grain lines and one or two pale worn runs. A sleeper lies across the track, so its grain runs along Y.
            gr = g.new("ShaderNodeTexNoise", {"Vector": g.new("ShaderNodeVectorMath", {0: g.new("ShaderNodeVectorMath", {0: pos, 1: g.new("ShaderNodeVectorMath", {0: warp, 3: 0.12}, operation="SCALE")}, operation="ADD"), 1: (15.0, 0.8, 15.0)}, operation="MULTIPLY"), "Scale": 1.0, "Detail": 1.0})
            col = g.mix(g.m("MULTIPLY", g.step(gr, 0.56, 0.62), 0.6), col, lin("37251f"))
            col = g.mix(g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(gr, 0.34, 0.41)), 0.4), col, lin("93705a"))
        if role == "Ballast":
            # Packed stones: soft gaps between cells about 14 cm wide, and only in patches, so the bed stays calm under the rails.
            ce = g.new("ShaderNodeTexVoronoi", {"Vector": pos, "Scale": 7.0}, feature="DISTANCE_TO_EDGE")
            pt = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 1.3, "Detail": 1.0})
            col = g.mix(g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(ce, 0.03, 0.12)), g.m("MULTIPLY", g.step(pt, 0.4, 0.55), 0.42)), col, lin("3a322b"))
        if role == "Hazard":
            # Chipped yellow paint over dark iron.
            rn = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 2.4, "Detail": 4.0})
            col = g.mix(g.m("MULTIPLY", g.step(rn, 0.57, 0.62), 0.7), col, lin("4a3a26"))
        if role in METAL:
            # Shine that follows the shape: the side facing up and out goes to gold, the side facing down goes to dark brown.
            sy = g.m("SIGN", g.new("ShaderNodeSeparateXYZ", {0: pos}).node.outputs[1])
            L = g.new("ShaderNodeCombineXYZ", {0: 0.33, 1: g.m("MULTIPLY", sy, 0.52), 2: 0.79})
            dl = g.new("ShaderNodeVectorMath", {0: nor, 1: L}, operation="DOT_PRODUCT", out=1)
            sm = g.new("ShaderNodeTexNoise", {"Vector": along(2.4, 0.9), "Scale": 1.9, "Detail": 4.0, "Roughness": 0.65})
            t_ = g.m("ADD", g.m("MULTIPLY", dl, 0.34), g.m("ADD", 0.235, g.m("MULTIPLY", g.m("SUBTRACT", sm, 0.5), 0.7)))
            q = {"Bronze": ("33211a", "5e3f24", "8a5f30", "b5824a", "e6bc7a"), "RivetGold": ("2e1d16", "553718", "7e5626", "b98439", "f2cd80")}.get(role, ("30211c", "543a28", "7a5736", "a87a4a", "deb47e"))
            rp = t.nodes.new("ShaderNodeValToRGB"); t.links.new(t_, rp.inputs[0]); e = rp.color_ramp.elements
            e[0].position, e[0].color = 0.08, (*lin(q[0]), 1); e[1].position, e[1].color = 0.92, (*lin(q[4]), 1)
            for p_, c in ((0.3, q[1]), (0.52, q[2]), (0.73, q[3])):
                x = e.new(p_); x.color = (*lin(c), 1)
            col = rp.outputs[0]
            # Green-brown tarnish and fine scuffs.
            tn = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 2.1, "Detail": 4.0})
            col = g.mix(g.m("MULTIPLY", g.step(tn, 0.58, 0.66), 0.5), col, lin("4c3820"))
            sc = g.new("ShaderNodeTexNoise", {"Vector": along(9.0, 1.6), "Scale": 2.2, "Detail": 2.0})
            col = g.mix(g.m("MULTIPLY", g.step(sc, 0.62, 0.68), 0.45), col, lin(q[4]))
        # Painted light: tops catch warm light, undersides fall to violet.
        if role not in UP_BOOST:
            col = g.mix(g.m("MULTIPLY", g.step(nz, 0.35, 0.95), 0.42), col, light)
            col = g.mix(g.m("MULTIPLY", g.step(g.m("MULTIPLY", nz, -1.0), 0.05, 0.9), 0.6), col, dark)
        # Dark, calm base and clear top: hulls fade by height above the rails, props by height above the deck.
        z0, z1 = (0.6, 4.2) if shell or SET == "TrainParts" and False else (0.0, 1.1)
        if role != "Deck":
            fade = g.m("SUBTRACT", 1.0, g.step(z, z0, z1))
            col = g.mix(g.m("MULTIPLY", fade, 0.15 if role in METAL else 0.42 if shell else 0.35), col, g.mix(0.75, dark, lin("26282f")))
        # Contact shade and painted ink in the tight gaps.
        ao = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.9}, out=1, samples=5); AO_LOCAL.append(ao.node)
        col = g.mix(g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(ao, 0.25, 0.9)), 0.62), col, lin("251f29"))
        ink = g.new("ShaderNodeAmbientOcclusion", {"Distance": 0.07}, out=1, samples=5); AO_LOCAL.append(ink.node)
        # Worn light edges, wide enough to survive the camera distance.
        bev = g.new("ShaderNodeBevel", {"Radius": 0.045 if shell else 0.035}, samples=6)
        d = g.new("ShaderNodeVectorMath", {0: bev, 1: nor}, operation="DISTANCE", out=1)
        edge = g.m("MULTIPLY", g.step(d, *((0.1, 0.32) if role in ("Bronze", "RivetGold") else (0.42, 0.6))), g.step(ink, 0.5, 0.8)) if role in METAL else g.m("MULTIPLY", g.step(d, 0.12, 0.4), g.step(ink, 0.72, 0.95))
        wear = [min(1, c * 1.9 + 0.10) for c in base]
        if role in METAL:                                              # cream on the edges that face the light, brown on the ones that don't
            de = g.new("ShaderNodeVectorMath", {0: bev, 1: L}, operation="DOT_PRODUCT", out=1)
            wear = g.mix(g.step(de, 0.15, 0.6), lin("5a3a1e"), lin("f8dca0"))
        col = g.mix(g.m("MULTIPLY", edge, {"Deck": 0.35, "Dark": 0.0, "Coal": 0.35, "Gravel": 0.3, "Ballast": 0.15}.get(role, 0.78 if role in METAL else 0.75)), col, wear)
        col = g.mix(g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.step(ink, 0.45, 0.8)), 0.55 if role == "Deck" else 0.85), col, lin("1a1220"))
        glow = None
    me_, ro_ = ORM.get(role, (0.0, 0.95))
    rough = ro_
    if role in METAL or role in ("Iron", "IronDark", "Plate", "Steel", "RivetIron"):      # worn edges are polished, faces vary a little
        rv2 = g.new("ShaderNodeTexNoise", {"Vector": pos, "Scale": 1.8, "Detail": 2.0})
        rough = g.m("ADD", g.m("MULTIPLY", g.m("SUBTRACT", rv2, 0.5), 0.35), g.m("SUBTRACT", ro_, g.m("MULTIPLY", edge, 0.2)), clamp=True)
    # Red marks what the furnace lights: 0 on the window glass, its flames and the coal in the pit. The game colors those parts by the fire.
    orm = g.new("ShaderNodeCombineColor", {0: 0.0 if role in ("Glass", "Embers", "WindowFire", "FireBrick") else 1.0, 1: rough, 2: me_})
    x = g.new("ShaderNodeEmission", {0: orm}); x.node.name = "ORM"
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
for ob in bpy.data.objects:
    ob.hide_render = not ob.name.startswith("OCC_")        # neighbours that are not in this set, kept only so they leave contact shade
for tag, which in (("D", "PAINT"), ("E", "GLOW"), ("ORM", "ORM")):
    img = bpy.data.images.new(SET + "_" + tag, RES, RES, alpha=True); img.generated_color = (0, 0, 0, 0)
    wire(which)
    if tag == "E":
        scn.cycles.samples = 2
        if not used & {"Glow", "Flame", "Glass", "Embers", "WindowFire", "FireBrick"}:
            continue
    if tag == "ORM":
        scn.cycles.samples = 2; img.colorspace_settings.name = "Non-Color"
    for i, ob in enumerate(objs):
        for q in bpy.data.objects:
            q.hide_render = not q.name.startswith("OCC_%s_" % ob.name.split("_")[1] if SET == "Track" else "OCC_")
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
