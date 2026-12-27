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
from pose import ABOVE, STALK, SWIPE, apply, solve
from strider import JOINTS, SCALE, build

OUT = 'out'
NAME = 'SK_BrambleStrider'
GRID, CELL, STEPS = 16, 8, 8        # the palette: 16 x 16 swatches of 8 px, eight brightness steps per colour
LOW, HIGH = .74, 1.24
TAGS = list(COLORS)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('BrambleStrider')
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
            c = np.minimum(1, np.array(COLORS[tag]) / 255 * (k if True else 1))
            px[y:y + CELL, x:x + CELL, :3] = c
    out = []
    for n, a in (('T_BrambleStrider_D', px),):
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
    if True:
        bmesh.ops.recalc_face_normals(bm, faces=[f for f, _ in fs])
        # recalc can settle inside out on open or odd pieces; the signed volume tells
        vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f, _ in fs)
        if vol < 0:
            bmesh.ops.reverse_faces(bm, faces=[f for f, _ in fs])
    for f, t in fs:
        f.normal_update()
        u, v = swatch(t, np.array(f.calc_center_median()) / SCALE, np.array(f.normal))
        for l, (dx, dy) in zip(f.loops, ((-.012, -.012), (.012, -.012), (0, .012))):
            l[uv].uv = (u + dx, v + dy)
        f.smooth = False
bmesh.ops.delete(bm, geom=[x for x in bm.faces if x.calc_area() < 1e-8], context='FACES_ONLY')      # slivers the outline polish flattened
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
me = bpy.data.meshes.new(NAME)
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new(NAME, me)
col.objects.link(ob)
for b in bones:
    ob.vertex_groups.new(name=b)

D, = palette()
mat = bpy.data.materials.new('M_BrambleStrider')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
for im, sock in ((D, 'Base Color'),):
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = im
    n.interpolation = 'Closest'
    nt.links.new(n.outputs['Color'], bsdf.inputs[sock])
bsdf.inputs['Roughness'].default_value = .9
bsdf.inputs['Specular IOR Level'].default_value = .15
mat.use_backface_culling = True
me.materials.append(mat)

# Skeleton
arm = bpy.data.armatures.new('SKEL_BrambleStrider')
rig = bpy.data.objects.new('SKEL_BrambleStrider', arm)
col.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for b, (h, t, p) in JOINTS.items():
    e = arm.edit_bones.new(b)
    e.head, e.tail = Vector(h) * SCALE, Vector(t) * SCALE
for b, (_, _, p) in JOINTS.items():     # some parents are listed after their children
    if p:
        arm.edit_bones[b].parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent = rig
ob.modifiers.new('Armature', 'ARMATURE').object = rig


def key(name, aim, roll=None):
    """Store a pose as a one-frame action."""
    G, H = solve(aim, roll)
    floor = min(p.v[:, 2].min() for p in apply(parts, G, H)) if aim else 0      # stand on the ground
    H = {b: h - np.array([0, 0, floor]) for b, h in H.items()}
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


POSES = {
    'Pose_Stand': dict(aim={}),
    'Pose_Stalk': STALK,
    'Pose_SheetAbove': dict(aim=ABOVE['aim'], roll=ABOVE['roll']),
    'Pose_Swipe': SWIPE}


def animate(name, base):
    """Write a looping action from idle.py. Every frame is keyed, so planted feet stay put; the last key repeats the first."""
    from idle import FPS, SECONDS, frames
    act = bpy.data.actions.new(name)
    rig.animation_data_create().action = act
    scn.render.fps = FPS
    rest = {b: np.array(arm.bones[b].matrix_local) for b in bones}
    last = {}
    for f_, G, H in frames(base, parts):
        M = {}
        for b in bones:
            T, B = np.eye(4), np.eye(4)
            T[:3, :3], T[:3, 3] = G[b], H[b] * SCALE
            B[:3, 3] = -np.array(JOINTS[b][0]) * SCALE
            M[b] = T @ B @ rest[b]
        for b in bones:
            p = JOINTS[b][2]
            local = np.linalg.inv(rest[p]) @ rest[b] if p else rest[b]
            L = Matrix((np.linalg.inv(local) @ (np.linalg.inv(M[p]) if p else np.eye(4)) @ M[b]).tolist())
            pb = rig.pose.bones[b]
            pb.rotation_mode = 'QUATERNION'
            q = L.to_quaternion()
            if b in last and q.dot(last[b]) < 0:
                q.negate()
            last[b] = pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f_)
            if b in ('root', 'hips'):
                pb.location = L.to_translation()
                pb.keyframe_insert('location', frame=f_)
    act.use_fake_user = True
    act.use_cyclic = True
    scn.frame_start, scn.frame_end = 0, FPS * SECONDS


if __name__ == '__main__':
    animate('Idle-loop', {})
    animate('IdleStalk-loop', STALK)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Godot/{NAME}.glb', export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_optimize_animation_size=False, export_force_sampling=True, export_yup=True, export_skins=True, export_materials='EXPORT')
    for n, p in POSES.items():
        key(n, **p)
    rig.animation_data.action = bpy.data.actions['Idle-loop']
    ob['source'] = 'High fantasy monster roster sheet, panel 03, three views'
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(f'//{OUT}/SK_BrambleStrider_master.blend') if bpy.data.filepath else __import__('os').path.abspath(f'{OUT}/SK_BrambleStrider_master.blend'), compress=True)
    print('tris', len(me.polygons), 'verts', len(me.vertices), 'bones', len(arm.bones), 'size', [round(x, 3) for x in ob.dimensions])
