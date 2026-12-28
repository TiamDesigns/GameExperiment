# Bramble Strider (SK_BrambleStrider)

Tall, thin thorn creature with two arms and four legs, made from panel 03 of TiamDesigns's four-monster sheet on 2026-12-27. TiamDesigns chose four legs. Its role in the world is not decided.

| | |
|---|---|
| Use in Godot 4.8 | `Godot/SK_BrambleStrider.glb` (texture inside). Faces +Z, ground at 0 |
| Edit in Blender 5.2 | `SK_BrambleStrider_master.blend`. Faces -Y |
| Size | 3.0 m to the horn tips (a guess), 1.5 m across the arms, 1.7 m front to back while standing |
| Mesh | 6,327 triangles, one material, flat shaded |
| Texture | 128 x 128 color swatches. To recolor, edit the swatches |
| Skeleton | 50 bones: spine, neck, head, arms, two bones per finger, four legs with foot, toes and heel spur |
| Animations | `Idle` (standing) and `IdleStalk` (spider stance), 6 seconds, 30 frames a second. In Blender they are named `Idle-loop` and `IdleStalk-loop`; Godot reads that ending as "loop" and drops it |
| Poses in the .blend | Stand (as the sheet's front and side), stalk (spider stance), seen from above, swipe. Single poses |

## Rebuild
Set up first, as [the main page](../README.md#rebuild-a-model) says. Then from this folder:
1. `build/masks.py` cuts the views out of the sheet.
2. `build/strider.py` holds every measurement. Change numbers there.
3. `build/run.sh <name>` scores the outlines before and after `build/snap_outline.py`, whose small corrections are in `build/snap.json`.
4. `build/fit_pose.py <seed>` searches for the overhead pose, `build/above.py <name>` scores it.
5. `build/finish.py` writes the .blend, .glb and texture. `build/render.py <shot>` makes the pictures.
6. `build/idle.py` holds the idle motion. Run it alone to check that the feet stay planted and the loop closes.
7. `build/zoom.py` and `build/anatomy.py` make close-ups.
