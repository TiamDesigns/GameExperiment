"""Writes the ice effects as Effekseer projects and exports them for Godot.
Usage, from this folder: python3 make_effects.py PATH_TO_EFFEKSEER_TOOL   (Effekseer 1.80.8; its editor opens the .efkproj files too)
Times are in frames at 60 a second and sizes in metres. The train runs towards -Z, and the hit is at the middle of the effect.
Sprites follow the emitter, because the game carries it forward with the train and lets it fall behind."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
def xml(d):
    if isinstance(d, dict): return ''.join(f'<{k}>{xml(v)}</{k}>' for k, v in d.items())
    return ''.join(map(xml, d)) if isinstance(d, list) else str(d)
def rnd(lo, hi=None):
    hi = lo if hi is None else hi; return {'Center': (lo+hi)/2, 'Max': hi, 'Min': lo, 'DrawnAs': 1}
def vec(x, y, z): return {k: rnd(*(v if isinstance(v, tuple) else (v,))) for k, v in zip('XYZ', (x, y, z))}
def col(c): return {**{k: rnd(v) for k, v in zip('RGBA', c)}, 'DrawnAs': 1}
def whole(d): return {k: int(v) for k, v in d.items()}
def layer(name, tex, cell, frames, count, life, pos, vel, acc, size0, size1, c0, c1, add=False, spin=(0, 0), fade=(0, 10), flat=False, turn=(0, 360), every=0.0, wait=0, order=0, wide=1.0, ease=0, on_top=False):
    """One layer of sprites. every is the frames between two sprites, so 0 sends all of them at once. flat lays them on the ground.
    ease above 0 grows fast and then slows down. on_top draws over the ice, for flashes."""
    three = lambda s: vec(tuple(wide*v for v in s), s, s)
    return {'Name': name,
     'CommonValues': {'MaxGeneration': {'Value': count, 'Infinite': 'False'}, 'LocationEffectType': 2, 'RotationEffectType': 1, 'ScaleEffectType': 1,
        'Life': whole(rnd(*life)), 'Generation': {'GenerationTime': rnd(max(every, .0001)), 'GenerationTimeOffset': rnd(wait)}},
     'LocationValues': {'Type': 1, 'PVA': {'Location': vec(*pos), 'Velocity': vec(*vel), 'Acceleration': vec(*acc)}},
     'RotationValues': {'Type': 1, 'PVA': {'Rotation': vec(90, turn, 0) if flat else vec(0, 0, turn), 'Velocity': vec(0, spin, 0) if flat else vec(0, 0, spin), 'Acceleration': vec(0, 0, 0)}},
     'ScalingValues': {'Type': 2, 'Easing': {'Start': three(size0), 'End': three(size1), 'StartSpeed': ease, 'EndSpeed': 0}},
     'RendererCommonValues': {'ColorTexture': f'../Texture/{tex}.png', 'Filter': 1, 'Wrap': 1, 'AlphaBlend': 2 if add else 1, 'ZTest': 'False' if on_top else 'True', 'FadeInType': 1, 'FadeIn': {'Frame': fade[0]}, 'FadeOutType': 1, 'FadeOut': {'Frame': fade[1]},
        'UV': 2, 'UVAnimation': {'AnimationParams': {'Start': {'X': 0, 'Y': 0}, 'Size': {'X': cell[0], 'Y': cell[1]}, 'FrameLength': {'Value': 100000, 'Infinite': 'True'}, 'FrameCountX': frames[0], 'FrameCountY': frames[1], 'LoopType': 1, 'StartSheet': whole(rnd(0, frames[0]*frames[1]-1))}}},
     'DepthValues': {'DrawingPriority': order},
     'DrawingValues': {'Type': 2, 'ColorAll': {'Type': 2, 'Easing': {'Start': col(c0), 'End': col(c1), 'StartSpeed': 0, 'EndSpeed': 0}}, 'Sprite': {'Billboard': 2 if flat else 3}}}
def save(name, layers):
    p = f'{HERE}/{name}.efkproj'
    body = xml({'Root': {'Name': 'Root', 'Children': [{'Node': n} for n in layers]}, 'ToolVersion': '1.80.8', 'Version': 3, 'StartFrame': 0, 'EndFrame': 240, 'IsLoop': 'False'})
    open(p, 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="utf-8"?>\n<EffekseerProject>{body}</EffekseerProject>\n')
    out = f'{OUT}/{name}.efkefc'
    if os.path.exists(out): os.remove(out)
    subprocess.run([sys.argv[1], '-cui', '-in', p, '-o', out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(name, os.path.getsize(out) if os.path.exists(out) else 'FAILED')
G = -.0030          # Gravity in metres a frame, every frame.
W = (255, 255, 255)
CHIP = ('T_IceChip', (128, 128), (4, 1)); SNOW = ('T_IceSnow', (256, 256), (4, 1)); FLAT = ('T_IceFlat', (256, 256), (4, 1))
GLINT = ('T_IceGlint', (128, 128), (1, 1)); RING = ('T_IceRing', (512, 512), (1, 1)); STAR = ('T_IceStar', (512, 512), (1, 1)); WISP = ('T_IceWisp', (512, 128), (1, 4))
SIDES = (('R', 1), ('L', -1))
def aside(s, lo, hi): return (min(s*lo, s*hi), max(s*lo, s*hi))
def chips(n, reach, up, size, life=(35, 60), **k): return layer('Chips', *CHIP, n, life, ((-3, 3), (.4, 3), (-.6, .6)), ((-reach, reach), (up*.3, up), (-.06, .10)), (0, G, 0), size, tuple(s*.8 for s in size), W+(255,), W+(255,), spin=(-14, 14), fade=(0, 8), order=3, **k)
def powder(s, n, out, up, s0, s1, a, life, order=1, z=(-.02, .10), name='Powder', every=0.0, tex=SNOW, tint=W, wait=0):
    return layer(name+('R' if s > 0 else 'L'), *tex, n, life, (aside(s, .4, 3.2), (.2, 1.6), (-2.2, .6)), (aside(s, *out), up, z), (aside(s, -.0016, -.0008), -.0005, 0), s0, s1, tint+(a,), tint+(0,), spin=(-.8, .8), fade=(2, 26), order=order, every=every, ease=20, wait=wait)

save('FX_IceChunks', [chips(46, .17, .16, (.16, .46))]
     + [powder(s, 14, (.04, .15), (.005, .045), (1.1, 1.9), (3.0, 4.8), 205, (38, 66)) for _, s in SIDES])
save('FX_IceGlass', [chips(170, .27, .22, (.10, .40), life=(32, 66)),
     layer('Glints', *GLINT, 70, (16, 44), ((-4, 4), (.6, 4.2), (-1.5, 1.5)), ((-.20, .20), (.03, .15), (-.08, .08)), (0, G*.6, 0), (.9, 2.4), (.05, .3), W+(255,), (150, 230, 255, 160), add=True, spin=(-3, 3), fade=(2, 10), turn=(-10, 10), every=.35, order=4),
     layer('Flash', *GLINT, 1, (14, 14), (0, 2.4, 0), (0, 0, 0), (0, 0, 0), (9, 9), (17, 17), (225, 248, 255, 235), (150, 220, 255, 0), add=True, fade=(0, 10), turn=(20, 20), order=5, ease=30, on_top=True)])
save('FX_IceSnow', [powder(s, 44, (.05, .25), (.012, .085), (2.0, 3.2), (5.0, 8.6), 250, (60, 115), name='Cloud', every=.25) for _, s in SIDES]
     + [powder(s, 22, (.02, .12), (.05, .13), (1.6, 2.8), (3.6, 5.4), 245, (45, 80), name='Puffs', order=2) for _, s in SIDES] + [chips(50, .2, .18, (.08, .22))])
C0, C1 = (170, 240, 255), (40, 150, 255)
save('FX_IceSpirit', [chips(40, .18, .17, (.10, .28)),
     layer('Shock', *RING, 1, (34, 34), (0, .15, 0), (0, 0, 0), (0, 0, 0), (3, 3), (24, 24), C0+(255,), C1+(0,), add=True, flat=True, fade=(0, 20), ease=30, order=0),
     layer('Wisps', *WISP, 60, (50, 96), ((-4, 4), (.6, 3.4), (-1.5, 1.5)), ((-.10, .10), (.045, .13), (-.05, .05)), (0, -.0003, 0), (1.3, 2.2), (1.5, 2.8), C0+(255,), C1+(0,), add=True, spin=(-.8, .8), fade=(4, 40), turn=(50, 130), wide=3.0, every=.4, order=4),
     layer('Embers', *GLINT, 110, (45, 100), ((-4, 4), (.3, 3.6), (-1.5, 1.5)), ((-.14, .14), (.02, .12), (-.06, .06)), (0, 0, 0), (.35, .8), (.04, .15), C0+(255,), C1+(160,), add=True, fade=(2, 30), every=.3, order=5),
     layer('Heart', *SNOW, 7, (18, 26), ((-2, 2), (1.2, 2.6), 0), (0, .01, 0), (0, 0, 0), (4, 5), (7, 10), (60, 170, 255, 190), (30, 110, 255, 0), add=True, fade=(0, 18), order=2, on_top=True)])
save('FX_IceWave', sum([[
     layer('Curl'+t, *SNOW, 90, (30, 50), (aside(s, 1.2, 4.0), (.1, .8), (-1.2, .8)), (aside(s, .17, .30), (.07, .16), (.02, .10)), (aside(s, -.0015, -.001), G*.85, 0), (1.0, 1.7), (2.6, 4.4), W+(245,), W+(0,), spin=(-1, 1), fade=(1, 18), every=.6, order=1, ease=20),
     layer('Spray'+t, *CHIP, 150, (30, 52), (aside(s, 1.0, 3.8), (.2, 1.4), (-1, .6)), (aside(s, .16, .33), (.08, .20), (-.02, .10)), (0, G, 0), (.14, .42), (.10, .3), W+(255,), W+(255,), spin=(-12, 12), fade=(0, 8), every=.36, order=3)] for t, s in SIDES], []))
save('FX_IceGraphic', [layer('Star', *STAR, 1, (14, 14), (0, 2.6, 0), (0, 0, 0), (0, 0, 0), (7, 7), (15, 15), W+(255,), W+(255,), fade=(0, 2), turn=(8, 8), order=1, ease=30),
     layer('Pop', *STAR, 1, (7, 7), (0, 2.6, 0), (0, 0, 0), (0, 0, 0), (5, 5), (10, 10), W+(255,), W+(255,), fade=(0, 1), turn=(30, 30), order=6, ease=30, on_top=True),
     layer('Ring', *RING, 1, (24, 24), (0, .2, 0), (0, 0, 0), (0, 0, 0), (4, 4), (24, 24), W+(255,), W+(255,), flat=True, fade=(0, 5), ease=30, order=0),
     chips(44, .28, .22, (.35, .85), life=(28, 48))]
     + [layer('Puff'+t, *FLAT, 13, (26, 50), (aside(s, .8, 4.2), (.3, 1.8), (-1.2, .8)), (aside(s, .09, .24), (.02, .10), (-.02, .06)), (aside(s, -.003, -.0018), -.0008, 0), (2.8, 4.4), (.1, .4), W+(255,), W+(255,), spin=(-2, 2), fade=(0, 1), order=2, wait=1) for t, s in SIDES])
# The chosen mix. The powder is thinner than in FX_IceSnow and starts at the sides, so the big blocks show through it.
save('FX_IceBlend', [powder(s, 28, (.05, .24), (.012, .075), (1.6, 2.6), (4.2, 7.0), 225, (50, 95), name='Cloud', every=.25) for _, s in SIDES]
     + [powder(s, 12, (.02, .10), (.05, .12), (1.3, 2.2), (3.0, 4.6), 215, (40, 70), name='Puffs', order=2) for _, s in SIDES]
     + [chips(130, .26, .21, (.10, .38), life=(32, 64)),
     layer('Glints', *GLINT, 60, (16, 44), ((-4, 4), (.6, 4.2), (-1.5, 1.5)), ((-.20, .20), (.03, .15), (-.08, .08)), (0, G*.6, 0), (.9, 2.3), (.05, .3), W+(255,), (150, 230, 255, 160), add=True, spin=(-3, 3), fade=(2, 10), turn=(-10, 10), every=.35, order=4),
     layer('Flash', *GLINT, 1, (12, 12), (0, 2.4, 0), (0, 0, 0), (0, 0, 0), (8, 8), (15, 15), (225, 248, 255, 215), (150, 220, 255, 0), add=True, fade=(0, 9), turn=(20, 20), order=5, ease=30, on_top=True)])
