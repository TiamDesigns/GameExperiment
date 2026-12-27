# Sky-crested wyvern (SK_SkyWyvern)

Winged enemy, monster 04 of TiamDesigns's four-monster sheet, made on 2026-12-27. Its place in the world (how strong, where it lives) is not decided.

| | |
|---|---|
| Use in Godot 4.8 | `Godot/SK_SkyWyvern.glb` (texture inside). Faces +Z, feet at 0 |
| Edit in Blender 5.2 | `SK_SkyWyvern_master.blend`. Faces -Y |
| Size | 3.0 m to the horn tips, 4.1 m beak to tail, 3.1 m across the folded wings, 8.1 m with the wings open |
| Mesh | 5,142 triangles, one material, flat shaded |
| Texture | 128 x 128 color swatches. To recolor, edit the swatches |
| Skeleton | 46 bones: hips, spine, chest, two neck, head, jaw, six tail; per side two arm, hand, two claws, seven wing-finger and four leg bones |
| Animation | One idle, 8 seconds at 30 frames per second, loops. Called `Idle` in Godot (looping is already on) and `Idle-loop` in the .blend. Hands and feet stay planted |
| Poses in the .blend | Stand, sheet front (tail swung aside), flight, strike. Single poses, not animations. The .glb holds only the idle |

The wings fold and open with the `digit` bones. The wing skin follows them, so no shape keys are needed.

## Rebuild
Set up first, as [the main page](../README.md#rebuild-a-model) says. Then from this folder:
1. `build/masks.py ref/sheet.jpg` cuts the views out of the sheet.
2. `build/wyvern.py` holds every measurement. Change numbers there.
3. `build/run.sh final` scores the outlines before and after `build/snap_outline.py`. Its small corrections are in `build/snap.json`; `build/score.py <name> --raw` shows the model without them.
4. `build/fit_flight.py 400 keep` fits the flight pose to the top view, starting from the last fit.
5. `build/idle.py` holds the idle; change its angles and timing there. `build/finish.py` writes the .blend, .glb and texture. `build/verify.py` and `build/verify_idle.py` check them. `build/render.py` and `build/sheets.py` make the pictures, and `build/closeups.py` compares limbs and face with the drawing.
