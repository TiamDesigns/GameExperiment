# 6.1: Heroes can now be seen and moved through the forests

| | |
|---|---|
| Date | 2026-12-26 |
| Task | 6.1, art style. There is no separate issue for this pass |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/playable-forests-179824954925082` at `c4addea` |
| Result | Works in Godot 4.8 |

## What was done

- TiamDesigns found the first forests too dense to play in. The three test forests were laid out again with clearings, paths and groves.
- Four new tree clumps build the dense wall between two biomes: spruce, snowy spruce, leafy and jungle.
- The placement rules are in `Art/Environment/WILD.md`, so anyone can lay out a level with them.

## Evidence

**The forests have room now.** The same town and camera before and after. Look for the paths and the open ground.

![Three forests before and after](playable-before-after.jpg)

**The heroes can be seen.** The colored capsules are stand-ins for heroes, at the same spot before and after.

![A hero spot from two cameras, before and after](hero-view-before-after.jpg)

A script put a hero on 182 spots over all walkable land and counted how much of it the camera sees. The table shows how many spots hide more than 70% of the hero.

| Forest | Game camera, before | Game camera, now | 8 m behind, before | 8 m behind, now |
|---|---|---|---|---|
| Boreal | 38% | 12% | 30% | 14% |
| Jungle | 37% | 11% | 18% | 8% |
| Winter | 34% | 14% | 40% | 17% |

Houses alone hide 3 to 4% of the spots. On the paths and clearings, 47 of 51 spots are not behind a house, and plants hide none of them.

**A dense wall marks a new zone.** Rails and a gate are the only openings.

![A border between boreal forest and snow](zone-border.jpg)

![The three layouts from above](layouts-from-above.jpg)

**The new models load in Godot.** Sizes, triangles, textures and collision shapes were checked against Blender:

```
MODELS OK 8 (light 4)  BAD 0  TRIANGLES 21860  COLLISION SHAPES 8
```

## Not tested

- Moving through these forests. The spots were measured one by one, with a still camera.
- Frame rate on a real graphics card.
- Whether a hero can slip through the border wall. The clumps block, but no closed collision line was made.

## Problems and choices

- The trees per hectare are Claude's numbers. No source on other games gives one.
- Inside groves a hero can still be hidden, so the game needs to fade trees that cover a hero.
- The layouts are test scenes and are not in the repo. The models and rules are.

## Next

Open a `SM_Tree_Thicket` file from `Art/Environment/Godot` in Godot and follow "Leave room to play" in `WILD.md`.
