"""Second check: pose the finished .blend with Blender's own skeleton and score that mesh, instead of the build script's."""
import json
import sys

import bpy
import numpy as np

sys.path.insert(0, 'build')
import score as sc
from kit import Part
from pose import VIEW_POSE
from wraith import SCALE

bpy.ops.wm.open_mainfile(filepath='out/SK_Abomination_master.blend')
ob, rig = bpy.data.objects['SK_Abomination'], bpy.data.objects['SKEL_Abomination']
W = [sum(g.weight for g in v.groups) for v in ob.data.vertices]
print('vertices without full bone weight', sum(abs(w - 1) > 1e-3 for w in W), 'zero-area faces', sum(p.area < 1e-9 for p in ob.data.polygons))
ACT = dict(hover='Pose_Hover', glide='Pose_Glide', above='Pose_SheetAbove')
for n, p in VIEW_POSE.items():
    a = bpy.data.actions[ACT[p]]
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(1)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v = np.array([x.co for x in e.data.vertices]) / SCALE
    f = [tuple(q.vertices) for q in e.data.polygons if q.material_index == 0]
    print(n, sc.compare(sc.ref(n), sc.draw([Part('all', v, f, [''] * len(f), [{}] * len(v))], n))['iou'])
