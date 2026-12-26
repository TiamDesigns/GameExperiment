"""Writes the Effekseer projects and exports them for Godot.
Usage: python3 make_effects.py PATH_TO_EFFEKSEER_TOOL   (Effekseer 1.80.8; the .efkproj files also open in its editor)
All times are in frames at 60 a second, and all sizes in metres."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
def xml(d):
    if isinstance(d, dict): return ''.join(f'<{k}>{xml(v)}</{k}>' for k, v in d.items())
    if isinstance(d, list): return ''.join(xml(x) for x in d)
    return str(d)
def rnd(lo, hi=None):
    hi = lo if hi is None else hi; return {'Center': (lo+hi)/2, 'Max': hi, 'Min': lo, 'DrawnAs': 1}
def vec(x, y, z): return {k: rnd(*(v if isinstance(v, tuple) else (v,))) for k, v in zip('XYZ', (x, y, z))}
def col(a, b=None):
    b = b or a; return {**{k: {**rnd(min(p, q), max(p, q))} for k, p, q in zip('RGBA', a, b)}, 'DrawnAs': 1}
def node(name, tex, cell, frames, life, every, pos, vel, acc, size0, size1, c0, c1, add=False, spin=(0, 0), fade=(10, 40), aspect=1.0, start=None, billboard=0, turn=(0, 360), count=None, order=0, offset=0, line=None):
    """One layer of sprites. cell is one picture's size in pixels, frames is how many pictures to pick from."""
    w, h = cell; vertical = frames[1] > 1
    n = {'Name': name,
     'CommonValues': {'MaxGeneration': {'Value': count or 1, 'Infinite': 'False' if count else 'True'}, 'LocationEffectType': 1, 'RotationEffectType': 1, 'ScaleEffectType': 1,
        'Life': {k: int(v) for k, v in rnd(*life).items()}, 'Generation': {'GenerationTime': rnd(*every), 'GenerationTimeOffset': rnd(offset)}},
     'LocationValues': {'Type': 1, 'PVA': {'Location': vec(*pos), 'Velocity': vec(*vel), 'Acceleration': vec(*acc)}},
     'RotationValues': {'Type': 1, 'PVA': {'Rotation': vec(0, 0, turn) if billboard == 0 else vec(90, turn, 0), 'Velocity': vec(0, 0, spin) if billboard == 0 else vec(0, spin, 0), 'Acceleration': vec(0, 0, 0)}},
     'ScalingValues': {'Type': 2, 'Easing': {'Start': vec(*(3*[size0])) if aspect == 1 else vec(tuple(aspect*s for s in size0), size0, size0), 'End': vec(*(3*[size1])) if aspect == 1 else vec(tuple(aspect*s for s in size1), size1, size1), 'StartSpeed': 30, 'EndSpeed': 0}},
     'RendererCommonValues': {'ColorTexture': f'../Texture/{tex}', 'Filter': 1, 'Wrap': 1, 'AlphaBlend': 2 if add else 1, 'FadeInType': 1, 'FadeIn': {'Frame': fade[0]}, 'FadeOutType': 1, 'FadeOut': {'Frame': fade[1]},
        'UV': 2, 'UVAnimation': {'AnimationParams': {'Start': {'X': 0, 'Y': 0}, 'Size': {'X': w, 'Y': h}, 'FrameLength': {'Value': 100000, 'Infinite': 'True'}, 'FrameCountX': frames[0], 'FrameCountY': frames[1], 'LoopType': 1, 'StartSheet': {k: int(v) for k, v in rnd(0, frames[0]*frames[1]-1).items()}}}},
     'DepthValues': {'DrawingPriority': order},
     'DrawingValues': {'Type': 2, 'ColorAll': {'Type': 2, 'Easing': {'Start': col(*c0), 'End': col(*c1), 'StartSpeed': 0, 'EndSpeed': 0}}, 'Sprite': {'Billboard': 3 if billboard == 0 else 2}}}
    if line: n['GenerationLocationValues'] = {'Type': 4, 'Line': {'Division': 60, 'PositionStart': vec(*line[0]), 'PositionEnd': vec(*line[1]), 'Type': 0}}
    return n
def save(name, nodes):
    p = f'{HERE}/{name}.efkproj'
    body = xml({'Root': {'Name': 'Root', 'Children': [{'Node': n} for n in nodes]}, 'ToolVersion': '1.80.8', 'Version': 3, 'StartFrame': 0, 'EndFrame': 600, 'IsLoop': 'True'})
    open(p, 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="utf-8"?>\n<EffekseerProject>{body}</EffekseerProject>\n')
    out = f'{OUT}/{name}.efkefc'
    if os.path.exists(out): os.remove(out)
    subprocess.run([sys.argv[1], '-cui', '-in', p, '-o', out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(name, os.path.getsize(out) if os.path.exists(out) else 'FAILED')
P, F = (256, 256), (4, 1)
def smoke(name, k, dark, mid, thin):
    """The train runs towards -Z, so smoke drifts back along +Z. k scales the whole plume."""
    v = lambda lo, hi: (lo*k, hi*k)
    save(name, [
        node('Haze', 'T_PuffSoft.png', P, F, (210, 300), (9, 13), (v(-.4, .4), v(1.5, 2.5), v(-.3, .3)), (v(-.004, .006), v(.024, .036), v(.034, .056)), (0, -.00004*k, v(.00003, .00007)), v(1.8, 2.6), v(9, 15), (thin+(120,),), (thin+(0,),), spin=(-.12, .12), fade=(40, 140), order=0),
        node('Billow', 'T_Puff.png', P, F, (150, 210), (6, 8), (v(-.35, .35), v(-.6, .1), v(-.35, .35)), (v(-.010, .010), v(.030, .044), v(.014, .032)), (v(-.00006, .00006), -.00009*k, v(.00016, .00030)), v(1.4, 2.4), v(4.6, 8.4), (dark+(215,),), (mid+(30,),), spin=(-.35, .35), fade=(8, 120), turn=(-35, 35), order=1),
        node('Core', 'T_Puff.png', P, F, (55, 80), (5, 7), (v(-.35, .35), v(-.9, -.4), v(-.35, .35)), (v(-.006, .006), v(.040, .052), v(.004, .014)), (0, 0, v(.0001, .0002)), v(1.2, 1.7), v(2.8, 3.8), (tuple(int(c*.7) for c in dark)+(255,),), (dark+(190,),), spin=(-.5, .5), fade=(5, 40), turn=(-40, 40), order=2)])
smoke('FX_SmokeDay', 1.0, (236, 214, 194), (232, 210, 186), (176, 150, 124))
smoke('FX_SmokeNight', 1.0, (176, 160, 160), (160, 156, 172), (70, 72, 90))
def steam(name, c):
    vel = ((-.005, .003), (.026, .040), (.012, .026))
    save(name, [
        node('Drift', 'T_PuffSoft.png', P, F, (110, 160), (3, 4), ((-.05, .05), (0, .1), (-.05, .05)), vel, (0, -.0001, .00012), (.5, .8), (2.4, 4.0), (c+(255,),), (c+(0,),), spin=(-.6, .6), fade=(6, 80)),
        node('Jet', 'T_PuffSoft.png', P, F, (40, 65), (2, 3), ((-.05, .05), (0, .1), (-.05, .05)), vel, (0, 0, .0001), (.35, .55), (1.1, 1.7), (c+(255,),), (c+(0,),), spin=(-1, 1), fade=(2, 25), order=1)])
steam('FX_SteamDay', (255, 253, 248)); steam('FX_SteamNight', (196, 206, 222))
C0, C1 = (150, 240, 255), (30, 150, 255)
SIDE = lambda s: (((s*5.6, 0, -9.5)), ((s*5.6, 0, 8.4)))
def aura(name, z0, z1, extra=()):
    n = []
    for s, t in ((1, 'R'), (-1, 'L')):
        ln = ((s*6.7, 0, z0), (s*6.7, 0, z1)); out = (.004*s, .020*s); out = (min(out), max(out))
        n.append(node('Streaks'+t, 'T_Streak.png', (512, 128), (1, 4), (70, 120), (4, 6), ((-.3, .3), (.10, .35), 0), (out, (0, .002), (.03, .07)), (0, 0, 0), (.5, .9), (.7, 1.3), (C0+(230,),), (C1+(0,),), add=True, spin=(-.25, .25), fade=(18, 60), aspect=3.6, billboard=3, turn=(70, 110), line=ln))
        n.append(node('Flame'+t, 'T_PuffSoft.png', P, F, (28, 46), (3, 4.5), ((-.4, .2), (.1, .3), 0), ((-.004, .004), (.010, .022), (.02, .05)), (0, 0, 0), (.9, 1.5), (.5, .9), ((30, 120, 255, 80),), ((20, 90, 255, 0),), add=True, fade=(10, 26), line=ln))
        n.append(node('Sparks'+t, 'T_Spark.png', (64, 64), (1, 1), (60, 130), (5, 8), ((-.5, .8), (.1, .4), 0), (out, (.006, .020), (.02, .06)), (0, 0, 0), (.10, .22), (.02, .06), (C0+(255,),), (C1+(120,),), add=True, fade=(6, 40), line=ln))
    save(name, n+list(extra))
aura('FX_SpiritCarriage', -8.4, 8.4)
aura('FX_SpiritEngine', -8.0, 8.4, [node('Prow'+t, 'T_Streak.png', (512, 128), (1, 4), (60, 100), (4, 6), ((-.3, .3), (.10, .4), 0), ((min(0, .022*s), max(0, .022*s)), (0, .003), (.02, .06)), (0, 0, 0), (.6, 1.0), (.8, 1.5), (C0+(255,),), (C1+(0,),), add=True, spin=(-.3, .3), fade=(14, 55), aspect=3.4, billboard=3, turn=((95, 135) if s > 0 else (45, 85)), line=((s*.8, 0, -16.5), (s*5.6, 0, -8.4))) for s, t in ((1, 'R'), (-1, 'L'))])
DUST = [node('Dust'+t, 'T_PuffSoft.png', P, F, (120, 190), (9, 14), ((-.6, .6), (.1, .5), 0), ((min(.004*s, .018*s), max(.004*s, .018*s)), (.001, .006), (.02, .05)), (0, 0, 0), (1.2, 2.0), (3.5, 6.0), ((222, 190, 148, 90),), ((214, 180, 138, 0),), spin=(-.15, .15), fade=(30, 100), line=((s*6.6, 0, -8.4), (s*6.6, 0, 8.4))) for s, t in ((1, 'R'), (-1, 'L'))]
save('FX_Dust', DUST)
