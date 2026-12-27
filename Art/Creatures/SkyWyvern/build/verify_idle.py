"""Check the idle in the exported .glb: planted hands and feet, a clean loop, nothing under the ground and no jumps between frames."""
import json

import bpy
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 30
bpy.ops.import_scene.gltf(filepath='out/Godot/SK_SkyWyvern.glb')
scn = bpy.context.scene
ob = next(o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.polygons) > 500)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = rig.animation_data.action
a, b = (round(x) for x in act.frame_range)
names = [g.name for g in ob.vertex_groups]
W = np.zeros((len(ob.data.vertices), len(names)))
for v in ob.data.vertices:
    for g in v.groups:
        W[v.index, g.group] = g.weight
hold = {n: W[:, names.index(n)] > .99 for n in ('hand.L', 'hand.R', 'toes.L', 'toes.R')}
E = np.array([e.vertices[:] for e in ob.data.edges])
X = []
for f in range(a, b + 1):
    scn.frame_set(f)
    o = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
    X.append(v)
X = np.array(X)
bpy.context.scene.frame_set(a)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
r = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
L0 = np.linalg.norm(r[E[:, 0]] - r[E[:, 1]], axis=1)
L = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2)
move = np.linalg.norm(np.diff(X, axis=0), axis=2).max(1)
acc = np.linalg.norm(np.diff(np.concatenate([X[:-1], X[:3]]), 2, axis=0), axis=2).max(1)
out = dict(name=act.name, frames=[a, b], seconds=(b - a) / 30, slip_cm={n: round(float(np.linalg.norm(X[:, m] - r[m], axis=2).max() * 100), 3) for n, m in hold.items()},
           loop_gap_cm=round(float(np.linalg.norm(X[0] - X[-1], axis=1).max() * 100), 3), lowest_cm=round(float(X[..., 2].min() * 100), 2), lowest_at_rest_cm=round(float(r[:, 2].min() * 100), 2),
           fastest_cm_per_frame=round(float(move.max() * 100), 2), biggest_jerk_cm=round(float(acc.max() * 100), 2), jerk_at_loop_cm=round(float(acc[-2:].max() * 100), 2),
           most_stretched_edge_cm=round(float((L - L0).max() * 100), 2))
json.dump(out, open('rev/verify_idle.json', 'w'), indent=1)
print('IDLE', out)
