"""Second opinion on the scores: Blender draws the delivered .blend in each pose, and that picture is compared with the sheet."""
import json
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, 'build')
import render as r      # opens the .blend
from score import compare, ref
import bpy
s = bpy.context.scene
s.render.engine = 'BLENDER_WORKBENCH'
s.display.shading.light = 'FLAT'
s.display.shading.color_type = 'SINGLE'
s.display.shading.single_color = (0, 0, 0)
s.display.shading.background_type = 'WORLD'
s.render.film_transparent = True
r.hull.hide_render = True
for n, view, act in (('side', 'side', 'Pose_Rest'), ('front', 'front', 'Pose_Rest'), ('side re-posed', 'side', 'Pose_SheetSide'), ('front re-posed', 'front', 'Pose_SheetFront'), ('top re-posed', 'top', 'Pose_SheetTop')):
    r.rig.animation_data.action = bpy.data.actions[act]
    if not r.rig.animation_data.action_slot:
        r.rig.animation_data.action_slot = bpy.data.actions[act].slots[0]
    s.frame_set(1)
    r.sheet(view)
    s.render.filepath = '/tmp/chk.png'
    bpy.ops.render.render(write_still=True)
    R = ref(view)
    m = np.asarray(Image.open('/tmp/chk.png').getchannel('A').resize((R.shape[1], R.shape[0]), Image.BOX)) > 127
    print(n, compare(R, m)['iou'])
