# 6.1: Dark outlines are thin and only run around the outside of things

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1, art style. There is no separate issue for this change |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-03ch8z` at `88a9c86` |
| Result | Works in Godot 4.8 |

## What was done

- The line around an object is about half as wide: 1.3 pixels at 1080p instead of 2.6.
- Lines on corners, beams, planks and rivets inside an object are gone.
- Small wheels and railings far away no longer fill up with black, because lines get fainter with distance.

Files: `nt_ink.gdshader`, `nt_paint.gdshader`, `nt_leaves.gdshader` and `nt_look.gd` in `Art/GodotLook/train_look`.

## Evidence

**Only silhouettes keep a line.** Same scenes and cameras, rendered in Godot 4.8 at 1920x1080 before (left, `main` at `2cf70cc`) and after (right). Look at the chimney, the house beams and the railings.

![Outlines before and after](outline-before-after.jpg)

Both scenes loaded and rendered with no shader or script errors in the log.

## Not tested

- Frame rate. These pictures were made on a computer without a graphics card. The new line reads fewer pixels than the old one, so it should not cost more.
- Moving pictures. Only still frames were checked.

## Problems and choices

- Everything under one `nt_look.gd` node counts as one object, so the whole train has one silhouette. There is no line between the boiler and the deck behind it.
- A model without `nt_look.gd` gets a line only if its roughness is 0.55 or more.
- There are 58 different object numbers at most, so two overlapping objects can now and then share one and have no line between them.

## Next

Open `Art/GodotLook` in Godot 4.8 and press F5. Line width is `outline_px` on the `InkLines` node under the camera.
