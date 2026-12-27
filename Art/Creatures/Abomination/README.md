# Ghostly abomination (SK_Abomination)

Enemy made from TiamDesigns's five-view reference sheet on 2026-12-27. The sheet calls it a pollution byproduct. Its strength and where it appears are not decided.

| | |
|---|---|
| Use in Godot 4.8 | Copy the three files in `Godot/` into one folder of the game and use `SK_Abomination_Haze.tscn`: the model playing its idle, with haze sinking off it. `SK_Abomination.glb` alone is the model with the animation `Idle` and no haze. Faces +Z. In the idle it floats just above 0; in the resting pose the claws reach 7 cm below 0 |
| Edit in Blender 5.2 | `SK_Abomination_master.blend`. Faces -Y |
| Size | 1.93 m to the top smoke plume, 1.65 m to the top of the hood, 2.1 m across the arms, 2.9 m long. Same scale as the dire wolf |
| Mesh | 6,438 triangles, flat shaded, two materials: solid body and half see-through smoke |
| Texture | 128 x 128 color swatches, plus the same size for the glow. To recolor, edit the swatches |
| Skeleton | 86 bones: body, neck, head, jaw, arms, two bones per finger, tail, and two or three per large strip of cloth or smoke so they can flow |
| Poses in the .blend | Rest, Glide (side view), Hover (front and back views), SheetAbove (top and bottom views), Lunge. They are single poses. `Idle-loop` is the animation: 6 seconds, 24 frames a second |

## Rebuild
Set up first, as [the main page](../README.md#rebuild-a-model) says. Then from this folder:
1. `build/masks.py` cuts the views out of the sheet, body and smoke apart.
2. `build/wraith.py` holds every measurement. Change numbers there.
3. `build/refit.sh 60 hover glide above` finds the pose of each view again. With `PART=arms` in front it only refits arms and fingers, against named finger joints. `build/look_hand.py <out.png>` shows the hand from six sides. Results are in `build/poses.json`.
4. `build/run.sh <name>` corrects the outline (`build/snap.json`) and scores all views.
5. `build/finish.py` writes the .blend, .glb and textures. `build/verify_blend.py` scores the finished .blend. `build/render.py <shot>` makes pictures; run `game` last, because it adds a floor.
6. `build/idle.py` holds the idle; `build/check_idle.py` checks the loop. `build/godot-film/build_scene.gd` writes the haze scene, and `film.tscn` records it.
