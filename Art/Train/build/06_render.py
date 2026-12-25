"""Renders the assembled train with three hard light bands and screen-space ink lines.
Usage: 06_render.py -- MASTER OUT_DIR VIEW[,VIEW] [bw|clay|wire] [scale]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np, cv2
from nt_scene import *
from nt_kit import Part, V
A = sys.argv[sys.argv.index("--") + 1:]
MASTER, OUT, VIEWS = A[0], A[1], A[2].split(",")
MODE = next((a for a in A[3:] if a in ("bw", "clay", "wire")), "")
K = float(next((a for a in A[3:] if a.replace(".", "").isdigit()), 1))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=MASTER)
s = bpy.context.scene
col = assemble(hull=("SM_Engine_Hull", None, "SM_Carriage_Hull", None))
for c in ("LOW", "COLLISION", "SOCKETS"):
    bpy.data.collections[c].hide_render = True
MID = -21.5


import nt_look as look
SAND = ((.80, .665, .47), (.76, .61, .42))
GREY = ((.80, .79, .77), (.70, .69, .67))
for m in list(bpy.data.materials):
    if m.name.startswith("M_Train_"):
        m.pass_index = 1
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
        if MODE in ("clay", "wire"):
            for l in list(m.node_tree.links):
                if l.to_node == b: m.node_tree.links.remove(l)
            b.inputs["Base Color"].default_value = (.5, .47, .44, 1); b.inputs["Emission Strength"].default_value = 0
for i, o in enumerate(col.objects):
    o.pass_index = 10 + i


def flat_obj(p, hexc, name):
    ob = p.obj("STAGE"); m = look.final_material(name, None, 1); m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*look.hexlin(hexc), 1); ob.data.materials.clear(); ob.data.materials.append(m)
    for q in ob.data.polygons: q.material_index = 0
    ob.pass_index = 0 if name == "sand" else 200 + len(bpy.data.collections["STAGE"].objects)
    return ob


# Stage: sand, twin tracks and plain figures for scale. None of this is part of the delivered train.
g = Part("stage_ground"); g.poly([(-300, -300, -0.42), (300, -300, -0.42), (300, 300, -0.42), (-300, 300, -0.42)], "Stone"); flat_obj(g, "c9a877" if not MODE == "clay" else "d9d2c8", "sand")
x0, x1 = -75, 40
b = Part("stage_bed")
for sy in (1, -1):
    b.prism([(x0, sy * TRACK_Y - 2, -0.42), (x1, sy * TRACK_Y - 2, -0.42), (x1, sy * TRACK_Y + 2, -0.42), (x0, sy * TRACK_Y + 2, -0.42)], [(x0, sy * TRACK_Y - 1.5, -0.22), (x1, sy * TRACK_Y - 1.5, -0.22), (x1, sy * TRACK_Y + 1.5, -0.22), (x0, sy * TRACK_Y + 1.5, -0.22)], "Stone")
flat_obj(b, "a08a72", "bed")
t = Part("stage_ties"); r = Part("stage_rails")
for sy in (1, -1):
    for i in range(int((x1 - x0) / 1.1)):
        t.box((x0 + i * 1.1, sy * TRACK_Y, -0.19), (0.45, 2.7, 0.14), "Wood")
    for w in (1, -1):
        r.box(((x0 + x1) / 2, sy * TRACK_Y + w * GAUGE / 2, -0.06), (x1 - x0, 0.14, 0.13), "Steel")
flat_obj(t, "5f4634", "ties"); flat_obj(r, "8d97a3", "rails")


def figure(i, x, y, hexc, h=1.8):
    p = Part("stage_figure_%d" % i); p.xf = Matrix.Translation((x, y, DECK_Z + 0.015)) @ Matrix.Scale(h / 1.8, 4)
    p.lathe((0, 0, 0), (0, 0, 1), [(0, 0), (0.2, 0.0), (0.17, 0.75), (0.3, 1.25), (0.3, 1.42), (0.1, 1.5), (0.17, 1.6), (0.17, 1.72), (0, 1.82)], "Steel", n=12)
    flat_obj(p, hexc, "fig%d" % i)


for i, a in enumerate([(-11.6, 0.8, "e8c24a"), (-13.2, -2.2, "4a86e8"), (-29.5, 1.5, "e8c24a"), (-31, -1.2, "4a86e8"), (-26.3, 0.4, "c24ad0"), (-26.0, -2.4, "c24ad0"), (0.6, 0.4, "4a86e8"), (-44.5, -0.6, "e8c24a")]):
    figure(i, *a)

sun = bpy.data.lights.new("Sun", "SUN"); sun.energy, sun.angle, sun.color = math.pi, 0.01, look.SUN_RGB
so = bpy.data.objects.new("Sun", sun); s.collection.objects.link(so)
so.rotation_euler = Vector((0.55, 0.62, -0.95)).to_track_quat("-Z", "Y").to_euler()
s.world = bpy.data.worlds.new("sky")


def shoot(name, ss=1.5):
    """The shared look from nt_look.py, with px=1.4 because the train is something players use."""
    from PIL import Image
    w, h = int(s.render.resolution_x * K), int(s.render.resolution_y * K)
    exr = "%s/%s.exr" % (OUT, name)
    look.render_passes(exr, int(w * ss), int(h * ss), samples=3)
    p = look.read_passes(exr); os.remove(exr)
    p["mi"] = np.where(p["emit"].max(-1) > 0.05, 3, p["mi"])          # Furnace light shares one material with the iron, so mark it by its glow.
    d = s.camera.matrix_world.to_3x3() @ Vector((0, 0, -1))
    im = look.ink(p, d, w, bg=GREY if MODE == "clay" else SAND, px=(w / 1920) * 1.4, lines=MODE != "wire")
    im = im if isinstance(im, Image.Image) else Image.fromarray(im)
    if im.size != (w, h): im = im.resize((w, h), Image.LANCZOS)
    im.save("%s/%s%s.png" % (OUT, name, "_" + MODE if MODE else ""))


V_ = dict(
    hero=lambda: camera((31, -27, 17), (0.5, 0.5, 2.2), lens=36, res=(1920, 1080)),
    sheet=lambda: camera((33.5, -20, 13), (-2.5, 0.5, 2.4), lens=33, res=(1920, 860)),
    front=lambda: camera((44, 0, 5.2), (0, 0, 3.1), lens=66, res=(1500, 720)),
    side=lambda: camera((-21.4, -100, 4.2), (-21.4, 0, 4.2), ortho=82, res=(2400, 330)),
    top=lambda: camera((-21.4, 0, 90), (-21.4, 0.001, 0), ortho=82, res=(2400, 470)),
    game55=lambda: game_camera(MID, 55), game80=lambda: game_camera(MID, 78),
    battle=lambda: game_camera(-27, 25), fuel=lambda: game_camera(3.4, 22),
    hatch=lambda: camera((11, -9.5, 14.5), (3.4, 0, 4.2), lens=36, res=(1600, 900)),
    camp=lambda: camera((-12, -13, 16), (-20.8, 0, 4.8), lens=36, res=(1600, 900)),
    forge=lambda: camera((-28.8, -13, 16), (-37.6, 0, 4.8), lens=36, res=(1600, 900)),
    work=lambda: camera((-41, -14, 16), (-50.6, 0, 4.8), lens=34, res=(1600, 900)),
    door=lambda: camera((-11, -20, 6.5), (-17.2, -5, 2.6), lens=38, res=(1600, 900)),
    rear=lambda: camera((-77, -20, 14), (-54, 0, 3.4), lens=38, res=(1600, 900)),
    eng=lambda: camera((3, -24, 9), (0.5, 0, 3.0), lens=28, res=(1600, 900)))
for v in VIEWS:
    V_[v]()
    shoot(v)
    print("shot", v, flush=True)
