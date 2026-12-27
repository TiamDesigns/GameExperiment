"""Pictures of the delivered .blend. Usage: render.py <shot> [<shot> ...]"""
import math
import sys
import bpy
import numpy as np
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath='out/SK_SandWyrm_master.blend')
scn = bpy.context.scene
ob, rig = bpy.data.objects['SK_SandWyrm'], bpy.data.objects['SKEL_SandWyrm']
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
mx.inputs[2].default_value, mx.inputs[3].default_value = .78, 1.0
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
thin = {}       # small parts (eyes, teeth, tongue) get a much thinner line, or it covers them
for v in bm.verts:
    if v.index in thin: continue
    isl, st = {v}, [v]
    while st:
        for ed in st.pop().link_edges:
            for x in ed.verts:
                if x not in isl: isl.add(x); st.append(x)
    P_ = np.array([x.co for x in isl]); k = .0015 if np.ptp(P_, axis=0).max() < .075 else .008
    for x in isl: thin[x.index] = k
for v in bm.verts:
    a = Vector()
    for f in v.link_faces: a += f.normal * f.calc_area()
    ds.append(a.normalized())
for v, d in zip(bm.verts, ds): v.co += d * thin[v.index]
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


K = .01
def sheet(n):
    """Same crop and scale as the reference view, at three times its size."""
    import json
    V = json.load(open('ref/views.json'))[n]; b = V['box']; wd, ht = b[2] - b[0], b[3] - b[1]
    res = (round(wd * 3), round(ht * 3))
    if n == 'top':
        P = json.load(open('build/poses.json'))['top']; k = K / P['k']
        cam(0, 90, (-(P['gr'] - (b[1] + b[3]) / 2) * k, ((b[0] + b[2]) / 2 - P['ax']) * k, 1), max(wd, ht) * k, res)
        return
    cx, cz = ((b[0] + b[2]) / 2 - V['axis']) * K, (V['ground'] + 2 - (b[1] + b[3]) / 2) * K
    cam(dict(front=0, side=90)[n], 0, dict(front=(cx, 0, cz), side=(0, cx, cz))[n], max(wd, ht) * K, res)


def game():
    """The hero-follow camera: 25 m away, 50 degrees down, 60 degrees wide, with a 1.8 m stand-in for a hero."""
    bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object
    mt = bpy.data.materials.new('ground'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin((150, 128, 98)), 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(mt)
    bpy.ops.mesh.primitive_cylinder_add(radius=.28, depth=1.8, location=(-1.9, -1.6, .9)); h = bpy.context.object
    mt = bpy.data.materials.new('hero'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin((70, 110, 170)), 1); h.data.materials.append(mt)
    cam(30, 50, (0, .4, .8), None, (1920, 1080), 25, 36 / (2 * math.tan(math.radians(30))))
    so.rotation_euler = (math.radians(40), math.radians(-25), 0)


SHOTS = dict(game=(game, 'Pose_Rest'),
    side=(lambda: sheet('side'), 'Pose_Rest'), front_rest=(lambda: sheet('front'), 'Pose_Rest'), side_posed=(lambda: sheet('side'), 'Pose_SheetSide'),
    front=(lambda: sheet('front'), 'Pose_SheetFront'), top=(lambda: sheet('top'), 'Pose_SheetTop'),
    hero=(lambda: cam(48, 16, (.05, .35, 1.0), None, (1600, 1100), 11, 72), 'Pose_Rest'), hero_back=(lambda: cam(135, 24, (0, .6, .9), None, (1600, 1100), 12, 72), 'Pose_Rest'),
    head=(lambda: cam(48, 6, (.02, -1.5, 1.92), None, (1300, 1000), 4.2, 85), 'Pose_Rest'), headf=(lambda: cam(8, 2, (.02, -1.5, 1.92), None, (1000, 1000), 4.2, 85), 'Pose_Rest'),
    feet=(lambda: cam(50, 25, (.25, -.8, .3), None, (1300, 1000), 5, 85), 'Pose_Rest'), hind=(lambda: cam(60, 25, (.6, .9, .35), None, (1300, 1000), 5, 85), 'Pose_Rest'),
    straight=(lambda: cam(0, 90, (0, .9, 1), 7.6, (1600, 600)), 'Pose_Straight'), strike=(lambda: cam(55, 14, (.05, .2, .9), None, (1600, 1100), 12, 72), 'Pose_Strike'))
if __name__ == '__main__':
    out = [a for a in sys.argv[1:] if '=' not in a]
    for s in out:
        f, a = SHOTS[s]
        rig.animation_data.action = bpy.data.actions[a]
        if hasattr(rig.animation_data, 'action_slot') and not rig.animation_data.action_slot: rig.animation_data.action_slot = bpy.data.actions[a].slots[0]
        scn.frame_set(1); f()
        scn.render.filepath = __import__('os').path.abspath(f'out/renders/{s}.png'); bpy.ops.render.render(write_still=True)
