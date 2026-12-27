"""Track: a sleeper with its plates and spikes, a rail, a joint, a tie rod and a stone bed, plus one straight piece made from them.
Step 1: 09_track.py -- build WORK          models the parts, laid out for 04_paint.py (set "Track")
Step 2: 09_track.py -- export WORK OUT     writes SM_Track_Straight.glb and SM_Track_Parts.glb into OUT/Godot
The track runs along X here. The top of the rails is height 0 and one set of tracks is centred on y = 0. See track_all.sh."""
import sys, os, math, random, json, struct, tempfile, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector, noise
from nt_kit import Part
from nt_dims import *
MODE, WORK = sys.argv[sys.argv.index("--") + 1:][:2]
SEG = CAR_LEN + GAP                  # one straight piece is as long as a car and its gap
PITCH = SEG / 20                     # from sleeper to sleeper
RAIL_Y = GAUGE / 2
SLEEPER_TOP, SLEEPER_LOW = -0.12, -0.28
GROUND = -0.26                       # scenes put the ground here
LIFT = 1.4                           # parts are painted this much higher, so the paint's dark fade near the ground stays off them
KINDS = "ABCD"
SPARE = .08
SLEEPERS = ["Track_Sleeper_" + k for k in KINDS]
BEDS = ["Track_Bed_A", "Track_Bed_B"]
BED_LEN = 2 * PITCH


def bed_height(d):
    """Height of the stone bed at a distance from the middle of the track: flat between the sleepers, then a shoulder."""
    pts = [(0, -0.175), (1.42, -0.165), (1.62, -0.195), (1.98, GROUND - 0.03)]
    for (a, h), (b, k) in zip(pts, pts[1:]):
        if d <= b: return h + (k - h) * (d - a) / (b - a)
    return pts[-1][1]


def sleeper(kind):
    """A beveled timber with iron end bands, two tie plates and two square-headed spikes a plate, set on a diagonal."""
    p = Part("Track_Sleeper_" + kind); r = random.Random(kind + "tie")
    k = KINDS.index(kind)
    half, w = 1.3 + (0, .035, -.03, .015)[k], (.36, .34, .37, .35)[k]
    turn = Matrix.Rotation(math.radians((0, .9, -.7, .4)[k]), 3, "Z")
    mid = (SLEEPER_TOP + SLEEPER_LOW) / 2; h = SLEEPER_TOP - SLEEPER_LOW
    # Three lengths of timber in one solid: the waist is a little narrower than the ends, like a hand-cut beam.
    ys = [-half, -half * .55, half * .6, half]; ws = [w, w * .95, w * .97, w * 1.02]
    c = .022
    rings = []
    for y, b in zip(ys, ws):
        e = c * 1.0
        ring = [(-b / 2, SLEEPER_LOW), (b / 2, SLEEPER_LOW), (b / 2, SLEEPER_TOP - e), (b / 2 - e, SLEEPER_TOP), (-b / 2 + e, SLEEPER_TOP), (-b / 2, SLEEPER_TOP - e)]
        rings.append(p._verts([turn @ Vector((x, y, z)) for x, z in ring]))
    fs = [p.bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i])) for a, b in zip(rings, rings[1:]) for i in range(6)]
    for q in (rings[0][::-1], rings[-1]):
        fs += [p.bm.faces.new((q[0], q[1], q[2], q[5])), p.bm.faces.new((q[5], q[2], q[3], q[4]))]
    p._closed(fs); p._finish(fs, "Tie", (.35, .75, .15, .55)[k])
    # Iron bands stop the ends from splitting.
    for s in (1, -1):
        y = s * (half - .13)
        p.box(turn @ Vector((0, y, (SLEEPER_TOP + .012 + SLEEPER_LOW) / 2)), (w * 1.02 + .024, .075, h + .012), "IronDark", rot=turn, bev=.008, tint=.6)
    # One long split in the timber on two of the four, cut as a thin dark wedge.
    if k in (1, 2):
        y0 = (-.42, .1)[k - 1]; x0 = (.05, -.07)[k - 1]
        a, b, t = Vector((x0, y0, 0)), Vector((x0 + .015, y0 + .46, 0)), SLEEPER_TOP + .0015
        p.poly([turn @ Vector(q) for q in ((a.x, a.y, t), (x0 + .018, y0 + .2, t), (b.x, b.y, t), (x0 - .006, y0 + .24, t))], "Dark")
    for s in (1, -1):
        cy = s * RAIL_Y
        # The plate spreads the load of the rail over the timber. Its two shoulders hold the foot of the rail.
        p.box((0, cy, SLEEPER_TOP + .008), (.25, .5, .024), "Iron", bev=.006, tint=.8, taper=(.94, .96))
        for t in (1, -1):
            p.box((0, cy + t * .122, SLEEPER_TOP + .03), (.2, .03, .024), "Iron", tint=.6, taper=(.95, .6))
            for x in (.055 * t * s,):
                # A track spike: a square neck and a head that leans over the foot of the rail.
                q = Vector((x, cy + t * .168, SLEEPER_TOP + .02))
                hd = Vector((x, cy + t * .154, SLEEPER_TOP + .052))
                p.prism([q + Vector((a * .026, b * .026, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                        [hd + Vector((a * .042, b * .042, -.012)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "RivetGold", tint=.6)
                p.prism([hd + Vector((a * .042, b * .042, -.012)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                        [hd + Vector((a * .027, b * .027, .012)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "RivetGold", tint=.6)
    return p


PROFILE = [(.095, -.1), (.095, -.086), (.03, -.07), (.026, -.045), (.062, -.036), (.062, -.012), (.046, 0)]      # half the section of a rail: foot, web, head


def rail(length=PITCH, name="Track_Rail", y=0.0):
    p = Part(name)
    ring = [(a, z) for a, z in PROFILE] + [(-a, z) for a, z in PROFILE[::-1]]
    n = len(ring)
    # The rail is painted a little too long at both ends and cut in export(), so the paint has no dark line where two pieces meet.
    lines = [p._verts([(x, y + u, z) for u, z in ring]) for x in (-length / 2 - SPARE, -length / 2, length / 2, length / 2 + SPARE)]
    for a, b in zip(lines, lines[1:]):
        for i in range(n - 1):
            f = p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            head = min(ring[i][1], ring[i + 1][1]) >= -.037
            p._finish([f], "Steel" if head else "IronDark", .5)
    p.bm.normal_update()
    return p


def joint(y=0.0):
    """Where two rails meet: a gap in the head, a bar on both sides of the web and four bolts through each bar."""
    p = Part("Track_Joint")
    p.box((0, y, -.0165), (.016, .127, .036), "Dark")
    for s in (1, -1):
        p.box((0, y + s * .047, -.062), (.62, .034, .042), "Iron", bev=.007, tint=.7)
        for x in (-.23, -.08, .08, .23):
            p.box((x, y + s * .075, -.062), (.05, .026, .036), "RivetGold", tint=.6, taper=(.8, 1))
    return p


def rod():
    """Tie rod: holds the two rails at the right distance. It runs under the rails between two sleepers."""
    p = Part("Track_Rod")
    p.cyl((0, -RAIL_Y - .17, -.118), (0, RAIL_Y + .17, -.118), .02, "IronDark", n=6, tint=.7)
    for s in (1, -1):
        for t in (1, -1):
            y = s * RAIL_Y + t * .125
            p.cyl((0, y - .02, -.118), (0, y + .02, -.118), .042, "RivetGold", n=6, tint=.5)
    p.cyl((0, -.09, -.118), (0, .09, -.118), .036, "Bronze", n=6, tint=.5)            # the turnbuckle that sets the width
    return p


def bed(name):
    """Two sleepers' worth of bed: a low bank whose surface repeats at both ends, with larger stones only along the edges."""
    p = Part(name); r = random.Random(name); nx = 6
    ds = [-1.98, -1.62, -1.42, -.75, 0, .75, 1.42, 1.62, 1.98]
    grid = []
    for i in range(nx + 1):
        x = -BED_LEN / 2 + BED_LEN * i / nx; row = []
        end = i in (0, nx)
        for d in ds:
            wob = 0 if end else (r.random() - .5)
            y = d + (wob * .16 if abs(d) > 1.9 else 0)
            row.append(p._verts([(x + (0 if end else (r.random() - .5) * .1), y, bed_height(abs(d)) + (0 if abs(d) > 1.9 else wob * .022))])[0])
        grid.append(row)
    for i in range(nx):
        for j in range(len(ds) - 1):
            p._finish([p.bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))], "Ballast", .5)
    # Edge stones: few, low and large enough to read as stones from the game camera. None between the rails, where they would be noise.
    n = 4
    for s in (1, -1):
        for i in range(n):
            x = -BED_LEN / 2 + BED_LEN * (i + .5 + (r.random() - .5) * .5) / n
            size = r.choice((.08, .11, .15)) * r.uniform(.9, 1.1)
            x = max(-BED_LEN / 2 + size, min(BED_LEN / 2 - size, x))
            d = r.choice((1.52, 1.68, 1.8, 1.9)) + r.uniform(-.05, .05)
            z = bed_height(d); a0 = r.random() * 6.3
            m = 5
            lo = [(x + math.cos(a0 + 6.2832 * k / m) * size * r.uniform(.85, 1.15), s * d + math.sin(a0 + 6.2832 * k / m) * size * r.uniform(.8, 1.1), z - .03) for k in range(m)]
            top = [(x + (q[0] - x) * .62, s * d + (q[1] - s * d) * .62, z + size * r.uniform(.3, .42)) for q in lo]
            p.prism(lo, top, "Gravel", tint=r.random())
    return p


def build():
    os.makedirs(WORK, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.context.scene.world: bpy.context.scene.world = bpy.data.worlds.new("w")
    up = Matrix.Translation((0, 0, LIFT)); made = {}
    for q in [sleeper(k) for k in KINDS] + [rail(), joint(), rod()] + [bed(n) for n in BEDS]:
        n = q.name
        # Nothing ever sees what lies flat on its neighbour, so those faces go. The bed itself has none.
        q.bm.normal_update()
        for f in [f for f in q.bm.faces if f.normal.z < -.7 and n[6:9] in ("Sle", "Bed")]: q.bm.faces.remove(f)
        made[n] = q.obj("TRACK"); print("part", n, sum(len(f.vertices) - 2 for f in made[n].data.polygons), "triangles")

    def neighbour(name, *moves):
        """Copies that only leave contact shade on the part being painted."""
        for i, (src, M) in enumerate(moves):
            o = made[src].copy(); o.data = made[src].data.copy(); o.data.transform(M); o.name = "OCC_%s_%s%d" % (name, src, i); bpy.context.scene.collection.objects.link(o)
    T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
    neighbour("Sleeper", ("Track_Rail", T(0, RAIL_Y)), ("Track_Rail", T(0, -RAIL_Y)), ("Track_Bed_A", T(PITCH / 2)))
    neighbour("Rail", ("Track_Sleeper_A", T(0, -RAIL_Y)))
    neighbour("Bed", *[(SLEEPERS[i], T(x)) for i, x in ((0, -PITCH / 2), (3, PITCH / 2), (1, -1.5 * PITCH), (2, 1.5 * PITCH))])
    for o in bpy.data.objects:
        o.data.transform(up)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + "/built.blend")


# ---------------------------------------------------------------- export
def straight():
    """Where every part goes in one straight piece with two sets of tracks. The order never puts the same sleeper next to itself."""
    r = random.Random(4); out = []
    for s in (1, -1):
        last = None
        for i in range(20):
            x = -SEG / 2 + (i + .5) * PITCH
            k = r.choice([q for q in SLEEPERS if q != last and not (i == 19 and q == first)]); last = k
            if i == 0: first = k
            out.append((k, x, s * TRACK_Y, r.random() < .5))
            for w in (1, -1): out.append(("Track_Rail", x, s * TRACK_Y + w * RAIL_Y, False))
        for i in range(10):
            out.append((BEDS[(i + (s < 0)) % 2], -SEG / 2 + (i + .5) * BED_LEN, s * TRACK_Y, i % 4 > 1))
        for i in (5, 15):                       # a joint every 8.4 m, always over the gap between two sleepers
            for w in (1, -1): out.append(("Track_Joint", -SEG / 2 + i * PITCH, s * TRACK_Y + w * RAIL_Y, False))
        for i in (2, 7, 12, 17):
            out.append(("Track_Rod", -SEG / 2 + (i + 1) * PITCH, s * TRACK_Y, False))
    return out


def export():
    OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 3]); TEX = OUT + "/Textures"; GD = OUT + "/Godot"; os.makedirs(GD, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=WORK + "/uv_Track.blend")
    imgs = [bpy.data.images.load("%s/T_Train_Track_%s.png" % (TEX, t)) for t in ("D", "ORM")]; imgs[1].colorspace_settings.name = "Non-Color"
    mats = {}
    for n in ("Sleeper", "Rail", "Bed"):
        m = mats[n] = bpy.data.materials.new("M_Track_" + n); m.use_nodes = True; t = m.node_tree
        b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED")
        i = t.nodes.new("ShaderNodeTexImage"); i.image = imgs[0]; t.links.new(i.outputs[0], b.inputs["Base Color"])
        o = t.nodes.new("ShaderNodeTexImage"); o.image = imgs[1]; q = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(o.outputs[0], q.inputs[0])
        t.links.new(q.outputs[1], b.inputs["Roughness"]); t.links.new(q.outputs[2], b.inputs["Metallic"])
    use = dict(Joint="Rail", Rod="Rail")
    objs = [o for o in bpy.data.objects if o.name.startswith("Track_")]
    for o in objs:
        kind = o.name.split("_")[1]
        o.data.transform(Matrix.Translation((0, 0, -LIFT)))
        o.data.materials.clear(); o.data.materials.append(mats[use.get(kind, kind)])
        for a in [a.name for a in o.data.attributes if a.name == "tint_f"]: o.data.attributes.remove(o.data.attributes[a])
    parts = {o.name: o for o in objs}
    bm = bmesh.new(); me = parts["Track_Rail"].data; bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > PITCH / 2], context="FACES"); bm.to_mesh(me); bm.free()
    copies = []
    for n, x, y, flip in straight():
        o = parts[n].copy(); o.data = parts[n].data.copy()
        o.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi if flip else 0, 4, "Z")); bpy.context.scene.collection.objects.link(o); copies.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in copies: o.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]; bpy.ops.object.join(); st = copies[0]; st.name = st.data.name = "SM_Track_Straight"
    R = Matrix.Rotation(math.radians(90), 4, "Z")               # Godot's front is -Z, which is Blender's +Y
    for o in objs + [st]: o.data.transform(R)
    tmp = tempfile.mkdtemp()
    for name, sel in (("SM_Track_Straight", [st]), ("SM_Track_Parts", objs)):
        bpy.ops.object.select_all(action="DESELECT")
        for o in sel: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath="%s/%s.gltf" % (tmp, name), export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_keep_originals=False, export_texture_dir="", export_extras=False)
        pack("%s/%s.gltf" % (tmp, name), "%s/%s.glb" % (GD, name))
        print("TRACK", name, sum(len(f.vertices) - 2 for o in sel for f in o.data.polygons), "triangles")
    os.makedirs(OUT + "/blend", exist_ok=True)
    for i, o in enumerate(objs): o.location = (i * 3.0, 14, 0)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "/blend/NightTrain_Track.blend", relative_remap=True)


def pack(gltf, glb):
    """Joins .gltf and .bin into one .glb whose pictures stay in ../Textures, the same way 08_godot.py does it for the train."""
    j = json.load(open(gltf)); raw = open(os.path.dirname(gltf) + "/" + j["buffers"][0].pop("uri"), "rb").read()
    for i in j.get("images", []):
        i["uri"] = "../Textures/" + re.sub(r"-\d+(?=\.png$)", "", os.path.basename(i["uri"])); i.pop("mimeType", None)
    for m in j.get("materials", []):
        r = m.get("pbrMetallicRoughness", {})
        if "metallicRoughnessTexture" in r: r["metallicFactor"] = 0.35
    a = json.dumps(j, separators=(",", ":")).encode(); a += b" " * (-len(a) % 4); raw += b"\0" * (-len(raw) % 4)
    with open(glb, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(a) + len(raw)) + struct.pack("<II", len(a), 0x4E4F534A) + a + struct.pack("<II", len(raw), 0x004E4942) + raw)


build() if MODE == "build" else export()
