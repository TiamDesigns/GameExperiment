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
from pose import ABOVE, solve
from idle import FPS, LENGTH, frame_pose
from behemoth import JOINTS, SCALE, build

OUT = 'out'
NAME = 'SK_ShellBehemoth'
GRID, CELL, STEPS = 16, 8, 8        # the palette: 16 x 16 swatches of 8 px, eight brightness steps per colour
LOW, HIGH = .74, 1.24
TAGS = list(COLORS)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('ShellBehemoth')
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
    for n, a in (('T_ShellBehemoth_D', px), ('T_ShellBehemoth_E', em)):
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
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
me = bpy.data.meshes.new(NAME)
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new(NAME, me)
col.objects.link(ob)
for b in bones:
    ob.vertex_groups.new(name=b)

D, E = palette()
mat = bpy.data.materials.new('M_ShellBehemoth')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
for im, sock in ((D, 'Base Color'), (E, 'Emission Color')):
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = im
    n.interpolation = 'Closest'
    nt.links.new(n.outputs['Color'], bsdf.inputs[sock])
bsdf.inputs['Emission Strength'].default_value = .35
bsdf.inputs['Roughness'].default_value = .9
bsdf.inputs['Specular IOR Level'].default_value = .15
mat.use_backface_culling = True
me.materials.append(mat)

# Skeleton
arm = bpy.data.armatures.new('SKEL_ShellBehemoth')
rig = bpy.data.objects.new('SKEL_ShellBehemoth', arm)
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


POSES = {
    'Pose_Stand': dict(aim={}),
    'Pose_SheetAbove': ABOVE,
    # One claw raised and open, mouth open: checks that shoulder, claw, neck and jaw bend without tearing
    'Pose_Threat': dict(aim={'neck': (0, -50, 22), 'head': (0, -66, 14), 'jaw': (0, -44, -46), 'upper_arm.L': (52, -28, 34), 'claw.L': (6, -52, 74), 'finger.L': (10, -30, 72), 'thumb.L': (-48, -34, 44),
                             'claw.R': (-14, -84, -46), 'thigh_front.L': (22, -14, -40), 'shin_front.L': (6, -20, -40), 'tail': (30, 55, 8)}, roll={'claw.L': -25})}
def idle():
    """Store idle.py's loop, one key every second frame. Godot loops a clip whose name ends in -loop."""
    act = bpy.data.actions.new('Idle-loop')
    rig.animation_data_create().action = act
    n = round(LENGTH * FPS)
    last = {}
    for f in range(0, n + 1, 2):
        G, H = frame_pose(f / FPS)
        M = {b: Matrix.Translation(Vector(H[b]) * SCALE) @ Matrix(G[b].tolist()).to_4x4() @ Matrix.Translation(-Vector(JOINTS[b][0]) * SCALE) @ arm.bones[b].matrix_local for b in bones}
        for b in bones:
            pb, p = rig.pose.bones[b], JOINTS[b][2]
            rest = arm.bones[p].matrix_local.inverted() @ arm.bones[b].matrix_local if p else arm.bones[b].matrix_local
            L = rest.inverted() @ (M[p].inverted() @ M[b] if p else M[b])
            q = L.to_quaternion()
            if b in last and last[b].dot(q) < 0:
                q.negate()
            last[b] = q
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion, pb.location, pb.scale = q, L.to_translation(), (1, 1, 1)
            pb.keyframe_insert('rotation_quaternion', frame=f)
            pb.keyframe_insert('location', frame=f)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = 'LINEAR'
    act.use_fake_user = True
    scn.render.fps, scn.frame_start, scn.frame_end = FPS, 0, n


if __name__ == '__main__':
    idle()
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Godot/{NAME}.glb', export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=False, export_optimize_animation_size=True, export_yup=True, export_skins=True)
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    for n, p in POSES.items():
        key(n, **p)
    rig.animation_data.action = bpy.data.actions['Idle-loop']
    ob['source'] = 'Monster roster sheet, 02 Crustacean Shell-Behemoth, front, side and top views'
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(f'//{OUT}/SK_ShellBehemoth_master.blend') if bpy.data.filepath else __import__('os').path.abspath(f'{OUT}/SK_ShellBehemoth_master.blend'), compress=True)
    print('tris', len(me.polygons), 'verts', len(me.vertices), 'bones', len(arm.bones), 'size', [round(x, 3) for x in ob.dimensions])
