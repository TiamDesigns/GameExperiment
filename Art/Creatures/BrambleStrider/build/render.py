"""Pictures of the delivered .blend. Usage: render.py <shot> [<shot> ...]"""
import math
import sys
import bpy
import numpy as np
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath='out/SK_BrambleStrider_master.blend')
scn = bpy.context.scene
ob, rig = bpy.data.objects['SK_BrambleStrider'], bpy.data.objects['SKEL_BrambleStrider']
lin = lambda c: tuple(((x / 255 + .055) / 1.055) ** 2.4 for x in c)
scn.render.engine = 'CYCLES'
scn.cycles.samples = 16
scn.cycles.use_denoising = True
scn.cycles.max_bounces = 3
scn.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True
nt = w.node_tree
bg = nt.nodes['Background']; bg.inputs[0].default_value = (*lin((216, 208, 193)), 1)
lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'
mx.inputs[2].default_value, mx.inputs[3].default_value = .62, 1.0
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[0], bg.inputs[1])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.1; sun.angle = .05; so = bpy.data.objects.new('sun', sun); scn.collection.objects.link(so)
# Dark line around the shape: a slightly larger copy that only shows its far side
ink = bpy.data.materials.new('ink'); ink.use_nodes = True; n = ink.node_tree.nodes; n.clear()
o = n.new('ShaderNodeOutputMaterial'); g = n.new('ShaderNodeNewGeometry'); m = n.new('ShaderNodeMixShader'); t = n.new('ShaderNodeBsdfTransparent'); e = n.new('ShaderNodeEmission')
e.inputs[0].default_value = (*lin((26, 18, 32)), 1)
l = ink.node_tree.links; l.new(g.outputs['Backfacing'], m.inputs[0]); l.new(e.outputs[0], m.inputs[2]); l.new(t.outputs[0], m.inputs[1]); l.new(m.outputs[0], o.inputs[0])
hull = ob.copy(); hull.data = ob.data.copy(); scn.collection.objects.link(hull); hull.data.materials.clear(); hull.data.materials.append(ink)
import bmesh
bm = bmesh.new(); bm.from_mesh(hull.data)
ds = []
for v in bm.verts:
    a = Vector()
    for f in v.link_faces: a += f.normal * f.calc_area()
    ds.append(a.normalized())
for v, d in zip(bm.verts, ds): v.co += d * .007
bm.to_mesh(hull.data); bm.free()
hull.visible_shadow = False; hull.visible_diffuse = False


def cam(az, el, c, ortho=None, res=(1000, 1000), dist=12, lens=50, shift=None):
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); scn.collection.objects.link(co)
    a, b = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    co.location = Vector(c) + d * dist
    if abs(el) == 90:
        right, up = Vector((0, 1, 0)), Vector((-1 if el > 0 else 1, 0, 0))     # the sheet's nose points left
        from mathutils import Matrix
        co.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
        so.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    else:
        co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        ld = Vector((math.sin(a - .7) * .7, -math.cos(a - .7) * .7, .85)); so.rotation_euler = (-ld).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else: cd.lens = lens
    scn.camera = co; scn.render.resolution_x, scn.render.resolution_y = res


K = 3.0 / 1705
def sheet(n):
    """Same crop and scale as the reference view."""
    import json
    from PIL import Image
    v = json.load(open('ref/views.json'))[n]; w_, h_ = Image.open(f'ref/{n}.png').size
    cx, cz = (w_ / 2 - v['axis']) * K, (v['ground'] - h_ / 2) * K
    cam(dict(front=0, side=90)[n], 0, dict(front=(cx, 0, cz), side=(0, cx, cz))[n], max(w_, h_) * K, (w_, h_))


def above():
    import json
    j = json.load(open('build/pose_above.json'))
    cam(0, 89.99, (0, (j['cy'] - 840) / j['k'] * K, 0), 1680 / j['k'] * K, (1200, 1200))


def game():
    """The hero-follow camera: 25 m away, 50 degrees down, 60 degrees wide, with a 1.8 m stand-in for a hero."""
    bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object
    mt = bpy.data.materials.new('ground'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin((150, 128, 98)), 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(mt)
    bpy.ops.mesh.primitive_cylinder_add(radius=.28, depth=1.8, location=(-3.2, -.3, .9)); h = bpy.context.object
    mt = bpy.data.materials.new('hero'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin((70, 110, 170)), 1); h.data.materials.append(mt)
    cam(30, 50, (0, 0, .8), None, (1920, 1080), 25, 36 / (2 * math.tan(math.radians(30))))
    so.rotation_euler = (math.radians(40), math.radians(-25), 0)


SHOTS = dict(game=(game, 'Pose_Stalk'), front=(lambda: sheet('front'), 'Pose_Stand'), side=(lambda: sheet('side'), 'Pose_Stand'), top=(above, 'Pose_SheetAbove'),
    hero=(lambda: cam(38, 10, (0, 0, 1.5), None, (1200, 1400), 9, 80), 'Pose_Stand'), hero_back=(lambda: cam(155, 38, (0, 0, 1.55), None, (1200, 1400), 9, 80), 'Pose_Stand'),
    head=(lambda: cam(36, 6, (0, -.72, 2.62), None, (1200, 1000), 4, 95), 'Pose_Stand'), chest=(lambda: cam(18, 4, (0, -.3, 2.1), None, (1200, 1000), 5, 95), 'Pose_Stand'),
    stalk=(lambda: cam(38, 14, (0, -.1, 1.15), None, (1500, 1200), 9, 62), 'Pose_Stalk'), swipe=(lambda: cam(35, 10, (0, -.1, 1.25), None, (1500, 1200), 9, 60), 'Pose_Swipe'))
if __name__ == '__main__':
    out = [a for a in sys.argv[1:] if '=' not in a]
    for s in out:
        f, a = SHOTS[s]
        rig.animation_data.action = bpy.data.actions[a]
        if hasattr(rig.animation_data, 'action_slot') and not rig.animation_data.action_slot: rig.animation_data.action_slot = bpy.data.actions[a].slots[0]
        scn.frame_set(1); f()
        scn.render.filepath = __import__('os').path.abspath(f'out/renders/{s}.png'); bpy.ops.render.render(write_still=True)
