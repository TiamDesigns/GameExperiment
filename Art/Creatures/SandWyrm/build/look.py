"""Quick look at the parts in Blender: flat shaded, with dark lines, from the sheet's own angles."""
import sys, math, json
import bpy
import numpy as np
sys.path.insert(0, 'build')
from wyrm import build, SCALE
from paint import shade

def srgb(c):
    return tuple(((x / 255) / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c)

def lit(c, n):
    # stand-in for a soft key light from the upper left front, only for these preview pictures
    k = .80 + .34 * max(-.6, float(np.dot(n, np.array([.30, -.62, .72]))))
    return tuple(min(255, x * k) for x in c)

def scene(parts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in parts:
        me = bpy.data.meshes.new(p.name)
        me.from_pydata([tuple(v * SCALE) for v in p.v], [], p.f)
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        cols = []
        for f, t in zip(me.polygons, p.tag):
            n = np.array(f.normal)
            cols += [(*srgb(lit(shade(t, np.array(f.center) / SCALE, n), n)), 1)] * f.loop_total
        a.data.foreach_set('color', np.array(cols, np.float32).ravel())
        o = bpy.data.objects.new(p.name, me); bpy.context.collection.objects.link(o)

def cam(name, az, el, centre, ortho=None, res=(900, 900), dist=12, lens=50):
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    o.location = np.array(centre) + d * dist
    from mathutils import Vector
    o.rotation_euler = Vector(-d).to_track_quat('-Z', 'Y').to_euler()
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.lens = lens
    s = bpy.context.scene; s.camera = o; s.render.resolution_x, s.render.resolution_y = res

def workbench():
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'
    s.display.render_aa = '8'
    d = s.display.shading
    d.light = 'FLAT'; d.color_type = 'VERTEX'; d.show_object_outline = True; d.object_outline_color = (.04, .03, .05)
    d.show_cavity = True; d.cavity_type = 'SCREEN'; d.curvature_ridge_factor = 0; d.curvature_valley_factor = 1.6
    s.view_settings.view_transform = 'Standard'
    s.world = bpy.data.worlds.new('w'); s.world.color = srgb((216, 208, 193)); d.background_type = 'WORLD'

def shot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    parts = build(); scene(parts); workbench()
    from PIL import Image
    V = [('front', 0, 0, (.1, 0, 1.2), 2.7), ('side', 90, 0, (0, .8, 1.2), 5.8), ('head', 60, 6, (0, -1.55, 1.85), 1.25), ('q', 40, 22, (0, .6, .9), 5.0), ('above', 90, 89, (0, .8, .6), 6), ('headf', 15, 4, (0, -1.5, 1.85), 1.1)]
    W = Image.new('RGB', (2700, 1800))
    for i, (n, az, el, c, o) in enumerate(V):
        cam(n, az, el, c, o); shot(f'/tmp/{n}.png'); W.paste(Image.open(f'/tmp/{n}.png').convert('RGB'), (900 * (i % 3), 900 * (i // 3)))
    W.save(sys.argv[1])
