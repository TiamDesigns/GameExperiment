"""Walking collision for the wild models: python wild_collision.py [Name ...]   Uses collision.py, which does the same for the town.

Low plants never block. Trees block at the trunk, stones and snow drifts with their outline.
Ice_BlockBroken and Rock_BlockBroken get none, because each of their pieces becomes its own physics body in the game."""
import re, sys, os
from concurrent.futures import ProcessPoolExecutor
import collision as cc

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = re.findall(r"^@asset\('(\w+)'", open(os.path.join(HERE, 'assets_wild.py')).read(), re.M)
PIECES = {'Ice_BlockBroken', 'Rock_BlockBroken'}
LYING = {'Tree_LogMossy', 'Tree_StumpMossy'}      # Low wood that a hero has to walk round, though it ends below the height where trunks are measured.
town_shapes = cc.shapes

def shapes(name, T):
    if name.startswith('Plant_'): return []
    if 'Thicket' in name: return [cc.cube(-2.9, 2.9, -1.3, 1.3, cc.DEPTH, 4.)]      # A closed wall, so nobody slips between the trunks.
    if name in LYING: return cc.solid(T, 0, .4)
    return town_shapes(name.replace('_Light', ''), T)
cc.shapes = shapes

if __name__ == '__main__':
    todo = sys.argv[1:] or [n for n in NAMES if n not in PIECES]
    files = [f for n in todo for f in (f'{cc.GODOT}/SM_{n}.glb', f'{cc.GODOT}/SM_{n}_Light.glb') if os.path.exists(f)]
    with ProcessPoolExecutor() as ex: list(ex.map(cc.one, files))
