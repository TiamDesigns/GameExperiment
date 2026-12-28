"""Quick look at the parts in Blender: flat shaded, with dark lines, from the sheet's own angles."""
import sys, math, json
import bpy
import numpy as np
sys.path.insert(0, 'build')
from wraith import build, SCALE
from pose import VIEW_POSE, apply, load
from paint import COLORS, shade

def srgb(c):
    return tuple(((x / 255) / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c)

def lit(c, n):
    # stand-in for a soft key light from the upper left front, only for these preview pictures
    k = .80 + .34 * max(-.6, float(np.dot(n, np.array([.30, -.62, .72]))))
    return tuple(min(255, x * k) for x in c)

def scene(parts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = []
    for p in parts:
        me = bpy.data.meshes.new(p.name)
        me.from_pydata([tuple(v * SCALE) for v in p.v], [], p.f)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        if not p.name.startswith(('eye', 'glow', 'slit', 'rib_light', 'swirl', 'back_glow', 'belly_glow', 'nose')):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        cols = []
        for f, t in zip(me.polygons, p.tag):
            c = shade(t, np.array(f.center) / SCALE, np.array(f.normal)); c = srgb(c if t in ('eye', 'glow', 'glow_rim', 'glow_dim', 'socket', 'maw') else lit(c, np.array(f.normal)))
            cols += [(*c, 1)] * 3
        a.data.foreach_set('color', np.array(cols, np.float32).ravel())
        o = bpy.data.objects.new(p.name, me); bpy.context.collection.objects.link(o); obs.append(o)
    return obs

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
    out = sys.argv[1]
    from PIL import Image
    from score import is_smoke
    P = load()
    base = build(None if '--raw' in sys.argv else 'build/snap.json')
    V = [('front', 0, 0, (0, 0, .95), 2.5, 'hover'), ('side', 90, 0, (0, .02, .95), 3.1, 'glide'), ('back', 180, 0, (0, 0, .95), 2.5, 'hover'), ('top', 0, 89.9, (0, 0, 1), 2.9, 'above'),
         ('q', 38, 14, (0, -.1, .95), 2.9, 'glide'), ('qb', 145, 30, (0, .1, .95), 3.1, 'glide'), ('head', 30, 5, (0, -1.15, 1.22), 1.1, 'glide'), ('bottom', 0, -89.9, (0, 0, 1), 2.9, 'above')]
    if '--close' in sys.argv:
        V = [('headf', 0, 0, (0, -1.15, 1.45), .95, 'hover'), ('heads', 90, 0, (0, -1.05, 1.25), 1.0, 'glide'), ('arm', 75, 5, (.7, -.55, .7), 1.4, 'glide'), ('hand', 0, 0, (.88, -.6, .5), 1.2, 'hover')]
    ims = []
    for n, az, el, c, o, ps in V:
        obs = scene([p for p in apply(base, P[ps]) if not is_smoke(p)]); workbench()
        cam(n, az, el, c, o); shot(f'/tmp/{n}.png'); ims.append(Image.open(f'/tmp/{n}.png').convert('RGB'))
    k = 2 if len(V) == 4 else 4
    W = Image.new('RGB', (900 * k, 1800))
    for i, m in enumerate(ims): W.paste(m, (900 * (i % k), 900 * (i // k)))
    W.save(out)
