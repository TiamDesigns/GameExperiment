"""Numbers for the idle loop, from the keyed .blend: loop seam, planted feet, lowest point, biggest jump between frames."""
import sys
import bpy
import numpy as np
sys.path.insert(0, 'build')
bpy.ops.wm.open_mainfile(filepath='out/SK_SandWyrm_master.blend')
scn, ob, rig = bpy.context.scene, bpy.data.objects['SK_SandWyrm'], bpy.data.objects['SKEL_SandWyrm']
rig.animation_data.action = bpy.data.actions['Idle-loop']
if not rig.animation_data.action_slot: rig.animation_data.action_slot = bpy.data.actions['Idle-loop'].slots[0]
V = []
for f in range(241):
    scn.frame_set(f)
    m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); V.append(a.reshape(-1, 3).copy())
V = np.array(V)
g = {v.name: v.index for v in ob.vertex_groups}
own = lambda p: np.array([any(x.weight > .99 and ob.vertex_groups[x.group].name.startswith(p) for x in v.groups) for v in ob.data.vertices])
foot = own(('hand', 'foot'))
print('seam mm', round(np.abs(V[0] - V[-1]).max() * 1000, 3))
print('feet drift mm', round(np.linalg.norm(V[:, foot] - V[0][foot], axis=2).max() * 1000, 3))
print('lowest cm', round(V[..., 2].min() * 100, 2), 'at frame', int(V[..., 2].min(1).argmin()))
d = np.linalg.norm(np.diff(V, axis=0), axis=2)
print('fastest cm per frame', round(d.max() * 100, 2), 'at frame', int(d.max(1).argmax()) , '| seam step', round(np.linalg.norm(V[-1] - V[-2], axis=1).max() * 100, 2), 'next', round(d[0].max() * 100, 2))
for n in ('head', 'tail_7', 'breath'):
    k = np.array([any(ob.vertex_groups[x.group].name == n and x.weight > .5 for x in v.groups) for v in ob.data.vertices])
    print(n, 'travel cm', np.round(np.ptp(V[:, k].mean(1), axis=0) * 100, 1))
