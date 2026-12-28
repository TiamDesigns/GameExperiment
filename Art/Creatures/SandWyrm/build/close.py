"""Close-ups of the sheet and the model side by side, same crop and scale. close.py <out> <set>; sets: limbs, face. Uses the .blend."""
import json
import sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, 'build')
import render as r
import bpy
r.scn.cycles.samples = 12
S = 2688 / 2000
V = json.load(open('ref/views.json'))
P = json.load(open('build/poses.json'))
# view, pose, box in model units (across, up), pixels per unit
SETS = dict(
    limbs=[('side', 'Pose_Rest', (-155, -45, -6, 62), 7), ('side', 'Pose_Rest', (35, 125, -6, 62), 7), ('front', 'Pose_Rest', (-80, 75, -6, 65), 6), ('front', 'Pose_SheetFront', (60, 122, 5, 72), 7)],
    face=[('side', 'Pose_Rest', (-204, -92, 145, 242), 8), ('front', 'Pose_SheetFront', (-42, 45, 134, 240), 8), ('front', 'Pose_Rest', (-42, 45, 146, 240), 8)])


def pose(act):
    a = r.rig.animation_data
    a.action = bpy.data.actions[act]
    if not a.action_slot:
        a.action_slot = a.action.slots[0]
    r.scn.frame_set(1)


def extra(out):
    '''Angles the sheet does not draw: both feet, the open mouth and the belly plates.'''
    ims = []
    for act, a in (('Pose_Rest', (60, 40, (.45, -.85, .12), None, (900, 800), 3.2, 85)), ('Pose_Rest', (75, 35, (.95, .9, .15), None, (900, 800), 3.4, 85)),
                   ('Pose_Strike', (60, 0, (.05, -1.7, .75), None, (900, 800), 4, 85)), ('Pose_Rest', (20, 5, (0, -1.2, .9), None, (900, 800), 6, 85))):
        pose(act)
        r.cam(*a[:3], a[3], a[4], a[5], a[6])
        r.scn.render.filepath = '/tmp/extra.png'
        bpy.ops.render.render(write_still=True)
        ims.append(Image.open('/tmp/extra.png').convert('RGB'))
    W = Image.new('RGB', (1810, 1610))
    for i, m in enumerate(ims):
        W.paste(m, (910 * (i % 2), 810 * (i // 2)))
    W.save(out)


def main(out, name):
    top, bot = [], []
    for view, act, (h0, h1, v0, v1), z in SETS[name]:
        ax, g = V[view]['axis'], V[view]['ground']
        im = Image.open('ref/sheet.jpg').convert('RGB').crop([round(v * S) for v in (ax + h0, g - v1, ax + h1, g - v0)])
        size = (round((h1 - h0) * z), round((v1 - v0) * z))
        top.append(im.resize(size, 3))
        pose(act)
        c, k = (h0 + h1) / 2 * .01, ((v0 + v1) / 2 + 2) * .01
        r.cam(dict(front=0, side=90)[view], 0, (c, 0, k) if view == 'front' else (0, c, k), max(h1 - h0, v1 - v0) * .01, size)
        r.scn.render.filepath = '/tmp/close.png'
        bpy.ops.render.render(write_still=True)
        bot.append(Image.open('/tmp/close.png').convert('RGB'))
    H = max(i.height for i in top)
    W = Image.new('RGB', (sum(i.width + 10 for i in top), 2 * H + 10), 'white')
    x = 0
    for a, b in zip(top, bot):
        W.paste(a, (x, 0)); W.paste(b, (x, H + 10)); x += a.width + 10
    W.save(out)


if __name__ == '__main__':
    extra(sys.argv[1]) if sys.argv[2] == 'extra' else main(sys.argv[1], sys.argv[2])
