"""Puts finished models into one delivery folder: collect.py OUT DELIVERY. Godot/ and Textures/ stay side by side, as the .glb files expect."""
import sys, os, glob, shutil, json, csv
import bpy
src, dst = sys.argv[1:3]
for d in ('Godot', 'Textures', 'Blender'): os.makedirs(f'{dst}/{d}', exist_ok=True)
for d in sorted(glob.glob(src+'/*/')):
    n = os.path.basename(d[:-1])
    if not os.path.exists(f'{d}SM_{n}.blend'): print('missing', n); continue
    for g in glob.glob(f'{d}SM_*.glb'): shutil.copy(g, f'{dst}/Godot/')
    for t in glob.glob(d+'T_*.png'): shutil.copy(t, f'{dst}/Textures/')
    bpy.ops.wm.open_mainfile(filepath=f'{d}SM_{n}.blend')
    for i in bpy.data.images:
        if i.filepath: i.filepath = '//../Textures/'+os.path.basename(i.filepath.replace('\\', '/'))
    bpy.ops.wm.save_as_mainfile(filepath=f'{dst}/Blender/SM_{n}.blend', compress=True, relative_remap=False)
