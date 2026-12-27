"""Turn the parts into the delivered asset: one skinned mesh, one small palette texture, a skeleton, a .blend and a .glb."""
import json
import math
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, 'build')
from paint import COLORS, shade
import idle
from pose import ABOVE, TAIL_DOWN, solve
from wolf import JOINTS, SCALE, build

OUT = 'out'
NAME = 'SK_DireWolf'
GRID, CELL, STEPS = 16, 8, 8        # the palette: 16 x 16 swatches of 8 px, eight brightness steps per colour
LOW, HIGH = .74, 1.24
TAGS = list(COLORS)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('DireWolf')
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
            c = np.minimum(1, np.array(COLORS[tag]) / 255 * (k if tag != 'eye' else 1))
            px[y:y + CELL, x:x + CELL, :3] = c
            if tag == 'eye':
                em[y:y + CELL, x:x + CELL, :3] = c
    out = []
    for n, a in (('T_DireWolf_D', px), ('T_DireWolf_E', em)):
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
    if not p.name.startswith('eye'):
        bmesh.ops.recalc_face_normals(bm, faces=[f for f, _ in fs])
        # recalc can settle inside out on open or odd pieces; the signed volume tells
        vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f, _ in fs)
        if vol < 0:
            bmesh.ops.reverse_faces(bm, faces=[f for f, _ in fs])
    elif sum(f.normal.y if not f.normal_update() else 0 for f, _ in fs) > 0:
        bmesh.ops.reverse_faces(bm, faces=[f for f, _ in fs])
    for f, t in fs:
        f.normal_update()
        u, v = swatch(t, np.array(f.calc_center_median()) / SCALE, np.array(f.normal))
        for l, (dx, dy) in zip(f.loops, ((-.012, -.012), (.012, -.012), (0, .012))):
            l[uv].uv = (u + dx, v + dy)
        f.smooth = False
# Outline corrections can squeeze a face flat; a face with no area has no direction to be lit from
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-5)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
me = bpy.data.meshes.new(NAME)
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new(NAME, me)
col.objects.link(ob)
for b in bones:
    ob.vertex_groups.new(name=b)

D, E = palette()
mat = bpy.data.materials.new('M_DireWolf')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
for im, sock in ((D, 'Base Color'), (E, 'Emission Color')):
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = im
    n.interpolation = 'Closest'
    nt.links.new(n.outputs['Color'], bsdf.inputs[sock])
bsdf.inputs['Emission Strength'].default_value = .6
bsdf.inputs['Roughness'].default_value = .9
bsdf.inputs['Specular IOR Level'].default_value = .15
mat.use_backface_culling = True
me.materials.append(mat)

# Skeleton
arm = bpy.data.armatures.new('SKEL_DireWolf')
rig = bpy.data.objects.new('SKEL_DireWolf', arm)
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


def key(name, aim, roll=None):
    """Store a pose as a one-frame action."""
    G, H = solve(aim, roll)
    act = bpy.data.actions.new(name)
    rig.animation_data_create().action = act
    for b in bones:         # parents come before children in JOINTS except mirrored ones, so go by depth
        pass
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


def key_idle():
    """Bake the idle, one key every second frame. Godot loops an animation whose name ends in -loop."""
    act = bpy.data.actions.new('Idle-loop')
    rig.animation_data_create().action = act
    scn.render.fps, scn.frame_start, scn.frame_end = idle.FPS, 0, idle.FRAMES
    rest = {b: arm.bones[b].matrix_local for b in bones}
    old = {}
    for f in range(0, idle.FRAMES + 1, 2):
        G, H = idle.pose(f / idle.FRAMES)
        W = {b: Matrix.Translation(Vector(H[b]) * SCALE) @ Matrix(G[b].tolist()).to_4x4() @ Matrix.Translation(-Vector(JOINTS[b][0]) * SCALE) @ rest[b] for b in bones}
        for b in bones:
            p, pb = JOINTS[b][2], rig.pose.bones[b]
            local = (rest[p].inverted() @ rest[b]).inverted() @ W[p].inverted() @ W[b] if p else rest[b].inverted() @ W[b]
            loc, q, _ = local.decompose()
            if b in old and old[b].dot(q) < 0:
                q.negate()
            old[b] = q
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion, pb.location = q, loc
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if loc.length > 1e-6 or b == 'hips':
                pb.keyframe_insert('location', frame=f)
    act.use_fake_user = True
    act.frame_range = (0, idle.FRAMES)
    act.use_cyclic = True


POSES = {
    'Pose_Stand': dict(aim={}),
    'Pose_TailDown': TAIL_DOWN,
    'Pose_SheetAbove': ABOVE,
    # A swipe with the jaw open: checks that shoulder, elbow, neck and jaw bend without tearing
    'Pose_Swipe': dict(aim={'spine': (0, -48, 72), 'chest': (-5, -70, 75), 'neck': (0, -90, 25), 'head': (0, -100, -22), 'jaw': (0, -58, -62), 'upper_arm.L': (70, -40, 45), 'forearm.L': (10, -60, 75), 'hand.L': (0, -60, 25),
                            'upper_arm.R': (-55, 30, -80), 'forearm.R': (-5, -80, -60), 'tail_1': (0, 1, -.1), 'tail_2': (0, 1, .1), 'tail_3': (0, 1, .3), 'tail_4': (0, 1, .4)})}
if __name__ == '__main__':
    key_idle()
    scn.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Godot/{NAME}.glb', export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_yup=True, export_skins=True)
    for n, p in POSES.items():
        key(n, **p)
    rig.animation_data.action = bpy.data.actions['Pose_Stand']
    ob['source'] = 'Humanoid dire wolf reference sheet, five views'
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(f'//{OUT}/SK_DireWolf_master.blend') if bpy.data.filepath else __import__('os').path.abspath(f'{OUT}/SK_DireWolf_master.blend'), compress=True)
    print('tris', len(me.polygons), 'verts', len(me.vertices), 'bones', len(arm.bones), 'size', [round(x, 3) for x in ob.dimensions])
