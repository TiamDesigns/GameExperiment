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
 'wood':      ('38241f','6e4a34','aa7c54','grain',.2,None),  'wooddark':  ('2a1c1a','503629','86634a','grain',.2,None),
 'woodpale':  ('6b5148','a58465','d6b88a','grain',.2,None),  'woodred':   ('541a26','942f30','cf5a40','grain',.2,None),
 'woodteal':  ('163f4a','2b7175','6bada0','grain',.2,None),
 'bark':      ('33241e','6a4d39','a88460','grain',.26,None),  'barkpale':  ('5c5048','97887a','d2c2a6','grain',.26,None),
 'barkblack': ('231c22','463938','7e6a5c','grain',.26,None),
 'tilered':   ('5d2430','a3473a','dd7c50','shingle',.52,None),'tileteal':  ('123f50','25787f','66b8a6','shingle',.52,None),
 'tileslate': ('222a48','4b608e','9db0d0','shingle',.52,None), 'tilejade':('24443c','48775a','8db07c','shingle',.52,None),'tilegold':  ('6e3c22','b07a34','dcb05a','shingle',.52,None),
 'thatch':    ('6f4a35','b18349','e3bd72','grain',.1,None),
 'domeblue':  ('17456b','2583a0','7dd0c4','blocks',.38,None), 'trimgold':  ('74431f','c0842f','f5cf70','none',1,None),
 'iron':      ('1f2030','3f4256','7c8296','none',1,None),     'rust':      ('4b2428','8f4a32','cf8048','none',1,None),
 'steel':     ('3a4250','828d99','ccd3d8','none',1,None),     'irondark':  ('1b1b28','333647','6a7084','none',1,None),
 'copper':    ('1c5350','3f8f80','93cdb0','none',1,None),
 'clothred':  ('5c1830','a82f3c','e2684f','weave',.5,None),   'clothteal': ('14424f','24808a','70c2b0','weave',.5,None),
 'clothgold': ('8a4a20','d59132','f7d272','weave',.5,None),   'clothcream':('6f5b55','a48b72','c2a988','weave',.5,None),
 'clothviolet':('3a2358','6b4794','a884c4','weave',.5,None),
 'clay':      ('6d3030','b45c42','e59a6a','none',1,None),     'glaze':     ('173a66','2b6fa0','84c4d0','none',1,None),
 'mossrock':  ('474852','7d7c78','b4aea0','none',1,'76854a'), 'ruin':    ('4f4d4c','827c72','aea593','none',1,None),
 'brick':     ('5b2c2c','9c5040','cc8060','blocks',.36,None),  'brass':     ('5e3a22','a8783a','e8c06a','none',1,None),
 'pipe':      ('4d2622','96553a','dc9460','none',1,None),      'leafteal':  ('16383c','2f6a5e','7fae7c','none',1,None),
 'fernteal':  ('174a52','2f8c88','8fd8c0','none',1,None),
 'leaf':      ('1f3b3a','44703f','a3b455','none',1,None),     'leafdry':   ('4c4a34','8a8a4a','cfc67a','none',1,None),
 'sage':      ('3c5560','74938a','bccfb0','none',1,None),     'pine':      ('12303a','25594f','6a9a62','none',1,None),
 'cypress':   ('122c33','234c42','578052','none',1,None),     'palm':      ('27453a','5a8444','b9c45c','none',1,None),
 'blossom':   ('7c3263','cf6b8d','f9c0bd','none',1,None),     'maple':     ('66202c','bd4630','f29a48','none',1,None),
 'cactus':    ('1d4543','3f7a5c','98bf78','none',1,None),     'agave':     ('264c5a','4f8b8a','add3b0','none',1,None),
 'bamboo':    ('3e5a30','7b9a45','cbd277','none',1,None),     'grass':     ('6c5a35','b0944f','e7d288','none',1,None),
 'mushcream': ('8f7a72','d9c2a4','fbeccb','none',1,None),    'mushghost': ('2f5c68','78aaa8','d4ebe2','none',1,None),
 'mushcap':   ('43206a','8444a0','d98cc4','none',1,None),     'mushstem':  ('6a5f82','a99db0','e4d9cf','none',1,None),
 'petal':     ('8c2a4a','e0584f','fbb25e','none',1,None),     'water':     ('123f5e','23809a','80d3cc','none',1,None),
 'roofmetal':('232f3c','465866','8b9ea6','none',1,None),    'ticket':    ('8a5a34','d6a860','f8e2a4','none',1,None),
 'willow':    ('3f4a2c','838a3e','d8c862','none',1,None),    'ember':     ('5a2430','a8562f','eda650','none',1,None),
 # Wild places. Rocks here are calmer than the town's: broad planes, few marks.
 'wildrock':  ('43414f','807d85','c4bfba','none',1,None),     'frostrock': ('3a4256','6d7688','aeb6c2','none',1,'e8f0fa'),  'greenrock': ('3a3d44','72736f','b0ab9c','none',1,'7f9440'),
 'warmrock':  ('5a3d36','9a7258','d6b08a','none',1,None),     'basalt':    ('1d1d28','3e3f4e','7a7c8c','none',1,None),      'flatrock':  ('444858','7f8490','c0c0c0','none',1,None),
 'termite':   ('6a3626','a8603c','d99a66','none',1,None),
 'barkspruce':('2e211f','624636','9c785c','grain',.22,None),  'barkpine':  ('4a2a20','9a5836','d8935c','grain',.30,None),   'barkbeech': ('4a4a50','85837f','bdb8ac','none',1,None),
 'barkbirch': ('8f8a90','ddd7ce','fbf6ec','birch',1,None),    'barkjungle':('3c342e','7d6a55','b7a283','grain',.30,None),   'barkmoss':  ('33241e','6a4d39','a88460','grain',.26,'76893c'),
 'woodend':   ('6b452c','b98a58','ecc890','rings',.07,None),  'snow':      ('7893c4','b4c7e2','e6eef7','frost',1,None),     'ice':       ('2f7da8','86cbe2','e6fafd','frost',1,None),
 'mushorange':('8a3414','dd7a2a','ffc060','none',1,None),     'crystalblue':('24407e','4f9ad8','c0f0fc','none',1,None),     'crystalviolet':('3c2a80','8a62cc','e2b8f6','none',1,None),
 'soil':      ('5b3a3a','94614a','c99868','none',1,None),     'ground':    ('a5674a','cc9058','e6b57a','none',1,None),
}
FOLIAGE = {'willow','ember','leafteal','fernteal','leaf','leafdry','sage','pine','cypress','palm','blossom','maple','grass','petal','bamboo'}
GLOWS = {'glowberry':('ff8a2c',.8),'glowamber':('ffb347',1.0),'glowteal':('5fe6f0',1.0),'glowdim':('3b8f9c',.45),'glowdimviolet':('7d5a9c',.45),'glowviolet':('c58bff',1.0),'glowmist':('2b9fb0',.8),'glowfire':('ff7a32',1.0),'glowwindow':('f2b765',.9),'glowlamp':('ffdc98',1.0),'glowember':('e0561e',.8)}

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

CLEAN = {'mushcream', 'mushghost', 'wildrock', 'frostrock', 'greenrock', 'warmrock', 'basalt', 'flatrock', 'termite', 'mushorange', 'crystalblue', 'crystalviolet', 'barkbeech'}
CALMER = {'snow': 1.3, 'ice': 1.3, 'mushorange': 1.3, 'crystalblue': 1.3, 'crystalviolet': 1.3, 'sandstone': .80, 'maple': .74, 'clay': .84, 'adobe': .88, 'tilered': .90, 'tileteal': .88}
def calm(h, k=1.0):
    """Palette colour with the environment's saturation limit applied."""
    import colorsys
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; g = .3*c[0]+.59*c[1]+.11*c[2]
    return hexlin('%02x%02x%02x' % tuple(int(255*min(1, max(0, g+(x-g)*SATURATION*k))) for x in c))

# How each paint behaves as metal: (metal, roughness). Everything else is 0 metal, 0.95 rough.
# Same rule as the train: brass and copper 1.0, iron and steel about 0.5.
METAL = {'brass': (1.0, .42), 'trimgold': (1.0, .36), 'pipe': (1.0, .48), 'copper': (.5, .66), 'iron': (.5, .74), 'steel': (.5, .6), 'irondark': (.5, .74), 'rust': (.35, .85), 'roofmetal': (.55, .62)}
# The train's own bronze, gold and copper, from deep shade to polished edge.
SHINY = {'brass': ('33211a', '5e3f24', '8a5f30', 'b5824a', 'e6bc7a'), 'trimgold': ('2e1d16', '553718', '7e5626', 'b98439', 'f2cd80'), 'pipe': ('30211c', '543a28', '7a5736', 'a87a4a', 'deb47e'), 'copper': ('1d2a2a', '35524c', '5a7a68', '86a487', 'cfd3a4')}
RENDERED = {'adobe', 'plaster', 'whitewash', 'redwall', 'clay'}

def paint_material(name, size=2.0):
    """Hand-painted colour as an emission shader, ready to bake. size is the asset's height in metres.
    The nodes named PAINT and ORM hold the colour and the metal map; wire() picks one."""
    import bpy
    key = f'P_{name}_{size:.1f}'
    if key in bpy.data.materials: return bpy.data.materials[key]
    d, md, l, pat, ps, dust = PAINTS[name]
    d, md, l = [(*calm(x, CALMER.get(name, 1)), 1) for x in (d, md, l)]
    mat = bpy.data.materials.new(key); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); N = _N(nt); C = lambda h: (*hexlin(h), 1)
    pos = N.new('ShaderNodeTexCoord').outputs['Object']; geo = N.new('ShaderNodeNewGeometry'); nor = geo.outputs['Normal']
    attr = lambda a: N.new('ShaderNodeAttribute', attribute_name=a).outputs['Fac']
    def sep(v): n = N.new('ShaderNodeSeparateXYZ'); N.set(n.inputs[0], v); return n.outputs
    def noise(v, scale, detail=2, rough=.5, out=0):
        n = N.new('ShaderNodeTexNoise'); N.set(n.inputs['Vector'], v); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; return n.outputs[out]
    mul = lambda a, b: N.m('MULTIPLY', a, b); add = lambda a, b: N.m('ADD', a, b); off = lambda v, o: N.vm('ADD', v, o)
    k = max(.35, min(1.6, size/3))                   # Brush size grows slowly with the asset.
    nzc = noise(pos, 2.2/k, 2, .5, 1)
    def scaled(v, f): n = N.new('ShaderNodeVectorMath', operation='SCALE'); N.set(n.inputs[0], v); n.inputs['Scale'].default_value = f; return n.outputs[0]
    warp = N.vm('ADD', pos, scaled(nzc, .5*k))
    def pv(scale, squash):
        v = N.new('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); v.inputs['Smoothness'].default_value = .12
        N.set(v.inputs['Vector'], N.vm('MULTIPLY', warp, squash)); v.inputs['Scale'].default_value = scale
        c = N.new('ShaderNodeSeparateColor'); N.set(c.inputs[0], v.outputs['Color']); return c.outputs[0]
    p1, p2, p3 = pv(1.1/k, (1, 1, .55)), pv(min(5, 3.2/k), (1, .8, .45)), pv(min(8, 7/k), (.6, 1, .7))
    rnd, grad = attr('rnd'), attr('grad')
    an = N.new('ShaderNodeVectorMath', operation='ABSOLUTE'); N.set(an.inputs[0], nor); ax = sep(an.outputs[0]); nz = sep(nor)[2]
    side = N.m('GREATER_THAN', ax[1], ax[0]); along = lambda f, q: N.mix(side, N.vm('MULTIPLY', pos, (q, f, q)), N.vm('MULTIPLY', pos, (f, q, q)))       # Streaks run down the face.
    # A rounded normal: where it leaves the true one, there is an edge.
    bev = N.new('ShaderNodeBevel', samples=4); bev.inputs['Radius'].default_value = max(.012, min(.05, .012*size)); bd = N.new('ShaderNodeVectorMath', operation='DISTANCE'); N.set(bd.inputs[0], bev.outputs[0]); N.set(bd.inputs[1], nor); bd = bd.outputs['Value']
    tight = N.new('ShaderNodeAmbientOcclusion', samples=3); tight.inputs['Distance'].default_value = .07; tight = tight.outputs['AO']
    edge = mul(N.step(bd, .12, .42), N.step(tight, .55, .85))
    m0, r0 = METAL.get(name, (0., .95)); ink = C('2a1a34')
    if name in SHINY:
        # The train's metal: light that follows the shape and breaks into brush strokes, tarnish in patches, bright worn edges.
        q = SHINY[name]; sm = noise(along(2.4, .9), 1.9, 4, .65); L_ = N.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); N.set(L_.inputs[0], nor); L_.inputs[1].default_value = (-.40, -.48, .78)
        t = add(add(mul(L_.outputs['Value'], .34), .235), add(mul(N.m('SUBTRACT', sm, .5), .7), mul(N.m('SUBTRACT', rnd, .5), .12)))
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .08, C(q[0]); e[1].position, e[1].color = .92, C(q[4])
        for p_, c in ((.3, q[1]), (.52, q[2]), (.73, q[3])): e.new(p_).color = C(c)
        N.set(r.inputs[0], t); col = r.outputs[0]
        tn = N.step(noise(pos, 2.1, 4), .56, .64); col = N.mix(mul(tn, .60), col, C('4c3820'))
        vg = N.step(add(noise(off(pos, (9, 4, 2)), 2.6, 4, .6), mul(N.m('SUBTRACT', 1., tight), .16)), .62, .68); col = N.mix(mul(vg, .55), col, C('4f7566' if name != 'trimgold' else '5d6a48'))   # Green where water sits.
        sc = noise(along(9., 1.6), 2.2, 2); col = N.mix(mul(N.step(sc, .62, .68), .45), col, C(q[4]))
        col = N.mix(mul(N.step(mul(nz, -1.), .05, .9), .55), col, C(q[0]))
        col = N.mix(mul(edge, .80), col, N.mix(N.step(nz, -.2, .3), C('5a3a1e'), C('f8dca0')))
        dirt = add(mul(tn, .22), mul(vg, .30)); rough = N.m('SUBTRACT', add(r0, dirt), mul(edge, .16), clamp=True); metal = N.m('SUBTRACT', m0, mul(vg, .45), clamp=True)
    elif pat == 'frost':
        # Snow and ice stay clean: soft blue in the shade, white on top. Ice adds planes of depth and thin white cracks.
        icy = name == 'ice'; sun = N.step(nz, -.15, .85)
        t = add(mul(sun, .46), add(mul(N.m('SUBTRACT', p1, .5), .46 if icy else .12), add(mul(N.m('SUBTRACT', p2, .5), .20 if icy else .07), .30 if icy else .42)))
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .10, d; e[1].position, e[1].color = .92, l; e.new(.50).color = md; N.set(r.inputs[0], t); col = r.outputs[0]; white = (1., 1., 1., 1)
        if icy:
            for sc, w, o, k_ in ((.55, .012, (0, 0, 0), .90), (1.5, .010, (4, 2, 7), .55)):
                v = N.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'], off(warp, o)); v.inputs['Scale'].default_value = sc/k; gate = 1. if sc < 1 else N.step(noise(off(pos, (3, 8, 1)), .8/k, 1), .46, .56)
                col = N.mix(mul(mul(N.step(v.outputs['Distance'], w*2.4, w), gate), k_), col, white)
            st = noise(along(3.4/k, .7/k), 1.0, 2); col = N.mix(mul(N.step(st, .60, .66), .35), col, l)
        else: col = N.mix(mul(N.step(noise(pos, 26., 1), .70, .74), .5), col, white)
        col = N.mix(mul(edge, .90 if icy else .55), col, white if icy else C('f4f8fd')); metal, rough = 0., r0
    else:
        q_ = .62 if name in CLEAN else 1.
        t = add(mul(p1, .34), add(mul(p2, .30*q_), mul(p3, .14*q_*q_)))
        if name in CLEAN: t = add(t, .39*(1-q_)*.6+.08); t = add(t, mul(N.m('SUBTRACT', nz, .2), .20))
        t = add(t, mul(N.m('SUBTRACT', rnd, .5), .30)); t = add(t, mul(N.m('SUBTRACT', grad, .45), .52))
        crack = None; lit = None; tile = None
        uv = N.new('ShaderNodeUVMap', uv_map='puv').outputs[0]; uvw = N.vm('ADD', uv, scaled(N.vm('SUBTRACT', nzc, (.5, .5, .5)), .09))
        def brick(m, sm):
            b = N.new('ShaderNodeTexBrick', offset=.5); N.set(b.inputs['Vector'], uvw)
            for a, v in {'Scale': 1, 'Bias': 0, 'Mortar Size': m, 'Mortar Smooth': sm, 'Brick Width': ps*(1.9 if pat == 'blocks' else .85), 'Row Height': ps}.items(): b.inputs[a].default_value = v
            b.inputs['Color1'].default_value = (0, 0, 0, 1); b.inputs['Color2'].default_value = (1, 1, 1, 1); b.inputs['Mortar'].default_value = (.5,)*3+(1,); return b
        if pat in ('blocks', 'shingle'):
            b = brick(ps*.05, .4); tile = b.outputs['Color']; crack = b.outputs['Fac']; t = add(t, mul(N.m('SUBTRACT', tile, .5), .50 if pat == 'blocks' else .66))
            if pat == 'shingle':                     # Each slate darkens under the row above, and its lower lip catches light.
                fy = N.m('FRACT', N.m('DIVIDE', sep(uvw)[1], ps)); t = add(t, mul(N.m('SUBTRACT', .5, fy), .55)); lit = mul(N.step(fy, .34, .16), N.m('SUBTRACT', 1., crack))
                st = noise(N.vm('MULTIPLY', uvw, (6, 1.6, 1)), 1.4, 2); t = add(t, mul(N.m('SUBTRACT', N.step(st, .4, .6), .5), .10))
            else: w = brick(ps*.17, .9); lit = mul(N.step(w.outputs['Fac'], .15, .75), N.m('SUBTRACT', 1., N.step(crack, .0, .5)))
        elif pat in ('grain', 'weave'):
            g = noise(N.vm('MULTIPLY', uvw, (.9, .9/ps, 1)), 1, 1)
            if pat == 'grain':
                t = add(t, mul(N.m('SUBTRACT', N.step(g, .38, .62), .5), .34)); fine = noise(N.vm('MULTIPLY', uvw, (1.3, 4.2/ps, 1)), 1, 3, .6)
                t = add(t, mul(N.m('SUBTRACT', fine, .5), .75)); crack = add(mul(N.step(g, .36, .31), .55), mul(N.step(fine, .36, .30), .60)); lit = mul(N.step(fine, .62, .70), .8)
            else: t = add(t, mul(N.m('SUBTRACT', g, .5), .4))
        elif pat == 'birch':                         # Dark dashes that run around the trunk.
            g = noise(N.vm('MULTIPLY', uvw, (7., 1.1, 1)), 1, 2); crack = mul(N.step(g, .56, .60), 1.); q = noise(off(pos, (1, 5, 2)), 1.6, 2); crack = add(crack, mul(mul(N.step(q, .62, .66), N.step(grad, .5, .1)), .8))
        elif pat == 'rings':
            g = N.new('ShaderNodeVectorMath', operation='LENGTH'); N.set(g.inputs[0], uvw); w_ = N.m('SINE', N.m('DIVIDE', g.outputs['Value'], ps/6.28)); t = add(t, mul(w_, .16)); crack = mul(N.step(w_, -.80, -.97), .5)
        elif pat == 'strata':
            g = N.new('ShaderNodeTexNoise', noise_dimensions='1D'); N.set(g.inputs['W'], N.m('DIVIDE', sep(warp)[2], ps*k)); g.inputs['Scale'].default_value = 1.3; g.inputs['Detail'].default_value = 1
            t = add(t, mul(N.m('SUBTRACT', N.step(g.outputs[0], .40, .60), .5), .36))
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        e[0].position, e[0].color = .12, d; e[1].position, e[1].color = .95, l; m_ = e.new(.50); m_.color = md
        N.set(r.inputs[0], t); col = r.outputs[0]; pale = tuple(min(1, x*1.22+.03) for x in l[:3])+(1,)
        if tile is not None:                         # Some stones and slates lean cool, some warm.
            q = noise(N.vm('ADD', N.vm('MULTIPLY', scaled(uvw, 1/ps), (.5, 1, 1)), (0, 0, 0)), .9, 0); col = N.mix(mul(N.step(q, .52, .62), .30), col, C('5d6f86'), 'SOFT_LIGHT'); col = N.mix(mul(N.step(q, .46, .36), .35), col, C('b0713c'), 'SOFT_LIGHT')
        if dust: col = N.mix(N.step(add(nz, mul(N.m('SUBTRACT', p2, .5), .35)), .66, .80, 0, .72), col, (*calm(dust), 1))
        if lit is not None: col = N.mix(mul(lit, .42), col, pale)
        if crack is not None: col = N.mix(mul(crack, .32 if name == 'paving' else .62), col, ink)
        wide = min(1., max(.35, size/5))             # Small props get smaller stains.
        if name in RENDERED or pat == 'blocks':
            run = noise(along(2.2/wide, .34/wide), 1.2, 3, .6); col = N.mix(mul(N.step(run, .53, .66), .46 if name in RENDERED else .30), col, tuple(x*.55 for x in d[:3])+(1,))
            v = N.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); N.set(v.inputs['Vector'], N.vm('ADD', scaled(warp, 1), scaled(noise(pos, 4/wide, 2, .5, 1), .25*wide))); v.inputs['Scale'].default_value = .9/wide
            gate = N.step(noise(off(pos, (3, 8, 1)), .7/wide, 1), .50, .58); col = N.mix(mul(mul(N.step(v.outputs['Distance'], .022, .008), gate), .62), col, ink)
        if name in RENDERED:                         # Render that has fallen off shows dark brick with a pale broken lip.
            ch = add(noise(off(pos, (5, 1, 7)), 1.0/wide, 4, .55), mul(N.m('SUBTRACT', 1., N.step(grad, .0, .30)), .07)); col = N.mix(mul(mul(N.step(ch, .615, .625), N.step(ch, .650, .640)), .55), col, pale); col = N.mix(mul(N.step(ch, .640, .648), .72), col, C('6e4a3c'))
        if pat == 'shingle': col = N.mix(mul(N.step(noise(off(pos, (2, 6, 3)), .9, 4, .6), .60, .68), .45), col, C('5f6b45'))     # Lichen.
        if pat == 'blocks' and size > 1.2: col = N.mix(mul(N.step(add(noise(off(pos, (2, 6, 3)), 1.1, 4, .6), mul(N.m('SUBTRACT', 1., N.step(grad, 0., .22)), .12)), .62, .70), .42), col, C('5d6844'))
        if m0:                                       # Iron: worn blue steel, rust runs and scratches, as on the train's hull.
            crowd = mul(N.m('SUBTRACT', 1., tight), .16); cn = noise(off(pos, (7.1, 3.3, 9.2)), 1.3, 3); col = N.mix(mul(N.step(cn, .5, .64), .40), col, C('596a70'))
            rn = add(noise(along(3.4, .5), 1.5, 4, .62), crowd); col = N.mix(mul(N.step(rn, .55, .62), .70), col, C('66401f')); col = N.mix(mul(N.step(rn, .63, .68), .85), col, C('a0602f'))
            sc = noise(along(9., .9), 1.8, 2); col = N.mix(mul(mul(N.step(sc, .6, .66), N.step(noise(pos, .9, 1), .48, .6)), .5), col, C('9a9f9c')); metal = N.m('SUBTRACT', m0, mul(N.step(rn, .55, .62), .30), clamp=True); rough = N.m('SUBTRACT', add(r0, mul(N.step(rn, .55, .62), .2)), mul(edge, .25), clamp=True)
        else: metal, rough = 0., r0
        # Tops catch warm light and undersides fall to violet, then worn, broken edges.
        col = N.mix(mul(N.step(nz, .45, .95), .16), col, pale); col = N.mix(mul(N.step(mul(nz, -1.), .05, .9), .50), col, C('241a36'))
        col = N.mix(mul(edge, N.step(p2, .25, .55, .30, .85)), col, pale)
    ao = N.new('ShaderNodeAmbientOcclusion', samples=3); ao.inputs['Distance'].default_value = min(.9, .16*size+.05)
    shade = N.step(add(ao.outputs['AO'], mul(N.m('SUBTRACT', p3, .5), .25)), .15, .82, .66, 0)
    cold = pat == 'frost'; col = N.mix(shade, col, C('7f9cd0' if cold else '3a2350'), 'MULTIPLY'); col = N.mix(mul(N.m('SUBTRACT', 1., N.step(tight, .40, .78)), .62), col, C('4a6fa4' if cold else '1a1220'))
    em = N.new('ShaderNodeEmission', name='PAINT'); N.set(em.inputs[0], col)
    cc = N.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = 1; N.set(cc.inputs[1], rough); N.set(cc.inputs[2], metal); eo = N.new('ShaderNodeEmission', name='ORM'); N.set(eo.inputs[0], cc.outputs[0])
    nt.links.new(em.outputs[0], N.new('ShaderNodeOutputMaterial', name='OUT').inputs[0])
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

def brush(im, r=3, keep=.35):
    """Kuwahara filter: flat dabs with crisp borders and no bake noise. keep leaves some of the finer strokes in."""
    import cv2
    im = cv2.medianBlur(im, 3); H = im.shape[0]; res = np.empty_like(im); band = 512; pad = 2*r+2
    for y in range(0, H, band):
        y0, y1 = max(0, y-pad), min(H, y+band+pad); f = im[y0:y1].astype(np.float32); g = f @ np.float32([.11, .59, .3]); m, v = cv2.blur(f, (r+1, r+1)), cv2.blur(g*g, (r+1, r+1))-cv2.blur(g, (r+1, r+1))**2
        best = np.full(g.shape, 1e9, np.float32); o = f.copy(); h = r//2+r % 2
        for dy in (-h, h):
            for dx in (-h, h): mv, vv = np.roll(m, (dy, dx), (0, 1)), np.roll(v, (dy, dx), (0, 1)); q = vv < best; best[q] = vv[q]; o[q] = mv[q]
        o = o*(1-keep)+f*keep; res[y:y+band] = np.clip(o[y-y0:y-y0+min(band, H-y)], 0, 255).astype(np.uint8)
    return res

def bake_paint(obj, png, size=1024, samples=6):
    """Bakes the colour of every paint slot into T_x_D.png and, if anything is metal, the metal map into T_x_ORM.png at half size."""
    import bpy, cv2
    s = _cycles(samples); s.render.bake.margin = max(4, size//256); s.render.bake.use_clear = True
    me = obj.data; me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True; stem = os.path.splitext(os.path.basename(png))[0]
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj; out = []
    for tag in ('PAINT', 'ORM') if any(m.name[2:].rsplit('_', 1)[0] in METAL for m in me.materials) else ('PAINT',):
        px = size if tag == 'PAINT' else size//2; img = bpy.data.images.new(stem if tag == 'PAINT' else stem[:-1]+'ORM', px, px); path = png if tag == 'PAINT' else png[:-5]+'ORM.png'
        if tag == 'ORM': img.colorspace_settings.name = 'Non-Color'; s.cycles.samples = 1
        for m in me.materials:
            T = m.node_tree; n = T.nodes.get('IMG') or T.nodes.new('ShaderNodeTexImage'); n.name = 'IMG'; n.image = img; T.nodes.active = n; T.links.new(T.nodes[tag].outputs[0], T.nodes['OUT'].inputs[0])
        bpy.ops.object.bake(type='EMIT'); img.filepath_raw = path; img.file_format = 'PNG'; img.save(); a = cv2.imread(path)
        cv2.imwrite(path, brush(a) if tag == 'PAINT' else cv2.medianBlur(a, 3)); img.source = 'FILE'; img.filepath = path; img.reload(); out.append(img)
    return out+[None]*(2-len(out))

def leaves_material(img):
    """Shared by every plant: painted cards cut out by the texture, tinted by vertex colours."""
    import bpy
    m = final_material('M_Env_Leaves', None, 2); T = m.node_tree; b = T.nodes['Principled BSDF']; t = T.nodes.new('ShaderNodeTexImage'); t.image = img; c = T.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; x = T.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
    T.links.new(t.outputs[0], x.inputs[6]); T.links.new(c.outputs[0], x.inputs[7]); T.links.new(x.outputs[2], b.inputs['Base Color']); g = T.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .4; T.links.new(t.outputs[1], g.inputs[0]); T.links.new(g.outputs[0], b.inputs['Alpha']); return m

def glow_texture_material(name, img):
    m = final_material(name, img, 3); b = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; return m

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
