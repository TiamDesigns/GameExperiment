"""Picture of the hull before and after retopology, with every edge drawn."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from nt_scene import camera
W, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
def load(p, dx, dy):
    vs, fs = [], []
    for l in open(p):
        t = l.split()
        if t and t[0] == "v": vs.append((float(t[1]) + dx, float(t[2]) + dy, float(t[3])))
        elif t and t[0] == "f": fs.append([int(q.split("/")[0]) - 1 for q in t[1:]])
    me = bpy.data.meshes.new("m"); me.from_pydata(vs, [], fs)
    a = bpy.data.objects.new("a", me); b = bpy.data.objects.new("b", me.copy())
    for o, c in ((a, (.78, .73, .66, 1)), (b, (.10, .06, .13, 1))): s.collection.objects.link(o); o.color = c
    m = b.modifiers.new("w", "WIREFRAME"); m.thickness = .05; m.use_even_offset = False; m.offset = 0
s.render.engine = "BLENDER_WORKBENCH"; sh = s.display.shading; sh.light, sh.color_type = "STUDIO", "OBJECT"; s.display.render_aa = "16"
s.view_settings.view_transform = "Standard"; s.world = bpy.data.worlds.new("w"); s.world.color = (.86, .84, .8)
for i, sfx in enumerate(("", "_low")):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    load(f"{W}/Engine{sfx}.obj", 0, 0); load(f"{W}/Carriage{sfx}.obj", -18.5, 0)
    camera((17, -27, 19), (-6.5, 0, 1.5), lens=37, res=(1500, 760)); s.render.filepath = f"{OUT}/topo{i}.png"; bpy.ops.render.render(write_still=True)
