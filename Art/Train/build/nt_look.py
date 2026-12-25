"""Shared look for The Night Train: painted base colour, three-band cel light, ink outlines.

Use from Blender's Python (tested with bpy 5.2.6). Three steps:
  1. paint_material(name, asset_height)  procedural hand-painted colour, from PAINTS below
  2. bake_paint(obj, png, size)          bakes that paint into one base-colour texture
  3. render_passes() + ink()             draws the finished frame the way the game should
Step 3 only needs albedo, light, normal, depth and object id, which an Unreal
post-process material can also read, so the look is portable. Units are metres.
"""
import math, os
import numpy as np

LINE_RGB = (0x1a, 0x12, 0x20)          # Ink: near-black plum, never pure black.
SILHOUETTE_PX, CREASE_PX = 2.0, 1.0    # At 1080p, for environment. Heroes and enemies use 3.0, 1.5.
LINE_TINT = .30                        # How much of the object's own dark colour goes into the line.
SHADOW_SKY, SHADOW_GROUND = (.36, .40, .66), (.40, .30, .46)   # Ambient tint, linear.
BANDS = ((.06, .12, .55), (.50, .56, .35), (.86, .90, .14))    # Start, end, strength.
RIM_RGB = (.30, .55, .80)
SUN_RGB = (1.0, .86, .66)

def hexlin(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)

# name: dark, mid, light, pattern, pattern size (m), dust colour or None
SAND = 'd3a878'
DUST = 'b98f66'
SATURATION = .74                       # Keeps the environment calmer than heroes and enemies.
PAINTS = {
 'sandstone': ('6e3836','a85e45','cf8c58','strata',.9,DUST), 'sandstone2':('74463a','b17a50','d0a06b','strata',.7,DUST),
 'greyrock':  ('454258','77748a','b3aeb4','none',1,None),     'karst':     ('3c4a58','6f8286','b4bda9','strata',.8,'6f8a4e'),
 'coal':      ('17151f','2e2b3c','6a6a86','none',1,None),     'crystal':   ('1f6f86','45b6bf','b8f2e4','none',1,None),
 'stoneblock':('55505a','8c8580','c4baa9','blocks',.55,None), 'warmblock': ('7d5344','b98562','e2ba8a','blocks',.55,SAND),
 'paving':    ('5f5660','938588','c4b4a6','blocks',.8,None),
 'adobe':     ('97593f','d08f5f','f0c48e','none',1,None),     'plaster':   ('9b8272','d6c1a0','f3e6c8','none',1,None),
 'whitewash': ('8d8ea6','cfcbc8','f5eee0','none',1,None),     'redwall':   ('5e1f2a','9c3634','cf6048','none',1,None),
 'wood':      ('3b2430','6d4438','a8734f','grain',.2,None),  'wooddark':  ('241a2a','44303a','76534a','grain',.2,None),
 'woodpale':  ('6b5148','a58465','d6b88a','grain',.2,None),  'woodred':   ('541a26','942f30','cf5a40','grain',.2,None),
 'woodteal':  ('163f4a','2b7175','6bada0','grain',.2,None),
 'bark':      ('38283a','6b4c4a','a47c62','grain',.26,None),  'barkpale':  ('6d5c66','a39088','d8c6ae','grain',.26,None),
 'barkblack': ('1f1a2a','40343f','75605c','grain',.26,None),
 'tilered':   ('5d2430','a3473a','dd7c50','shingle',.52,None),'tileteal':  ('123f50','25787f','66b8a6','shingle',.52,None),
 'tileslate': ('2b2e48','4d5674','8790a4','shingle',.52,None), 'tilejade':('24443c','48775a','8db07c','shingle',.52,None),'tilegold':  ('6e3c22','b07a34','dcb05a','shingle',.52,None),
 'thatch':    ('6f4a35','b18349','e3bd72','grain',.1,None),
 'domeblue':  ('17456b','2583a0','7dd0c4','blocks',.38,None), 'trimgold':  ('74431f','c0842f','f5cf70','none',1,None),
 'iron':      ('1f2030','3f4256','7c8296','none',1,None),     'rust':      ('4b2428','8f4a32','cf8048','none',1,None),
 'copper':    ('1c5350','3f8f80','93cdb0','none',1,None),
 'clothred':  ('5c1830','a82f3c','e2684f','weave',.5,None),   'clothteal': ('14424f','24808a','70c2b0','weave',.5,None),
 'clothgold': ('8a4a20','d59132','f7d272','weave',.5,None),   'clothcream':('6f5b55','a48b72','c2a988','weave',.5,None),
 'clothviolet':('3a2358','6b4794','a884c4','weave',.5,None),
 'clay':      ('6d3030','b45c42','e59a6a','none',1,None),     'glaze':     ('173a66','2b6fa0','84c4d0','none',1,None),
 'mossrock':  ('474852','7d7c78','b4aea0','none',1,'76854a'), 'ruin':    ('55524f','8f887c','c9bfa9','none',1,None),
 'brick':     ('5b2c2c','9c5040','cc8060','blocks',.36,None),  'brass':     ('5e3a22','a8783a','e8c06a','none',1,None),
 'pipe':      ('4d2622','96553a','dc9460','none',1,None),      'leafteal':  ('16383c','2f6a5e','7fae7c','none',1,None),
 'fernteal':  ('174a52','2f8c88','8fd8c0','none',1,None),
 'leaf':      ('1f3b3a','44703f','a3b455','none',1,None),     'leafdry':   ('4c4a34','8a8a4a','cfc67a','none',1,None),
 'sage':      ('3c5560','74938a','bccfb0','none',1,None),     'pine':      ('12303a','25594f','6a9a62','none',1,None),
 'cypress':   ('122c33','234c42','578052','none',1,None),     'palm':      ('27453a','5a8444','b9c45c','none',1,None),
 'blossom':   ('7c3263','cf6b8d','f9c0bd','none',1,None),     'maple':     ('66202c','bd4630','f29a48','none',1,None),
 'cactus':    ('1d4543','3f7a5c','98bf78','none',1,None),     'agave':     ('264c5a','4f8b8a','add3b0','none',1,None),
 'bamboo':    ('3e5a30','7b9a45','cbd277','none',1,None),     'grass':     ('6c5a35','b0944f','e7d288','none',1,None),
 'mushcap':   ('43206a','8444a0','d98cc4','none',1,None),     'mushstem':  ('6a5f82','a99db0','e4d9cf','none',1,None),
 'petal':     ('8c2a4a','e0584f','fbb25e','none',1,None),     'water':     ('123f5e','23809a','80d3cc','none',1,None),
 'roofmetal':('2c3a44','54676f','97aaa8','none',1,None),    'ticket':    ('8a5a34','d6a860','f8e2a4','none',1,None),
 'willow':    ('3f4a2c','838a3e','d8c862','none',1,None),    'ember':     ('5a2430','a8562f','eda650','none',1,None),
 'soil':      ('5b3a3a','94614a','c99868','none',1,None),     'ground':    ('a5674a','cc9058','e6b57a','none',1,None),
}
FOLIAGE = {'willow','ember','leafteal','fernteal','leaf','leafdry','sage','pine','cypress','palm','blossom','maple','grass','petal','bamboo'}
GLOWS = {'glowamber':('ffb347',1.0),'glowteal':('5fe6f0',1.0),'glowdim':('3b8f9c',.45),'glowdimviolet':('7d5a9c',.45),'glowviolet':('c58bff',1.0),'glowmist':('2b9fb0',.8),'glowfire':('ff7a32',1.0)}

class _N:
    """Small helper so node maths reads like maths."""
    def __init__(s, nt): s.nt = nt
    def new(s, t, **k):
        n = s.nt.nodes.new(t)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def set(s, sock, v):
        if hasattr(v, 'is_output'): s.nt.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): s.set(n.inputs[i], v)
        return n.outputs[0]
    def vm(s, op, a, b):
        n = s.new('ShaderNodeVectorMath', operation=op); s.set(n.inputs[0], a); s.set(n.inputs[1], b)
        return n.outputs[0]
    def step(s, x, a, b, lo=0., hi=1.):
        n = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, v in enumerate((x, a, b, lo, hi)): s.set(n.inputs[i], v)
        return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.new('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b); return n.outputs[2]

CALMER = {'sandstone': .80, 'maple': .74, 'clay': .84, 'adobe': .88, 'tilered': .90, 'tileteal': .88}
def calm(h, k=1.0):
    """Palette colour with the environment's saturation limit applied."""
    import colorsys
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; g = .3*c[0]+.59*c[1]+.11*c[2]
    return hexlin('%02x%02x%02x' % tuple(int(255*min(1, max(0, g+(x-g)*SATURATION*k))) for x in c))

def paint_material(name, size=2.0):
    """Hand-painted colour as an emission shader, ready to bake. size is the asset's height in metres."""
    import bpy
    key = f'P_{name}_{size:.1f}'
    if key in bpy.data.materials: return bpy.data.materials[key]
    d, md, l, pat, ps, dust = PAINTS[name]
    d, md, l = [(*calm(x, CALMER.get(name, 1)), 1) for x in (d, md, l)]
    mat = bpy.data.materials.new(key); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); N = _N(nt)
    pos = N.new('ShaderNodeTexCoord').outputs['Object']; geo = N.new('ShaderNodeNewGeometry')
    attr = lambda a: N.new('ShaderNodeAttribute', attribute_name=a).outputs['Fac']
    k = max(.35, min(1.6, size/3))                   # Brush size grows slowly with the asset.
    nz = N.new('ShaderNodeTexNoise'); N.set(nz.inputs['Vector'], pos); nz.inputs['Scale'].default_value = 2.2/k; nz.inputs['Detail'].default_value = 2
    warp = N.vm('ADD', pos, N.vm('SCALE', nz.outputs['Color'], (0, 0, 0)))
    warp.node.inputs[1].links[0].from_node.inputs['Scale'].default_value = .5*k
    def patch(scale, squash):
        v = N.new('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); v.inputs['Smoothness'].default_value = .12
        N.set(v.inputs['Vector'], N.vm('MULTIPLY', warp, squash)); v.inputs['Scale'].default_value = scale
        return N.new('ShaderNodeSeparateColor') , v
    def pv(scale, squash):
        sep, v = patch(scale, squash); N.set(sep.inputs[0], v.outputs['Color']); return sep.outputs[0]
    p1, p2, p3 = pv(1.1/k, (1, 1, .55)), pv(min(5, 3.2/k), (1, .8, .45)), pv(min(8, 7/k), (.6, 1, .7))
    t = N.m('ADD', N.m('MULTIPLY', p1, .34), N.m('ADD', N.m('MULTIPLY', p2, .30), N.m('MULTIPLY', p3, .14)))
    t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', attr('rnd'), .5), .30))
    t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', attr('grad'), .45), 1.0 if name in FOLIAGE else .60))
    crack = None
    uv = N.new('ShaderNodeUVMap', uv_map='puv').outputs[0]
    uvw = N.vm('ADD', uv, N.vm('SCALE', N.vm('SUBTRACT', nz.outputs['Color'], (.5, .5, .5)), (0, 0, 0)))
    uvw.node.inputs[1].links[0].from_node.inputs['Scale'].default_value = .09
    if pat in ('blocks', 'shingle'):
        b = N.new('ShaderNodeTexBrick', offset=.5); N.set(b.inputs['Vector'], uvw)
        for a, v in dict(Scale=1, Bias=0).items(): b.inputs[a].default_value = v
        b.inputs['Mortar Size'].default_value = ps*.055; b.inputs['Mortar Smooth'].default_value = .4
        b.inputs['Brick Width'].default_value = ps*(1.9 if pat == 'blocks' else .85); b.inputs['Row Height'].default_value = ps
        b.inputs['Color1'].default_value = (0, 0, 0, 1); b.inputs['Color2'].default_value = (1, 1, 1, 1); b.inputs['Mortar'].default_value = (.5,)*3+(1,)
        t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', b.outputs['Color'], .5), .42)); crack = b.outputs['Fac']
        if pat == 'shingle':                         # Each row darkens under the row above it.
            sx = N.new('ShaderNodeSeparateXYZ'); N.set(sx.inputs[0], uvw)
            t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', .5, N.m('FRACT', N.m('DIVIDE', sx.outputs[1], ps))), .5))
    elif pat in ('grain', 'weave'):
        g = N.new('ShaderNodeTexNoise'); N.set(g.inputs['Vector'], N.vm('MULTIPLY', uvw, (.9, 1/ps*.9, 1))); g.inputs['Detail'].default_value = 1; g.inputs['Scale'].default_value = 1
        if pat == 'grain':
            f = N.step(g.outputs[0], .38, .62); t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', f, .5), .34))
            crack = N.m('MULTIPLY', N.step(g.outputs[0], .36, .31), .55)
        else: t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', g.outputs[0], .5), .4))
    elif pat == 'strata':
        sx = N.new('ShaderNodeSeparateXYZ'); N.set(sx.inputs[0], warp)
        g = N.new('ShaderNodeTexNoise', noise_dimensions='1D'); N.set(g.inputs['W'], N.m('DIVIDE', sx.outputs[2], ps*k)); g.inputs['Scale'].default_value = 1.3; g.inputs['Detail'].default_value = 1
        t = N.m('ADD', t, N.m('MULTIPLY', N.m('SUBTRACT', N.step(g.outputs[0], .40, .60), .5), .36))
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = .12, d; e[1].position, e[1].color = .95, l; m_ = e.new(.50); m_.color = md
    N.set(r.inputs[0], t); col = r.outputs[0]
    if dust:
        nzs = N.new('ShaderNodeSeparateXYZ'); N.set(nzs.inputs[0], geo.outputs['Normal'])
        f = N.step(N.m('ADD', nzs.outputs[2], N.m('MULTIPLY', N.m('SUBTRACT', p2, .5), .35)), .66, .80, 0, .72)
        col = N.mix(f, col, (*calm(dust), 1))
    ink = (*hexlin('2a1a34'), 1)
    if crack is not None: col = N.mix(N.m('MULTIPLY', crack, .62), col, ink)
    ao = N.new('ShaderNodeAmbientOcclusion', samples=6); ao.inputs['Distance'].default_value = min(.9, .16*size+.05)
    shade = N.step(N.m('ADD', ao.outputs['AO'], N.m('MULTIPLY', N.m('SUBTRACT', p3, .5), .25)), .15, .82, .62 if name not in FOLIAGE else .5, 0)
    col = N.mix(shade, col, (*hexlin('3a2350'), 1), 'MULTIPLY')
    if name not in FOLIAGE:                           # Worn edges, broken up so they look brushed on.
        ed = N.new('ShaderNodeAmbientOcclusion', samples=6, inside=True, only_local=True); ed.inputs['Distance'].default_value = max(.012, min(.07, .014*size))
        f = N.m('MULTIPLY', N.step(ed.outputs['AO'], .80, .50), N.step(p2, .30, .55, .15, .75))
        col = N.mix(f, col, tuple(min(1, x*1.22+.03) for x in l[:3])+(1,))
    em = N.new('ShaderNodeEmission'); N.set(em.inputs[0], col)
    nt.links.new(em.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    return mat

def _cycles(samples):
    import bpy
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = False; s.cycles.use_denoising = False
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('NT_THREADS', '4'))
    s.world = s.world or bpy.data.worlds.new('W'); s.view_settings.view_transform = 'Standard'
    return s

def final_material(name, image, kind):
    """Delivery material. kind: 1 painted, 2 foliage (no inner ink), 3 glow."""
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; m.pass_index = kind
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    if image:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = image
        m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    return m

def bake_paint(obj, png, size=1024, samples=6):
    """Bakes every paint slot of obj into one texture, then swaps in the delivery materials."""
    import bpy
    s = _cycles(samples); s.render.bake.margin = max(4, size//256); s.render.bake.use_clear = True
    me = obj.data; me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
    img = bpy.data.images.new(os.path.splitext(os.path.basename(png))[0], size, size)
    names = [m.name for m in me.materials]
    for m in me.materials:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type='EMIT')
    img.filepath_raw = png; img.file_format = 'PNG'; img.save()
    from PIL import Image, ImageFilter                 # Occlusion grain goes, brush strokes stay.
    Image.open(png).convert('RGB').filter(ImageFilter.MedianFilter(5)).save(png); img.source = 'FILE'; img.filepath = png; img.reload()
    return img

def glow_material(name):
    m = final_material('M_'+name, None, 3); b = m.node_tree.nodes['Principled BSDF']
    h, st = GLOWS[name]; c = (*hexlin(h), 1)
    b.inputs['Base Color'].default_value = c; b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = st
    return m

def render_passes(exr, w, h, samples=4):
    """Renders light, colour, normal, depth and id for ink(). Lights: sun at strength pi is full light."""
    import bpy
    s = _cycles(samples); s.cycles.max_bounces = 0; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = 1
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.film_transparent = True; s.world.use_nodes = True; s.world.cycles.sampling_method = 'NONE'   # A sampled black sky adds grain.
    for n in s.world.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs[1].default_value = 0
    for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'        # Glow is painted by ink(), so it must not add grain either.
    v = bpy.context.view_layer
    for p in ('diffuse_color', 'diffuse_direct', 'normal', 'z', 'emit', 'material_index', 'object_index'): setattr(v, 'use_pass_'+p, True)
    f = s.render.image_settings
    if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'; s.render.filepath = exr
    bpy.ops.render.render(write_still=True)

def read_passes(exr):
    import OpenEXR
    out = {}
    for part in OpenEXR.File(exr, separate_channels=True).parts:
        for k, c in part.channels.items(): a = k.split('.'); out.setdefault(a[-2], {})[a[-1]] = np.asarray(c.pixels, np.float32)
    def g(names, chans):
        for n in out:
            if n in names: return np.stack([out[n][c] for c in chans if c in out[n]], -1)
        raise KeyError((names, list(out)))
    return dict(col=g(('Diffuse Color', 'DiffCol'), 'RGB'), light=g(('Diffuse Direct', 'DiffDir'), 'RGB'), n=g(('Normal',), 'XYZ'),
        z=list(out[[k for k in out if k in ('Depth', 'Z')][0]].values())[0], emit=g(('Emission', 'Emit'), 'RGB'),
        mi=list(out[[k for k in out if k in ('Material Index', 'IndexMA')][0]].values())[0],
        oi=list(out[[k for k in out if k in ('Object Index', 'IndexOB')][0]].values())[0], a=out['Combined']['A'])

def _ss(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def ink(p, view, out_w, bg=((.72,.71,.68),(.60,.585,.56)), ambient=1.0, sun=1.40, ground_flat=True, fog=None, lines=True, px=None, glow=1.0, smooth=False):
    """Turns passes into the final picture. view is the camera's forward vector. Object id 0 is backdrop ground."""
    from PIL import Image
    from scipy import ndimage as ni
    H, W = p['z'].shape; ss = W/out_w; px = px or max(1., out_w/1920)
    col, n = p['col'], p['n']; L = p['light']
    if smooth:                                              # Many lamps leave grain, so average each surface with itself only.
        acc = np.zeros_like(L); tot = np.zeros(L.shape[:2], np.float32); lo = L/(1+L)
        for dy in range(-6, 7, 3):
            for dx in range(-6, 7, 3):
                sh = lambda a: np.roll(a, (dy, dx), (0, 1)); w = np.exp(-24*np.clip(1-(sh(n)*n).sum(-1), 0, 2))*(sh(p['oi']) == p['oi'])*np.exp(-(dx*dx+dy*dy)/40); acc += sh(lo)*w[..., None]; tot += w
        lo = acc/np.maximum(tot, 1e-6)[..., None]; L = lo/np.maximum(1-lo, 1e-3)
    lum = L.max(-1)
    v = -np.asarray(view, np.float32)
    det = col.mean(-1); det = det/(ni.uniform_filter(det, int(14*ss))+1e-4)-1        # Paint strokes nudge the light edge.
    q = np.zeros_like(lum); lj = np.where(lum > .02, lum+.10*np.clip(det, -1, 1), 0)
    for a, b, s in BANDS: q += s*_ss(lj, a, b)
    over = np.clip(lum-1.05, 0, 1.2)*.5
    hue = L/np.maximum(lum, 1e-4)[..., None]
    up = (n[..., 2:3]*.5+.5)
    amb = (np.array(SHADOW_GROUND)*(1-up)+np.array(SHADOW_SKY)*up)*ambient
    rgb = col*(amb+hue*((q+over)*sun)[..., None])
    rim = _ss(1-np.abs((n*v).sum(-1)), .62, .74)*np.clip(n[..., 2]*.7+.45, 0, 1)*(p['mi'] != 2)*(1-q*.8)
    rgb += (col*.9+.05)*np.array(RIM_RGB)*(rim*.55*min(1, ambient+.25))[..., None]
    gm = (p['mi'] == 3)|(p['emit'].max(-1) > .12)      # Glow slots, and glowing parts of an emission texture.
    rgb = np.where(gm[..., None], np.maximum(p['emit'], 0)*1.0+.06, rgb)
    alpha = np.clip(p['a'], 0, 1)
    yy = np.linspace(0, 1, H)[:, None, None]
    back = np.array(bg[0])*(1-yy)+np.array(bg[1])*yy; back = np.broadcast_to(back, rgb.shape).astype(np.float32)
    enc = lambda x: np.where(x <= .0031308, 12.92*x, 1.055*np.clip(x, 0, None)**(1/2.4)-.055)
    img = enc(np.clip(rgb/(1+np.clip(rgb-.8, 0, None)*.55), 0, 1)).astype(np.float32)
    gmask = (p['oi'] == 0)&(alpha > .5)
    if ground_flat:
        sh = 1-_ss(lum, .1, .2); sh = ni.gaussian_filter(sh, .8*ss)
        img = np.where(gmask[..., None], back*(1-sh[..., None]*np.array([.42, .44, .30])), img)
    img = img*alpha[..., None]+back*(1-alpha[..., None])
    z = np.where(alpha > .5, p['z'], 1e4)
    if fog:
        f = np.clip((z-fog[0])/(fog[1]-fog[0]), 0, 1)[..., None]*fog[3]; f = np.where((alpha > .5)[..., None], f, 0)
        img = img*(1-f)+np.array(fog[2])*f
    if lines:
        oi = np.where(alpha > .5, p['oi'], 0)
        flat = p['mi'] == 2
        def edges(a, thr):
            e = np.zeros((H, W), bool)
            e[:, 1:] |= thr(a[:, 1:], a[:, :-1]); e[1:] |= thr(a[1:], a[:-1]); return e
        sil = edges(oi, lambda a, b: a != b)
        lz = 1/z                                                # 1/z is linear across a flat plane.
        d2 = np.zeros((H, W), np.float32)
        d2[:, 1:-1] = np.maximum(d2[:, 1:-1], np.abs(lz[:, 2:]+lz[:, :-2]-2*lz[:, 1:-1])); d2[1:-1] = np.maximum(d2[1:-1], np.abs(lz[2:]+lz[:-2]-2*lz[1:-1]))
        rel = d2/lz
        obj = oi > 0
        zmed = np.median(z[obj]) if obj.any() else 1
        dep = (rel*z > .16*max(.25, min(3, zmed/14)))&obj&~sil
        big = dep&(rel*z > .7)
        nd = np.zeros((H, W), np.float32)
        nd[:, 1:] = 1-(n[:, 1:]*n[:, :-1]).sum(-1); nd[1:] = np.maximum(nd[1:], 1-(n[1:]*n[:-1]).sum(-1))
        cre = ((nd > .30)&~flat | (dep&~flat) | (rel*z > .45)&flat)&obj
        lab, k = ni.label(cre, np.ones((3, 3)))                 # Drop specks so the ink stays clean.
        if k: cnt = np.bincount(lab.ravel()); cre = cre&(cnt[lab] > 14*ss)
        def thick(m, w):
            d = ni.distance_transform_edt(~m); return np.clip(w*ss/2-d+.5, 0, 1)
        far = np.clip(1.25-.25*z/zmed, .45, 1) if fog else 1
        ln = np.maximum(thick(sil|big, SILHOUETTE_PX*px)*1.0, thick(cre, CREASE_PX*px)*.85)*far
        own = ni.minimum_filter(enc(np.clip(col, 0, 1)), (3, 3, 1)); own = own*np.where(obj, 1, 0)[..., None]*.45
        ln = ln[..., None]; img = img*(1-ln)+(np.array(LINE_RGB)/255*(1-LINE_TINT)+own*LINE_TINT)*ln
    if glow and gm.any():
        g = (np.where(gm[..., None], img, 0)); s4 = max(1, int(4*ss)); sm = g[::s4, ::s4]
        b = sum(ni.gaussian_filter(sm, (r*px, r*px, 0))*w for r, w in ((2, .5), (6, .7), (16, .9)))
        b = np.stack([ni.zoom(b[..., c], (H/b.shape[0], W/b.shape[1]), order=1) for c in range(3)], -1)[:H, :W]
        img = 1-(1-np.clip(img, 0, 1))*(1-np.clip(b*glow, 0, 1))
    im = Image.fromarray((np.clip(img, 0, 1)*255+.5).astype(np.uint8))
    return im.resize((out_w, round(H/ss)), Image.LANCZOS)
