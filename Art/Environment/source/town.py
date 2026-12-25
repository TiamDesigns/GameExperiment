"""python3 town.py out.png view w h ; views: game, game2, wide, night, nightwide, street"""
import sys; from scene import *
def person(s, x, y, c='c9483f', z=0):                                       # A 1.86 m stand-in for a hero.
    k = K.Kit(3); k.lathe([(.16, 0), (.24, .5), (.2, .95), (.34, 1.35), (.2, 1.5), (.09, 1.52), (.19, 1.62), (.17, 1.8), (.05, 1.86)], 10, 'iron')
    me = bpy.data.meshes.new('p'); me.from_pydata([tuple(p) for p in k.v], [], k.f); me.shade_smooth(); m = L.final_material('pm'+c, None, 1); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*L.hexlin(c), 1); me.materials.append(m)
    o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); s.n += 1; o.pass_index = s.n
TRAIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Train')
def train(s, x, y, cars=4):
    """Parks the finished train model on the line, facing +X. x is the middle of the engine."""
    import glob; mine = {m: sys.modules.pop(m) for m in ('nt_kit', 'nt_look') if m in sys.modules}; sys.path.insert(0, TRAIN+'/build'); from nt_scene import assemble; sys.path.pop(0); sys.modules.update(mine); had = set(bpy.data.objects); col = bpy.context.view_layer.layer_collection
    for f in sorted(glob.glob(TRAIN+'/FBX/*.fbx')): bpy.ops.import_scene.fbx(filepath=f)
    lib = [o for o in bpy.data.objects if o not in had]
    c = assemble(cars, ('SM_Engine_Hull', None, 'SM_Carriage_Hull', None))
    for o in c.objects: o.location.x += x; o.location.y += y; s.n += 1; o.pass_index = s.n
    for m in {m for o in lib if o.type == 'MESH' for m in o.data.materials}: m.pass_index = 1; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Metallic'].default_value = 0; b.inputs['Emission Strength'].default_value = float(b.inputs['Emission Color'].is_linked)
    for o in lib: bpy.data.objects.remove(o)
def town(s):
    P = s.put; RY = -14
    paths = [((-60, 5.0-.5), (60, 4.5), 1.9), ((0, -6), (0, 40), 2.4), ((-40, 20.5), (40, 20.5), 1.7), ((-20, 5), (-20, 32), 1.4), ((20.5, 5), (20.5, 30), 1.5), ((-4, -21), (-4, -45), 1.5), ((-14, -23), (14, -23), 1.6)]
    s.ground(desert(paths, RY, (0, 12.5, 7.2))); rails(s, RY)
    P('Rail_StationHall', -19, -2.6); P('Rail_TownGate', 36, RY, 90)
    P('House_BoilerHearth', -31.5, 13.6); P('House_StationTower', -35, 1.2); P('House_WindCatcher', 14.5, .4); P('House_DomedBazaar', 27, 1.2)
    P('House_TallGable', -21.8, 13.8); P('House_TeaPagoda', -13, 13.8); P('House_CliffShrine', 13.8, 14); P('House_CarriageTenement', 28.4, 13.4); P('Town_Paifang', 0, 21.8); P('House_CourtyardHall', 0, 30)
    P('House_Workshop', -13.5, 27); P('House_WatchTower', -43.5, 3); P('Town_Windmill', 34, 22); P('House_CornerInn', 13.5, 28.5); P('House_Pipeworks', -28, 28); P('House_Yurt', 26, 29)
    P('Town_Fountain', 0, 12.5); P('Town_StallFruit', -6.4, 9.0, 25); P('Town_StallWares', 6.5, 9.0, -25); P('Town_Well', 20.5, 20.6); P('Town_MoonGate', -13.2, 8.3); P('Town_LanternString', 0, 6.9); P('Town_TicketLine', -25.6, 8.9); P('Town_RailTorii', 0, -4.6); P('Shrine_SacredFlame', 5.3, 14.7); P('Shrine_SacredTicket', -5.3, 13.4); P('Shrine_SacredWheel', 20.6, -1.2); P('Shrine_Smokestack', 9.9, 9.6); P('Town_PrayerWheels', 8.6, 23.4); P('Rail_SignalShrine', -8.9, -5.4); P('Rail_SignalShrine', 9.8, -5.6); P('Shrine_SpikeCairn', 22.6, -5.2); s.light(5.3, 13.6, 2.2, 90, 'ff9a40'); s.light(9.9, 8.6, 4.2, 80, 'ff7a32'); s.light(-5.3, 12.2, 1.6, 40); P('Town_Cart', 10.6, 4.6, 12); P('Town_SignPost', 4.4, 4.6-1.9)
    for x, y in ((-9.4, 3.2), (9.4, 2.8), (-27.5, 3.0), (21, 2.7), (-5.5, 17.4), (5.5, 17.4), (33, 3)): P('Town_StreetLamp', x, y); s.light(x+.9, y-.4, 3.0)
    for x, y in ((-4, 19.4), (4, 19.4), (-9.6, 8.6), (-16.6, 8.7)): P('Town_StoneLantern', x, y); s.light(x, y-.7, 1.7, 30)
    for x, y in ((-6.2, -4.6), (6.2, -4.6)): P('Town_Banner', x, y)
    for x, y in ((10.5, 10.6), (17.2, 10.6), (-2.6, 24.4), (2.6, 24.4)): P('Town_Brazier', x, y); s.light(x, y, 2.4, 55, 'ff7a32')
    for x, y, r in ((-11, 3.6, 10), (9.5, .6, 40)): P('Prop_CrateStack', x, y, r)
    P('Prop_RuneCrate', 8.0, -2.6, 15); P('Prop_Chests', 23.3, 8.2, 20); P('Prop_Canisters', -6.4, -1.2, 0); P('Town_ClayJars', 17.3, -4.4); P('Town_ClayJars', 22.8, 14.6); P('Town_ClayJars', -7.2, 7, 60)
    for x, y, r, c in ((-7.8, 14.5, 0, 'Tree_Blossom'), (-18, 21.8, 0, 'Tree_CloudPine'), (8.4, 16.6, 0, 'Tree_TicketBirch'), (19.8, 8.6, 50, 'Tree_DatePalm'), (33.4, -3.2, 0, 'Tree_DatePalm'), (-40.2, 13.6, 0, 'Tree_SpikeWillow'), (-21, 24, 30, 'Tree_Maple'), (-7.6, 33, 0, 'Tree_CloudPine'), (9.0, 33, 20, 'Tree_CloudPine'), (20, 25, 0, 'Tree_Cypress'), (-34, 22, 0, 'Tree_Cypress'), (-32.4, 21, 0, 'Tree_Cypress'), (37, 14.5, 0, 'Tree_Juniper'), (-46, -5, 0, 'Tree_Juniper')): P(c, x, y, r)
    # South of the line: wild desert, coal and ruins.
    P('Rail_CoalHopper', -19, -25.6, 180); P('Rail_WaterTower', -9.5, -25.8, 180); s.light(-19, -21.5, 5, 60, 'ff7a32'); P('Rock_CoalSeam', -29, -26, 10); P('Rock_CoalSeam', -25.6, -29.8, -40, .8)
    P('Ruin_WheelArch', 12.5, -29.5); s.light(12.5, -31.4, 2.2, 90, '5fe6f0'); P('Ruin_FlameAltar', 3.0, -29.4); s.light(3.0, -31.6, 1.8, 90, 'ff7a32'); P('Ruin_SunkenEngine', 21.8, -29.2, -30); P('Ruin_CrystalPillar', 7.6, -34.8); P('Ruin_RuneBlock', 16.8, -35.0, 30); P('Ruin_GuardianHead', -2.8, -33.0, 15); P('Ruin_Portal', -14, -38); P('Ruin_Viaduct', 24, -38.5, 8); P('Ruin_Stairs', 34, -33, -20); P('Ruin_Column', 9.2, -37.6); P('Ruin_BrokenPillar', 5.0, -35.6, 20)
    for x, y, r in ((6.2, -25.4, 8), (7.9, -25.9, -6), (9.4, -25.2, 4), (-.6, -26.4, -10)): P('Ruin_TicketStone', x, y, r)
    P('Rock_Arch', 41, -26, -15); P('Rock_RailRibs', -36.5, -25, 25); P('Rock_FossilWheel', 28.6, -24.6, -8); P('Rock_Boiler', -9.2, -30.5, 10); P('Rock_Butte', -39, -33, 20); P('Rock_Butte', 46, 34, 80, 1.4); P('Rock_CliffWall', -20, 40, 4, 1.4); P('Rock_CliffWall', -6, 41, 0, 1.3); P('Rock_CliffWall', 9, 41, 6, 1.4); P('Rock_CliffWall', 24, 41, -4, 1.4); P('Rock_KarstSpire', -40, 32); P('Rock_Butte', -48, 18, 140, 1.2)
    for n, x, y, r, c in (('Rock_Boulder_A', -4.2, -27, 0, 1), ('Rock_SlabStack', -13.8, -31, 0, 1), ('Rock_Cluster', -1.5, -35, 90, 1.2), ('Rock_Crystals', 30, -31, 0, 1.1), ('Rock_RuneStone', 14.8, -24.6, 0, 1), ('Rock_MossyFern', 38, 8, 0, 1), ('Rock_Boulder_A', 36, -24, 90, 1.2)): P(n, x, y, r, c)
    for n, x, y in (('Tree_SpikeWillow', -8.2, -35.4), ('Tree_Smokestack', -12.8, -30.6), ('Tree_Dead', 33, -26), ('Plant_EmberBush', -4.2, -28.6), ('Plant_EmberBush', 6.6, -30.4), ('Plant_SpikeThorn', -10.6, -26.8), ('Plant_SpikeThorn', 17.8, -25.6), ('Tree_Baobab', 36, -34), ('Plant_ColumnCactus', 19, -23.6), ('Plant_BarrelCactus', -5.8, -24.2), ('Plant_BarrelCactus', 12, -24), ('Tree_Sapwood', -42, -13), ('Plant_Agave', 3.9, -23.8), ('Plant_ThornBramble', -31.6, -30), ('Tree_HollowStump', -4.6, -37.6)): P(n, x, y)
    r = random.Random(4)
    for i in range(110):
        x, y = r.uniform(-46, 46), r.choice((r.uniform(-40, -23.8), r.uniform(-5.5, 40))); 
        if y > -8 and (abs(y-4.5) < 3.4 or abs(x) < 5.5 or abs(y-20.5) < 2.6 or abs(abs(x)-20.2) < 2.6 or abs(x) < 34 and (abs(y-.5) < 4.8 or abs(y-13.5) < 5 or abs(y-29) < 4.5)): continue
        P(r.choice(('Plant_GrassTuft',)*5+('Plant_Sagebrush',)*4+('Plant_Agave', 'Plant_DesertFlowers', 'Plant_DesertFlowers', 'Plant_Tumbleweed')), x, y, r.uniform(0, 360), r.uniform(.9, 1.35))
    for n, x, y in (('Plant_Bush', -10, 17.6), ('Plant_Bush', 8, 17.8), ('Plant_VioletShrub', -17.6, 17.4), ('Plant_Bush', -26.2, 11.4), ('Plant_Fern', -8.9, 18.4), ('Plant_Bamboo', -17.6, 9.0), ('Plant_Bamboo', 6.5, 34.4), ('Plant_WheelBloom', 3.2, 9.0), ('Plant_WheelBloom', -3.2, 9.0), ('Plant_WheelBloom', -26.6, 10.9), ('Plant_WheelBloom', 23.2, 9.0), ('Plant_EmberBush', 22.6, 10.0), ('Plant_GlowShrooms', -43.5, -11), ('Plant_Reeds', 22.4, 22)): P(n, x, y)
    for x in (-50, 41.5, 47.5): P('Town_WallSegment', x, -4.8)
    for x in (31.5, 26.2): P('Town_Fence', x, 17.8)
    for x, y, c, *z in ((-2, 4.6, 'c9483f'), (-.8, 5.2, '3d6bb3'), (1.6, 4.0, 'd9a13a'), (-24, -4.0, 'c9483f', 4.4), (-21.5, -4.2, '3d6bb3', 4.4), (3.4, 14.6, '7a4aa8'), (-14, 5, 'c9483f'), (13, 5.4, '3d6bb3'), (-3.4, 16, 'd9a13a'), (1.4, -23.4, 'c9483f'), (4.6, -24.4, '3d6bb3'), (12.2, -25, 'd9a13a')): person(s, x, y, c, *z)
    for x, y in ((-35.5, -4.6), (-31, 8.6), (14.5, -5), (27, -5.6), (-13, 8.6), (0, 24), (-13.5, 22.4), (-21.8, 8.8), (0, 9.8), (13.5, 24)): s.light(x, y, 3, 75)
    for x in (-25, -19, -13): s.light(x, -6.6, 6.8, 45, 'ff9a40')
V = {'far': dict(target=(0, 6, 1)), 'game': dict(target=(0, 7, 1), dist=25), 'station': dict(target=(-13, -9, 2), dist=25), 'homes': dict(target=(-27, 9, 1), dist=25), 'domes': dict(target=(20, 8, 1), dist=25), 'ruins': dict(target=(11.5, -28.5, 1), dist=25), 'warped': dict(target=(-9, -31, 1), dist=25), 'board': dict(target=(-9, -8, 3), dist=25), 'shrines': dict(target=(3, 10, 1), dist=25), 'coal': dict(target=(-17, -25, 1), dist=25), 'wide': dict(target=(0, 3, 0), dist=92, el=38, fov=48, az=-22), 'street': dict(target=(-3, 9, 3), dist=30, el=20, fov=55, az=16),}
if __name__ == '__main__':
    out, v, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); nt = v.startswith('night_'); v = v.replace('night_', '')
    if nt: V[v] = dict(V[v], night=True)
    if v in ('wide', 'street'): V[v]['fog'] = (55, 190, (.62, .56, .55) if not nt else (.10, .10, .2), .75)
    s = Scene(); town(s)
    if v in ('board', 'wide', 'far'): train(s, 2.5, -14); [person(s, x, y, c, 4.42) for x, y, c in ((-3.6, -12.2, 'c9483f'), (-1.6, -14.8, '3d6bb3'), (-19, -12.0, 'd9a13a'), (-21.5, -10.8, '7a4aa8'))]
    shoot(s, out, w, h, **V[v])
