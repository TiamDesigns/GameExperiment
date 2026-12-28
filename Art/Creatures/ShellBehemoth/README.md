# Crustacean Shell-Behemoth (SK_ShellBehemoth)

Monster 02 of TiamDesigns's four-monster sheet, made on 2026-12-27, limbs and face (passes 7 and 8), then anatomy and an idle animation (passes 9 and 10), reworked the same day. Its strength and place in the world are not decided.

| | |
|---|---|
| Use in Godot 4.8 | `Godot/SK_ShellBehemoth.glb` (textures inside). Faces +Z, ground at 0 |
| Edit in Blender 5.2 | `SK_ShellBehemoth_master.blend`. Faces -Y |
| Size | 2.4 m to the top of the shell (a guess), 3.3 m across the claws, 3.4 m nose to tail |
| Mesh | 5,082 triangles, one material, flat shaded |
| Texture | 128 x 128 color swatches, plus the same size for a faint eye glow. To recolor, edit the swatches |
| Skeleton | 36 bones: root, body, shell, neck, head, jaw, two for the tail; shoulder, arm, claw and two pincer bones per side; three bones for each of the six legs |
| Animation | `Idle-loop`, 6 seconds, loops. Godot shows it as `Idle` with looping already on: `$AnimationPlayer.play("Idle")` |
| Poses in the .blend | Stand, seen from above, threat. They are single poses and are not in the .glb |

## Rebuild
Set up first, as [the main page](../README.md#rebuild-a-model) says. Then from this folder:
1. `build/masks.py` cuts the three views out of the sheet.
2. `build/behemoth.py` holds every measurement. Change numbers there.
3. `build/run.sh <name>` scores the outlines before and after `build/snap_outline.py`, whose corrections are in `build/snap.json`.
4. `build/fit_pose.py` finds the top view's pose and `build/above.py <name>` scores it.
5. `build/finish.py` writes the .blend, .glb and textures. `build/render.py` makes the pictures. `build/recheck.py` measures the finished .blend again.
6. `build/closeup.py <out.png>` puts close-ups of the sheet's face and limbs next to the model from the same angle.
7. `build/anatomy.py <out.png>` shows claws, legs, neck and tail from eight angles.
8. `build/idle.py` holds the idle motion. Run alone, it checks the loop seam, foot slip and lowest point. `build/finish.py` puts it in the .blend and .glb. `build/godot-film/` is the Godot scene that filmed the idle.
