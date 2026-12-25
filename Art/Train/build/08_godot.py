"""Exports every game object for Godot 4: one .glb each, sharing the pictures in ../Textures, plus scenes that put the train together.
Usage: blender --background --python 08_godot.py -- MASTER DELIVERY
In Godot the train faces -Z and Y is up. Collision becomes StaticBody3D shapes on import, because of the -convcolonly names. Sockets become Node3D."""
import sys, os, re, math, json, struct, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
from nt_scene import *
from nt_kit import Part
MASTER, D = [os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2]]
OUT = D + "/Godot"; TMP = bpy.app.tempdir + "gltf"
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); os.makedirs(TMP, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=MASTER)
R = Matrix.Rotation(math.radians(90), 4, "Z"); Ri = R.inverted()        # Blender +X becomes Blender +Y, which glTF calls -Z
UP_Y = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))

# ---------------------------------------------------------------- one straight piece of track, as long as a car and its gap
SEG = CAR_LEN + GAP


def track():
    p = Part("SM_Track_Straight")
    for sy in (1, -1):
        for i in range(16):
            p.box((-SEG / 2 + (i + .5) * SEG / 16, sy * TRACK_Y, -0.19), (0.45, 2.7, 0.14), "Wood")
        for w in (1, -1):
            p.box((0, sy * TRACK_Y + w * GAUGE / 2, -0.06), (SEG, 0.14, 0.13), "Steel")
    o = p.obj("LOW"); me = o.data
    wood = [me.materials[q.material_index].name for q in me.polygons]; me.materials.clear()
    for n, c in (("M_Track_Sleeper", "5f4634"), ("M_Track_Rail", "8d97a3")):
        m = bpy.data.materials.new(n); b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        lin = [((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(c)]
        b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = 0.85; me.materials.append(m)
    for q, n in zip(me.polygons, wood): q.material_index = 0 if "Wood" in n else 1
    o.name = me.name = "SM_Track_Straight"
    return o


track()


def pack(gltf, glb):
    """Joins .gltf and .bin into one .glb whose pictures stay outside, so parts that share a texture don't each carry a copy."""
    j = json.load(open(gltf)); raw = open(os.path.dirname(gltf) + "/" + j["buffers"][0].pop("uri"), "rb").read()
    for i in j.get("images", []):
        i["uri"] = "../Textures/" + re.sub(r"-\d+(?=\.png$)", "", os.path.basename(i["uri"])); i.pop("mimeType", None)
    # Fully metal bronze is black wherever a scene has no sky to reflect. The map keeps the true mask; this factor keeps the paint visible.
    for m in j.get("materials", []):
        r = m.get("pbrMetallicRoughness", {})
        if "metallicRoughnessTexture" in r: r["metallicFactor"] = 0.35
    a = json.dumps(j, separators=(",", ":")).encode(); a += b" " * (-len(a) % 4); raw += b"\0" * (-len(raw) % 4)
    with open(glb, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(a) + len(raw)) + struct.pack("<II", len(a), 0x4E4F534A) + a + struct.pack("<II", len(raw), 0x004E4942) + raw)


names = []
place = assemble(hull=("SM_Engine_Hull", None, "SM_Carriage_Hull", None))      # record where every part goes before anything is turned
parts = [(o.name.split("I_", 1)[1].rsplit("_", 1)[0], o.matrix_world.copy()) for o in place.objects]
for o in list(place.objects): bpy.data.objects.remove(o)
for ob in sorted(bpy.data.collections["LOW"].objects, key=lambda o: o.name):
    kids = list(ob.children); n = 0
    for k in kids:
        M = k.matrix_local.copy(); k.matrix_parent_inverse = Matrix.Identity(4)
        if k.type == "MESH":
            n += 1; k.name = "Collision%02d-convcolonly" % n; k.data.transform(R @ M); k.matrix_local = Matrix.Identity(4)
        else:
            k.name = k.name.replace("SOCKET_", "Socket_"); k.matrix_local = R @ M @ Ri
    ob.data.transform(R)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [ob] + kids:
        o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath="%s/%s.gltf" % (TMP, ob.name), export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_yup=True, export_animations=False,
                              export_keep_originals=False, export_texture_dir="", export_extras=False)
    pack("%s/%s.gltf" % (TMP, ob.name), "%s/%s.glb" % (OUT, ob.name)); names.append(ob.name)


# ---------------------------------------------------------------- scenes
def t3d(M):
    G = UP_Y @ (R @ M @ Ri) @ UP_Y.inverted()
    return "Transform3D(%s)" % ", ".join("%.6g" % (round(v, 6) + 0.0) for v in [G[r][c] for r in range(3) for c in range(3)] + [G[r][3] for r in range(3)])


open(OUT + "/train_aura.gdshader", "w").write('''shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The spirit aura under the train. It only adds light, so it never darkens the ground.

uniform sampler2D aura_texture : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
// A higher value makes the glow brighter. 0 turns it off.
uniform float strength : hint_range(0.0, 4.0) = 1.0;
// Texture lengths per second. One length is 16.8 m. A higher value streams back faster.
uniform float stream_speed = 0.06;

void fragment() {
	vec4 aura = texture(aura_texture, UV + vec2(TIME * stream_speed, 0.0));
	ALBEDO = aura.rgb * aura.a * strength;
}
''')
used = []
def pid(n):
    if n not in used: used.append(n)
    return "%d_%s" % (used.index(n) + 10, n)
body = ['[node name="NightTrain" type="Node3D"]\n']; edits = []; count = {}
for i in range(5):
    car = "Car%d" % (i + 1); C = Matrix.Translation((-i * SEG, 0, 0)); body.append('[node name="%s" type="Node3D" parent="."]\ntransform = %s\n' % (car, t3d(C)))
    for n, M in parts:
        x = M.translation.x
        k = round((-x - SEG / 2) / SEG) if n == "SM_Train_Gangway" else round(-x / SEG)
        if k != i: continue
        count[(i, n)] = c = count.get((i, n), 0) + 1; nm = n.replace("SM_", "") + ("" if c == 1 else str(c))
        body.append('[node name="%s" parent="%s" instance=ExtResource("%s")]\ntransform = %s\n' % (nm, car, pid(n), t3d(C.inverted() @ M)))
        if "Aura" in n:
            body.append('[node name="%s" parent="%s/%s" index="0"]\ncast_shadow = 0\nlod_bias = 128.0\nsurface_material_override/0 = SubResource("aura")\n' % (n, car, nm)); edits.append("%s/%s" % (car, nm))
head = ['[gd_scene format=3]\n', '[ext_resource type="Shader" path="train_aura.gdshader" id="1_shader"]', '[ext_resource type="Texture2D" path="../Textures/T_Train_Aura.png" id="2_aura"]']
head += ['[ext_resource type="PackedScene" path="%s.glb" id="%s"]' % (n, pid(n)) for n in list(used)]
sub = ['\n[sub_resource type="ShaderMaterial" id="aura"]\nshader = ExtResource("1_shader")\nshader_parameter/aura_texture = ExtResource("2_aura")\nshader_parameter/strength = 1.0\nshader_parameter/stream_speed = 0.06\n']
open(OUT + "/night_train.tscn", "w").write("\n".join(head + sub + body + ['[editable path="%s"]' % e for e in edits]) + "\n")

cam = camera((36.026, -29.783, 20.465), (36.026 - .71303 * 40, -29.783 + .59657 * 40, 20.465 - .36835 * 40), lens=41.52, res=(1792, 1008))
bpy.context.view_layer.update()
CM = UP_Y @ (R @ cam.matrix_world) @ Matrix.Identity(4)
fov = math.degrees(2 * math.atan(math.tan(cam.data.angle / 2) * 1008 / 1792))
ctr = "Transform3D(%s)" % ", ".join("%.6g" % v for v in [CM[r][c] for r in range(3) for c in range(3)] + [CM[r][3] for r in range(3)])
o = ['[gd_scene format=3]\n', '[ext_resource type="PackedScene" path="night_train.tscn" id="1"]', '[ext_resource type="PackedScene" path="SM_Track_Straight.glb" id="2"]\n', '[node name="TrainOnTrack" type="Node3D"]\n',
     '[node name="NightTrain" parent="." instance=ExtResource("1")]\n']
o += ['[node name="Track%d" parent="." instance=ExtResource("2")]\ntransform = %s\n' % (i, t3d(Matrix.Translation(((3 - i) * SEG, 0, 0)))) for i in range(9)]
o += ['[node name="ArtCamera" type="Camera3D" parent="."]\ntransform = %s\nfov = %.3f\nfar = 500.0\n' % (ctr, fov)]
open(OUT + "/train_on_track.tscn", "w").write("\n".join(o))
print("GODOT %d parts, %d placed, camera fov %.2f" % (len(names), len(parts), fov))
