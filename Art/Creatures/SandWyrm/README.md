# Serpentine sand-wyrm (SK_SandWyrm)

Made from monster 01 of TiamDesigns's "High fantasy monster roster" sheet on 2026-12-27.

| | |
|---|---|
| Use in Godot 4.8 | `Godot/SK_SandWyrm.glb` (textures inside). Faces +Z, claws at 0 |
| Edit in Blender 5.2 | `SK_SandWyrm_master.blend`. Faces -Y |
| Size | 2.4 m to the horn tips, 2.0 m across the feet, 5.6 m from nose to tail. A guess: the sheet gives no size |
| Mesh | 4,814 triangles, one material, flat shaded |
| Texture | 128 x 128 color swatches, plus the same size for the eye glow. To recolor, edit the swatches |
| Skeleton | 52 bones: hips, 3 spine, chest, breath (swells the ribs), 4 neck, head, jaw, 2 tongue, 7 tail, legs, one bone per toe |
| Animation | `Idle`, 8 seconds, loops, feet stay planted. In the .blend it is called `Idle-loop`, which makes Godot repeat it |
| Poses in the .blend | Rest, Straight, Strike, SheetFront, SheetSide, SheetTop. They are single poses, not animations |

`Pose_Straight` puts the body in one line seen from above, which is an easier start for a walk or slither than the curved rest pose.

## Rebuild
Set up first, as [the main page](../README.md#rebuild-a-model) says. Then from this folder run `bash build/run.sh test`.
- `build/wyrm.py` holds every measurement. Change numbers there.
- `build/fit_pose.py` finds the joint angles of a sheet view and stores them in `build/poses.json`.
- `build/idle.py` holds the idle's waves and timing. `build/check_idle.py` measures the loop seam, foot drift and lowest point, and `build/film.gd` films it in Godot.
- `build/render.py` makes the pictures. `build/close.py` puts close-ups of the sheet and the model next to each other.
