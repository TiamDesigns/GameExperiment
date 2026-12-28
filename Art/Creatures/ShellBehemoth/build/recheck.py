"""Second, separate measurement: open the delivered .blend, render plain silhouettes in Blender, and compare them with the sheet."""
import json
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

bpy.ops.wm.open_mainfile(filepath='out/SK_ShellBehemoth_master.blend')
s = bpy.context.scene; rig = bpy.data.objects['SKEL_ShellBehemoth']; K = 2.4 / 283; V = json.load(open('ref/views.json')); J = json.load(open('build/pose_above.json'))
s.render.engine = 'BLENDER_WORKBENCH'; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.clip_end = 100
for n, pose in (('front', 'Pose_Stand'), ('side', 'Pose_Stand'), ('top', 'Pose_SheetAbove')):
    a = bpy.data.actions[pose]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; s.frame_set(1)
    v = V[n]; b = v['box']; w, h = b[2] - b[0], b[3] - b[1]; k = J['k'] if n == 'top' else 1
    u = ((b[0] + w / 2 - v['axis']) / k * K); z = ((v['ground'] - b[1] - h / 2) * K) if n != 'top' else ((h / 2 - J['oy']) / k * K)
    X, Y, Z, at = {'front': ((1, 0, 0), (0, 0, 1), (0, -1, 0), (u, -20, z)), 'side': ((0, 1, 0), (0, 0, 1), (1, 0, 0), (20, u, z)), 'top': ((-1, 0, 0), (0, -1, 0), (0, 0, 1), (-u, z, 20))}[n]
    m = Matrix((X, Y, Z)).transposed().to_4x4(); m.translation = Vector(at); c.matrix_world = m
    c.data.ortho_scale = max(w, h) / k * K; s.render.resolution_x, s.render.resolution_y = w, h
    s.render.filepath = f'/tmp/re_{n}.png'; bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(f'/tmp/re_{n}.png'))[..., 3] > 127; r = np.asarray(Image.open(f'ref/mask_{n}.png')) > 127
    line = f'{n}: overlap {(a & r).sum() / (a | r).sum():.4f}'
    if n != 'top':      # how much of the mismatch is the far legs, which the sheet draws floating above the ground line
        x = np.abs(np.arange(w) + b[0] - v['axis']) if n == 'front' else np.arange(w) + b[0] - v['axis']; H = v['ground'] - b[1] - np.arange(h)
        far = ((x < 118) if n == 'front' else ((x > -72) & (x < -24)))[None] & (H < 24)[:, None]
        line += f', share of all mismatch under the far legs {((a ^ r) & far).sum() / (a ^ r).sum():.0%}, overlap without that patch {(a & r & ~far).sum() / ((a | r) & ~far).sum():.4f}'
    print(line)
