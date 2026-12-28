"""Second opinion on the delivered files: outlines taken from Blender's own renders of the .blend, a mesh check, and the .glb read back."""
import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from PIL import Image

sys.path.insert(0, 'build')
from score import VIEWS, Z, compare, ref

bpy.ops.wm.open_mainfile(filepath='out/SK_SkyWyvern_master.blend')
scn = bpy.context.scene
ob, rig = bpy.data.objects['SK_SkyWyvern'], bpy.data.objects['SKEL_SkyWyvern']
scn.render.engine = 'BLENDER_WORKBENCH'
scn.render.film_transparent = True
K = 3.0 / 378
out = {}
for n, act, d in (('front', 'Pose_SheetFront', (0, -1, 0)), ('side', 'Pose_Stand', (1, 0, 0))):
    a = bpy.data.actions[act]
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    scn.frame_set(1)
    v = VIEWS[n]
    b = v['box']
    w, h = b[2] - b[0], b[3] - b[1]
    cx, cz = ((b[0] + b[2]) / 2 - v['axis']) * K, (v['ground'] - (b[1] + b[3]) / 2) * K
    cd = bpy.data.cameras.new(n)
    co = bpy.data.objects.new(n, cd)
    scn.collection.objects.link(co)
    cd.type, cd.ortho_scale = 'ORTHO', max(w, h) * K
    co.location = Vector((cx, 0, cz) if n == 'front' else (0, cx, cz)) + Vector(d) * 20
    co.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler()
    scn.camera = co
    scn.render.resolution_x, scn.render.resolution_y = w * Z, h * Z
    scn.render.filepath = f'/tmp/v_{n}.png'
    bpy.ops.render.render(write_still=True)
    out[n] = compare(ref(n), np.asarray(Image.open(f'/tmp/v_{n}.png'))[..., 3] > 127)
bm = bmesh.new()
bm.from_mesh(ob.data)
names = [g.name for g in ob.vertex_groups]
out['mesh'] = dict(triangles=len(bm.faces), open_edges=sum(len(e.link_faces) == 1 for e in bm.edges), edges_shared_by_3=sum(len(e.link_faces) > 2 for e in bm.edges),
                   zero_area=sum(f.calc_area() < 1e-8 for f in bm.faces), loose=sum(not v.link_faces for v in bm.verts), not_triangles=sum(len(f.verts) != 3 for f in bm.faces),
                   bad_weights=sum(abs(sum(g.weight for g in v.groups) - 1) > 1e-3 for v in ob.data.vertices), max_bones_per_vertex=max(len(v.groups) for v in ob.data.vertices))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='out/Godot/SK_SkyWyvern.glb')
m = next(o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.polygons) > 500)
r = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
out['glb'] = dict(triangles=len(m.data.polygons), bones=len(r.data.bones), size=[round(x, 3) for x in m.dimensions], bytes=os.path.getsize('out/Godot/SK_SkyWyvern.glb'))
json.dump(out, open('rev/verify.json', 'w'), indent=1)
for k, v in out.items():
    print('CHECK', k, v)
