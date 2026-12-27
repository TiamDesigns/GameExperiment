"""Turn the parts into the delivered asset: one skinned mesh, one small palette texture, a solid and a see-through material, a skeleton, a .blend and a .glb."""
import json
import math
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, 'build')
from paint import COLORS, GLOW, SMOKE_ALPHA, shade
from idle import FPS, SECONDS, idle
from pose import ORDER, load, solve
from score import is_smoke
from wraith import JOINTS, SCALE, build

OUT = 'out'
NAME = 'SK_Abomination'
GRID, CELL, STEPS = 16, 8, 8        # the palette: 16 x 16 swatches of 8 px, eight brightness steps per colour
LOW, HIGH = .74, 1.24
TAGS = list(COLORS)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('Abomination')
scn.collection.children.link(col)
parts = build()


def palette():
    px = np.zeros((GRID * CELL, GRID * CELL, 4), np.float32)
    em = px.copy()
    px[..., 3] = em[..., 3] = 1
    for t, tag in enumerate(TAGS):
        for s in range(STEPS):
            i = t * STEPS + s
            k = LOW + (HIGH - LOW) * s / (STEPS - 1)
            y, x = (i // GRID) * CELL, (i % GRID) * CELL
            c = np.minimum(1, np.array(COLORS[tag]) / 255 * (1 if tag in ('eye', 'glow', 'glow_rim', 'glow_dim') else k))
            px[y:y + CELL, x:x + CELL, :3] = c * (.25 if tag in ('eye', 'glow', 'glow_rim', 'glow_dim') else 1)     # glowing parts keep their hue in bright light
            em[y:y + CELL, x:x + CELL, :3] = c * GLOW.get(tag, 0)
    out = []
    for n, a in (('T_Abomination_D', px), ('T_Abomination_E', em)):
        im = bpy.data.images.new(n, GRID * CELL, GRID * CELL)
        im.pixels.foreach_set(a.ravel())
        im.filepath_raw = f'{OUT}/Textures/{n}.png'
        im.file_format = 'PNG'
        im.save()
        im.pack()
        out.append(im)
    return out


def swatch(tag, centre, normal):
    base = COLORS[tag]
    k = shade(tag, centre, normal)[0] / base[0]
    s = int(np.clip(round((k - LOW) / (HIGH - LOW) * (STEPS - 1)), 0, STEPS - 1))
    i = TAGS.index(tag) * STEPS + s
    return ((i % GRID) + .5) / GRID, ((i // GRID) + .5) / GRID


# Thin patches with no inside: their front is already set
FLAT = ('eye', 'glow', 'slit', 'rib_light', 'swirl', 'back_glow', 'belly_glow', 'nose')

# Mesh
bm = bmesh.new()
uv = bm.loops.layers.uv.new('UVMap')
dl = bm.verts.layers.deform.verify()
bones = list(JOINTS)
for p in parts:
    vs = [bm.verts.new(v * SCALE) for v in p.v]
    for v, w in zip(vs, p.w):
        tot = sum(w.values())
        for b, x in w.items():
            v[dl][bones.index(b)] = x / tot
    fs = []
    for f, t in zip(p.f, p.tag):
        fs.append((bm.faces.new([vs[i] for i in f]), t))
    if not p.name.startswith(FLAT):
        bmesh.ops.recalc_face_normals(bm, faces=[f for f, _ in fs])
        # recalc can settle inside out on open or odd pieces; the signed volume tells
        vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f, _ in fs)
        if vol < 0:
            bmesh.ops.reverse_faces(bm, faces=[f for f, _ in fs])
    elif p.name.startswith(('eye', 'glow', 'nose')) and sum(f.normal.y if not f.normal_update() else 0 for f, _ in fs) > 0:
        bmesh.ops.reverse_faces(bm, faces=[f for f, _ in fs])
    for f, t in fs:
        f.normal_update()
        u, v = swatch(t, np.array(f.calc_center_median()) / SCALE, np.array(f.normal))
        for l, (dx, dy) in zip(f.loops, ((-.012, -.012), (.012, -.012), (0, .012))):
            l[uv].uv = (u + dx, v + dy)
        f.smooth = False
        f.material_index = int(is_smoke(p))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
me = bpy.data.meshes.new(NAME)
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new(NAME, me)
col.objects.link(ob)
for b in bones:
    ob.vertex_groups.new(name=b)

D, E = palette()
for name in ('M_Abomination', 'M_Abomination_Smoke'):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    for im, sock in ((D, 'Base Color'), (E, 'Emission Color')):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = im
        n.interpolation = 'Closest'
        nt.links.new(n.outputs['Color'], bsdf.inputs[sock])
    bsdf.inputs['Emission Strength'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = .9
    bsdf.inputs['Specular IOR Level'].default_value = .15
    mat.use_backface_culling = True
    if name.endswith('Smoke'):
        bsdf.inputs['Alpha'].default_value = SMOKE_ALPHA
        mat.surface_render_method = 'BLENDED'
    me.materials.append(mat)

# Skeleton
arm = bpy.data.armatures.new('SKEL_Abomination')
rig = bpy.data.objects.new('SKEL_Abomination', arm)
col.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for b, (h, t, p) in JOINTS.items():
    e = arm.edit_bones.new(b)
    e.head, e.tail = Vector(h) * SCALE, Vector(t) * SCALE
    if p:
        e.parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent = rig
ob.modifiers.new('Armature', 'ARMATURE').object = rig


def key(name, pose):
    """Store a pose as a one-frame action."""
    G, H = solve(pose)
    act = bpy.data.actions.new(name)
    rig.animation_data_create().action = act
    for b in sorted(bones, key=lambda b: len(rig.pose.bones[b].parent_recursive)):
        rest = arm.bones[b].matrix_local
        M = Matrix(G[b].tolist()).to_4x4()
        T = Matrix.Translation(Vector(H[b]) * SCALE)
        rig.pose.bones[b].matrix = T @ M @ Matrix.Translation(-Vector(JOINTS[b][0]) * SCALE) @ rest
        bpy.context.view_layer.update()
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.keyframe_insert('rotation_quaternion', frame=1)
        pb.keyframe_insert('location', frame=1)
    act.use_fake_user = True


def animate(name, pose, seconds):
    """Bake a looping movement, one key per frame. The last frame equals the first."""
    scn.render.fps = FPS
    act = bpy.data.actions.new(name)
    rig.animation_data_create().action = act
    rest = {b: arm.bones[b].matrix_local.copy() for b in ORDER}
    last = {}
    n = seconds * FPS
    for fr in range(n + 1):
        G, H = solve(pose((fr % n) / n))
        P = {}
        for b in ORDER:
            P[b] = Matrix.Translation(Vector(H[b]) * SCALE) @ Matrix(G[b].tolist()).to_4x4() @ Matrix.Translation(-Vector(JOINTS[b][0]) * SCALE) @ rest[b]
            p = JOINTS[b][2]
            local = (rest[p].inverted() @ rest[b]).inverted() @ (P[p].inverted() @ P[b]) if p else rest[b].inverted() @ P[b]
            pb = rig.pose.bones[b]
            pb.rotation_mode = 'QUATERNION'
            q = local.to_quaternion()
            if b in last:
                q.make_compatible(last[b])
            last[b] = pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=fr)
            if not p:
                pb.location = local.to_translation()
                pb.keyframe_insert('location', frame=fr)
    act.use_fake_user = True
    act.use_cyclic = True
    act.use_frame_range = True
    act.frame_start, act.frame_end = 0, n
    scn.frame_start, scn.frame_end = 0, n - 1


SHEET = load()
POSES = {
    'Pose_Rest': {},
    'Pose_Glide': SHEET['glide'],           # side view
    'Pose_Hover': SHEET['hover'],           # front and back views
    'Pose_SheetAbove': SHEET['above'],      # top and bottom views
    # A lunge with the jaw wide open: checks that shoulders, elbows, neck and jaw bend without tearing
    'Pose_Lunge': {'move': (0, -30, 25), 'chest': (-14, 0, 0), 'neck': (-8, 0, 0), 'head': (10, 0, 0), 'jaw': (14, 0, 0), 'upper_arm.L': (-72, 0, 18), 'forearm.L': (30, 0, 0), 'hand.L': (-22, 0, 0),
                   'upper_arm.R': (22, 0, 10), 'forearm.R': (-10, 0, 0), 'tail_1': (8, 0, 0), 'tail_2': (12, 0, 0), 'tail_3': (10, 0, 12), 'long_1': (8, 0, 14), 'long_2': (-10, 0, -18)}}
if __name__ == '__main__':
    animate('Idle-loop', idle, SECONDS)       # Godot loops any animation whose name ends in -loop
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Godot/{NAME}.glb', export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=True, export_yup=True, export_skins=True)
    for n, p in POSES.items():
        key(n, p)
    rig.animation_data.action = bpy.data.actions['Pose_Rest']
    ob['source'] = 'Ghostly abomination reference sheet, five views'
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(f'//{OUT}/SK_Abomination_master.blend') if bpy.data.filepath else __import__('os').path.abspath(f'{OUT}/SK_Abomination_master.blend'), compress=True)
    print('tris', len(me.polygons), 'verts', len(me.vertices), 'bones', len(arm.bones), 'size', [round(x, 3) for x in ob.dimensions])
