# Humanoid dire wolf (SK_DireWolf)

Wild enemy, made from TiamDesigns's five-view reference sheet on 2026-12-27. Stronger than a wolf, weaker than the average creature in the black fog.

| | |
|---|---|
| Use in Godot 4.8 | `Godot/SK_DireWolf.glb` (textures inside). Faces +Z, feet at 0 |
| Edit in Blender 5.2 | `SK_DireWolf_master.blend`. Faces -Y |
| Size | 2.0 m to the top of the mane, 2.2 m across the arms, 2.85 m nose to tail |
| Mesh | 4,542 triangles, one material, flat shaded |
| Texture | 128 x 128 color swatches, plus the same size for the eye glow. To recolor, edit the swatches |
| Skeleton | 53 bones: spine, neck, head, jaw, ears, arms, two bones per finger, legs, toes, four tail bones, four cloth bones |
| Animation | `Idle`, 6 seconds, loops by itself in Godot. In Blender it is called `Idle-loop`; the ending tells Godot to loop it. The motion is in `build/idle.py` |
| Poses in the .blend | Stand, tail down, seen from above, swipe. They are single poses, not animations |

**Replacing an older copy in Godot:** also delete the two old `SK_DireWolf_T_DireWolf_*.png` files that Godot made next to the .glb, then import again. Godot keeps the old ones, and the colors land in the wrong places (grey eyes, black belt).

Changed on 2026-12-27: a limbs pass, a face pass, two anatomy passes and an idle animation. The colors in the palette moved, so use the .glb and textures together.

## Rebuild
Set up first, as [the main page](../README.md#rebuild-a-model) says. Then from this folder:
1. `build/masks.py` cuts the views out of the sheet.
2. `build/wolf.py` holds every measurement. Change numbers there.
3. `build/run.sh <name>` scores the outlines before and after `build/snap_outline.py`. Its small corrections are in `build/snap.json`; delete that file to see the model without them.
4. `build/finish.py` writes the .blend, .glb and textures. `build/render.py` makes the pictures.
