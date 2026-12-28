"""Pictures of the delivered .blend. Usage: render.py <shot> [<shot> ...]"""
import math
import sys
import bpy
import numpy as np
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath='out/SK_SkyWyvern_master.blend')
scn = bpy.context.scene
ob, rig = bpy.data.objects['SK_SkyWyvern'], bpy.data.objects['SKEL_SkyWyvern']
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
mx.inputs[2].default_value, mx.inputs[3].default_value = .95, 1.0
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[0], bg.inputs[1])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 1.8; sun.angle = .05; so = bpy.data.objects.new('sun', sun); scn.collection.objects.link(so)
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
    ds.append(a.normalized() if all(len(e.link_faces) > 1 for e in v.link_edges) else -a.normalized() * .3)
for v, d in zip(bm.verts, ds): v.co += d * .009
bm.to_mesh(hull.data); bm.free()
hull.visible_shadow = False; hull.visible_diffuse = False


def cam(az, el, c, ortho=None, res=(1000, 1000), dist=12, lens=50, shift=None):
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); scn.collection.objects.link(co)
    a, b = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    co.location = Vector(c) + d * dist
    if abs(el) == 90:
        right, up = Vector((-1, 0, 0)), Vector((0, -1, 0))     # the sheet's nose points up
        from mathutils import Matrix
        co.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
        so.rotation_euler = Matrix((right, up, d)).transposed().to_euler()
    else:
        co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        ld = Vector((math.sin(a - .7) * .7, -math.cos(a - .7) * .7, .85)); so.rotation_euler = (-ld).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else: cd.lens = lens
    scn.camera = co; scn.render.resolution_x, scn.render.resolution_y = res


K = 3.0 / 378
def sheet(n):
    """Same crop and scale as the reference view, twice the sheet's own size."""
    import json
    V = json.load(open('ref/views.json'))[n]; b = V['box']; wd, ht = b[2] - b[0], b[3] - b[1]
    cx, cz = ((b[0] + b[2]) / 2 - V['axis']) * K, (V['ground'] - (b[1] + b[3]) / 2) * K
    az = dict(front=0, side=90)[n]
    c = dict(front=(cx, 0, cz), side=(0, cx, cz))[n]
    cam(az, 0, c, max(wd, ht) * K, (round(wd * 3), round(ht * 3)))


def game():
    """The hero-follow camera: 25 m away, 50 degrees down, 60 degrees wide, with a 1.8 m stand-in for a hero."""
    bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object
    mt = bpy.data.materials.new('ground'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin((150, 128, 98)), 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(mt)
    bpy.ops.mesh.primitive_cylinder_add(radius=.28, depth=1.8, location=(-3.4, -1.2, .9)); h = bpy.context.object
    mt = bpy.data.materials.new('hero'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin((70, 110, 170)), 1); h.data.materials.append(mt)
    cam(30, 50, (0, .6, .8), None, (1920, 1080), 25, 36 / (2 * math.tan(math.radians(30))))
    so.rotation_euler = (math.radians(40), math.radians(-25), 0)


SHOTS = dict(game=(game, 'Pose_Stand'), game_flight=(game, 'Pose_Flight'),
    front=(lambda: sheet('front'), 'Pose_SheetFront'), side=(lambda: sheet('side'), 'Pose_Stand'),
    top=(lambda: cam(0, 90, (0, .75, 1), 8.4, (1368, 1158)), 'Pose_Flight'),
    hero=(lambda: cam(36, 8, (.1, .35, 1.36), None, (1500, 1300), 11, 90), 'Pose_Stand'), hero_back=(lambda: cam(215, 18, (0, .8, 1.4), None, (1500, 1300), 11.5, 84), 'Pose_Stand'),
    head=(lambda: cam(40, 6, (0, -.72, 2.5), None, (1200, 1000), 4.6, 90), 'Pose_Stand'), hand=(lambda: cam(45, 14, (.7, -.2, .35), None, (1200, 900), 4.5, 75), 'Pose_Stand'),
    foot=(lambda: cam(25, 14, (.4, .45, .3), None, (1200, 900), 4.5, 85), 'Pose_Stand'),
    flight=(lambda: cam(32, 24, (0, .2, 1.4), None, (1700, 1100), 14, 62), 'Pose_Flight'), below=(lambda: cam(-28, -22, (0, .2, 1.4), None, (1700, 1100), 14, 62), 'Pose_Flight'),
    strike=(lambda: cam(48, 8, (.1, .1, 1.3), None, (1500, 1200), 11, 92), 'Pose_Strike'))
if __name__ == '__main__':
    out = [a for a in sys.argv[1:] if '=' not in a]
    scale = next((int(a[6:]) for a in sys.argv if a.startswith('scale=')), 100)     # percent, for quick previews
    for s in out:
        f, a = SHOTS[s]
        rig.animation_data.action = bpy.data.actions[a]
        if hasattr(rig.animation_data, 'action_slot') and not rig.animation_data.action_slot: rig.animation_data.action_slot = bpy.data.actions[a].slots[0]
        scn.frame_set(1); f(); scn.render.resolution_percentage = scale
        scn.render.filepath = __import__('os').path.abspath(f'out/renders/{s}.png'); bpy.ops.render.render(write_still=True)
