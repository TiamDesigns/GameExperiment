"""Turn the parts into the delivered asset: one skinned mesh, one small palette texture, a skeleton, a .blend and a .glb."""
import json
import math
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, 'build')
from idle import FPS, FRAMES, idle
from paint import COLORS, shade
from pose import solve
from poses import FLIGHT, STRIKE, TAIL_SWUNG
from wyvern import JOINTS, SCALE, build

OUT = 'out'
NAME = 'SK_SkyWyvern'
GRID, CELL, STEPS = 16, 8, 8        # the palette: 16 x 16 swatches of 8 px, eight brightness steps per colour
LOW, HIGH = .74, 1.24
TAGS = list(COLORS)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('SkyWyvern')
scn.collection.children.link(col)
parts = build()


def palette():
    px = np.zeros((GRID * CELL, GRID * CELL, 4), np.float32)
    px[..., 3] = 1
    for t, tag in enumerate(TAGS):
        for s in range(STEPS):
            i = t * STEPS + s
            k = LOW + (HIGH - LOW) * s / (STEPS - 1)
            y, x = (i // GRID) * CELL, (i % GRID) * CELL
            c = np.minimum(1, np.array(COLORS[tag]) / 255 * k)
            px[y:y + CELL, x:x + CELL, :3] = c
    im = bpy.data.images.new('T_SkyWyvern_D', GRID * CELL, GRID * CELL)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = f'{OUT}/Textures/T_SkyWyvern_D.png'
    im.file_format = 'PNG'
    im.save()
    im.pack()
    return im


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
    if not p.name.startswith(('eye', 'pupil')):
        bmesh.ops.recalc_face_normals(bm, faces=[f for f, _ in fs])
        # recalc can settle inside out on open or odd pieces; the signed volume tells
        vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f, _ in fs)
        if vol < 0:
            bmesh.ops.reverse_faces(bm, faces=[f for f, _ in fs])
    elif sum(f.normal.x if not f.normal_update() else 0 for f, _ in fs) * (1 if p.name.endswith('.L') else -1) < 0:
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

D = palette()
mat = bpy.data.materials.new('M_SkyWyvern')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
n = nt.nodes.new('ShaderNodeTexImage')
n.image = D
n.interpolation = 'Closest'
nt.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = .9
bsdf.inputs['Specular IOR Level'].default_value = .15
mat.use_backface_culling = True
me.materials.append(mat)

# Skeleton
arm = bpy.data.armatures.new('SKEL_SkyWyvern')
rig = bpy.data.objects.new('SKEL_SkyWyvern', arm)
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


def pose_bones(G, H):
    """Put the rig in a pose given as world rotations and joint positions."""
    M = {b: Matrix.Translation(Vector(H[b]) * SCALE) @ Matrix(G[b].tolist()).to_4x4() @ Matrix.Translation(-Vector(JOINTS[b][0]) * SCALE) @ arm.bones[b].matrix_local for b in bones}
    for b in bones:
        pb, p = rig.pose.bones[b], JOINTS[b][2]
        pb.rotation_mode = 'QUATERNION'
        old = pb.rotation_quaternion.copy()
        pb.matrix_basis = arm.bones[b].convert_local_to_pose(M[b], arm.bones[b].matrix_local, invert=True, **(dict(parent_matrix=M[p], parent_matrix_local=arm.bones[p].matrix_local) if p else {}))
        if pb.rotation_quaternion.dot(old) < 0:
            pb.rotation_quaternion.negate()     # keep neighbouring keys on the short way round


def key(name, frames):
    """Store poses as an action. frames: [(frame, (G, H))]."""
    act = bpy.data.actions.new(name)
    rig.animation_data_create().action = act
    for f, (G, H) in frames:
        pose_bones(G, H)
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_quaternion', frame=f)
            pb.keyframe_insert('location', frame=f)
    act.use_fake_user = True
    return act


POSES = {'Pose_Stand': dict(aim={}), 'Pose_SheetFront': TAIL_SWUNG, 'Pose_Flight': FLIGHT['pose'], 'Pose_Strike': STRIKE}
if __name__ == '__main__':
    scn.render.fps = FPS
    scn.frame_start, scn.frame_end = 0, FRAMES
    key('Idle-loop', [(f, idle(f / FRAMES)) for f in range(0, FRAMES + 1, 2)])      # Godot loops a clip whose name ends in -loop
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Godot/{NAME}.glb', export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=2,
                              export_rest_position_armature=True, export_yup=True, export_skins=True)
    for n, p in POSES.items():
        key(n, [(1, solve(**p))])
    rig.animation_data.action = bpy.data.actions['Idle-loop']
    ob['source'] = 'High fantasy monster roster, 04 Sky-Crested Wyvern, three views'
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(f'//{OUT}/SK_SkyWyvern_master.blend') if bpy.data.filepath else __import__('os').path.abspath(f'{OUT}/SK_SkyWyvern_master.blend'), compress=True)
    print('tris', len(me.polygons), 'verts', len(me.vertices), 'bones', len(arm.bones), 'size', [round(x, 3) for x in ob.dimensions])
