"""Turn the parts into the delivered asset: one skinned mesh, one small palette texture, a skeleton, a .blend and a .glb."""
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, 'build')
from paint import COLORS, shade
import idle
from pose import DIR0, NAMES, load, solve
from wyrm import CHAIN, JOINTS, SCALE, build

OUT, NAME = 'out', 'SK_SandWyrm'
UP = np.array([0, 0, 2.0])          # the drawn claws end 2 u below the measured ground row; put them on z = 0
GRID, CELL, STEPS = 16, 8, 8        # the palette: 16 x 16 swatches of 8 px, eight brightness steps per colour
LOW, HIGH = .78, 1.20
TAGS = list(COLORS)


def palette():
    px = np.zeros((GRID * CELL, GRID * CELL, 4), np.float32)
    em = px.copy()
    px[..., 3] = em[..., 3] = 1
    for t, tag in enumerate(TAGS):
        for s in range(STEPS):
            y, x = ((t * STEPS + s) // GRID) * CELL, ((t * STEPS + s) % GRID) * CELL
            k = 1 if tag == 'eye' else LOW + (HIGH - LOW) * s / (STEPS - 1)
            px[y:y + CELL, x:x + CELL, :3] = np.minimum(1, np.array(COLORS[tag]) / 255 * k)
            if tag == 'eye':
                em[y:y + CELL, x:x + CELL, :3] = np.array(COLORS[tag]) / 255
    out = []
    for n, a in (('T_SandWyrm_D', px), ('T_SandWyrm_E', em)):
        im = bpy.data.images.new(n, GRID * CELL, GRID * CELL)
        im.pixels.foreach_set(a.ravel())
        im.filepath_raw = f'{OUT}/Textures/{n}.png'
        im.file_format = 'PNG'
        im.save()
        im.pack()
        out.append(im)
    return out


def swatch(tag, centre, normal):
    k = shade(tag, centre, normal)[0] / COLORS[tag][0]
    i = TAGS.index(tag) * STEPS + int(np.clip(round((k - LOW) / (HIGH - LOW) * (STEPS - 1)), 0, STEPS - 1))
    return ((i % GRID) + .5) / GRID, ((i // GRID) + .5) / GRID


def mesh(parts, col):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    dl = bm.verts.layers.deform.verify()
    for p in parts:
        vol = sum(np.dot(p.v[f[0]], np.cross(p.v[f[i]], p.v[f[i + 1]])) for f in p.f for i in range(1, len(f) - 1))
        vs = [bm.verts.new((v + UP) * SCALE) for v in p.v]
        for v, w in zip(vs, p.w):
            tot = sum(w.values())
            for b, x in w.items():
                v[dl][NAMES.index(b)] = x / tot
        for f, t in zip(p.f, p.tag):
            f = f if vol > 0 else f[::-1]
            c, n = p.v[list(f)].mean(0), np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]])
            u, v = swatch(t, c, n / (np.linalg.norm(n) + 1e-9))
            q = bm.faces.new([vs[i] for i in f])
            for l, (dx, dy) in zip(q.loops, ((-.01, -.01), (.01, -.01), (.01, .01), (-.01, .01))):
                l[uv].uv = (u + dx, v + dy)
            q.smooth = False
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    me = bpy.data.meshes.new(NAME)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(NAME, me)
    col.objects.link(ob)
    for b in NAMES:
        ob.vertex_groups.new(name=b)
    D, E = palette()
    mat = bpy.data.materials.new('M_SandWyrm')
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
    return ob


def skeleton(ob, col):
    arm = bpy.data.armatures.new('SKEL_SandWyrm')
    rig = bpy.data.objects.new('SKEL_SandWyrm', arm)
    col.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for b, (h, t, p) in JOINTS.items():
        e = arm.edit_bones.new(b)
        e.head, e.tail = Vector((np.array(h) + (UP if b != 'root' else 0)) * SCALE), Vector((np.array(t) + UP) * SCALE)
        if p:
            e.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent = rig
    ob.modifiers.new('Armature', 'ARMATURE').object = rig
    return rig


def key(rig, name, pose):
    """Store a pose as a one-frame action."""
    G, H = solve(pose)
    act = bpy.data.actions.new(name)
    rig.animation_data_create().action = act
    for i, b in enumerate(NAMES):       # parents come first in JOINTS
        off = UP if b != 'root' else np.zeros(3)
        M = Matrix.Translation(Vector((H[i] + off) * SCALE)) @ Matrix(G[i].tolist()).to_4x4() @ Matrix.Translation(-rig.data.bones[b].head_local)
        rig.pose.bones[b].matrix = M @ rig.data.bones[b].matrix_local
        bpy.context.view_layer.update()
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.keyframe_insert('rotation_quaternion', frame=1)
        pb.keyframe_insert('location', frame=1)
        pb.keyframe_insert('scale', frame=1)
    act.use_fake_user = True


def idle_action(rig):
    """Key the idle loop. Local matrices are worked out here, so Blender doesn't have to update once per bone."""
    act = bpy.data.actions.new('Idle-loop')       # Godot sets an animation whose name ends in -loop to repeat
    rig.animation_data_create().action = act
    rest = {b: rig.data.bones[b].matrix_local.copy() for b in NAMES}
    last = {}
    for f, t in idle.times():
        G, H, S = idle.frame(t)
        world = {}
        for i, b in enumerate(NAMES):
            off = UP if b != 'root' else np.zeros(3)
            world[b] = Matrix.Translation(Vector((H[i] + off) * SCALE)) @ Matrix(G[i].tolist()).to_4x4() @ Matrix.Translation(-rig.data.bones[b].head_local) @ rest[b]
            p = JOINTS[b][2]
            local = (rest[p].inverted() @ rest[b]).inverted() @ world[p].inverted() @ world[b] if p else rest[b].inverted() @ world[b]
            pb, q = rig.pose.bones[b], local.to_quaternion()
            if b in last and q.dot(last[b]) < 0:
                q.negate()
            last[b] = q
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion, pb.location, pb.scale = q, local.to_translation(), S[i]
            pb.keyframe_insert('rotation_quaternion', frame=f)
            pb.keyframe_insert('location', frame=f)
            if b == 'breath':
                pb.keyframe_insert('scale', frame=f)
    act.use_fake_user = True
    scn = bpy.context.scene
    scn.render.fps, scn.frame_start, scn.frame_end = idle.FPS, 0, idle.SECONDS * idle.FPS
    return act


def straight():
    """Body in one line seen from above: a symmetrical starting point for animation."""
    P = {}
    for n, *_ in CHAIN:
        d = DIR0[NAMES.index(n)]
        want = np.pi / 2 if n.startswith('tail') else -np.pi / 2
        P[n] = [(np.degrees(want - np.arctan2(d[1], d[0])) + 180) % 360 - 180, 0]
    return P


STRIKE = {'neck_1': [0, -12], 'neck_2': [6, -30], 'neck_3': [8, -62], 'neck_4': [6, -72], 'head': [4, 52], 'jaw': [0, -30],
          'tail_3': [-14, 12], 'tail_4': [-18, 30], 'tail_5': [-10, 38], 'tail_6': [20, 30], 'tail_7': [45, 20]}

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    col = bpy.data.collections.new('SandWyrm')
    bpy.context.scene.collection.children.link(col)
    ob = mesh(build(), col)
    rig = skeleton(ob, col)
    idle_action(rig)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Godot/{NAME}.glb', export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                              export_frame_step=idle.STEP, export_optimize_animation_size=True, export_yup=True, export_skins=True)
    for pb in rig.pose.bones:
        pb.scale = (1, 1, 1)
    A = load()
    for n, p in {'Pose_Rest': {}, 'Pose_Straight': straight(), 'Pose_Strike': STRIKE, 'Pose_SheetFront': A['front'], 'Pose_SheetSide': A['side'], 'Pose_SheetTop': A['top']}.items():
        key(rig, n, p)
    rig.animation_data.action = bpy.data.actions['Idle-loop']
    ob['source'] = 'High fantasy monster roster sheet, monster 01, serpentine sand-wyrm'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{OUT}/SK_SandWyrm_master.blend'), compress=True)
    ed = {}
    for p in ob.data.polygons:
        for e in p.edge_keys:
            ed[e] = ed.get(e, 0) + 1
    print('tris', len(ob.data.polygons), 'verts', len(ob.data.vertices), 'bones', len(rig.data.bones), 'size', [round(x, 3) for x in ob.dimensions],
          'lowest', round(min(v.co.z for v in ob.data.vertices), 3), 'open edges', sum(k != 2 for k in ed.values()), 'flat', sum(p.area < 1e-7 for p in ob.data.polygons))
