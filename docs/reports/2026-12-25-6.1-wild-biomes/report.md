# 6.1: Towns can now stand in a full landscape, with 64 models for eight biomes

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1, art style. There is no separate issue for this pass |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/wild-assets-179824526126105` at `151e57f` |
| Result | Works in Godot 4.8 |

## What was done

- 64 new models: trees, ground plants, rocks, snow and ice for tundra, boreal forest, temperate forest, grassy plains, savanna, tropical jungle, marsh and snow.
- Every tree has a light version for forests. Nine of the older trees got one too.
- An ice block and a rock block for the track, each with a matching copy cut into 25 pieces for the train to smash.
- Each model went through at least three passes, and the spruces through four. Trunks and stones were retopologized into even quads.
- Trees, stones, snow and logs have collision shapes. Heroes walk through plants.

Start at [`Art/Environment/WILD.md`](../../../Art/Environment/WILD.md). `catalog-wild.csv` beside it lists every model.

## Evidence

**The town no longer stands alone.** The same town and camera in Godot, before and after. Look at the forest edge around the houses.

![The town on bare ground, in boreal forest, in jungle and in snow](town-in-biomes.jpg)

**All the models, rendered in Godot.** The last picture is the boreal forest scene.

![All 64 models by group](all-models.jpg)

**The passes changed the shapes.** Look at the feet of the stones, which now sit in the ground, and at the spruce branches, which were stacked plates at first.

![First pass and final](first-pass-and-final.jpg)

**Retopology.** Rough forms on the left of each pair, rebuilt meshes on the right.

![Four models before and after retopology](retopology.jpg)

The first check missed limbs that retopology had pinched, on the beech, the jungle giant and others. The build now compares the whole rebuilt surface with the rough form and tries again. All 64 models were rebuilt with that check and pass it.

**The six styles.** Rendered with the style kit from pull request 12.

![Models of the style sheet in six styles](six-styles.jpg)

![Forest models in six styles](six-styles-forest.jpg)

**Every file loads in Godot 4.8.** A script loaded all 92 files, compared size, triangles and textures with what Blender wrote, and checked the collision shapes and the loose pieces:

```
MODELS OK 92 (light 28)  BAD 0  TRIANGLES 83630  COLLISION SHAPES 238  PIECES { "Ice_BlockBroken": 25, "Rock_BlockBroken": 25 }
```

The 25 pieces have no overlapping pairs, and their volume equals the whole block's (56.316 cubic meters both).

**A fresh download from GitHub works too.** The branch was cloned again at `151e57f`, its files were pulled from large-file storage, and the models and textures were put in an empty Godot 4.8 project. The import had no errors or warnings, and the check gave the line above.

## Not tested

- Frame rate on a real graphics card. The pictures were made without one.
- A hero walking around these models. The collision shapes were checked, but not walked against.
- The Forward+ and Mobile renderers. Pictures use the Compatibility renderer.

## Problems and choices

- The biome scenes in the pictures are placed by eye. Real tree and grass densities are a separate task.
- In the art deco style, snow turns cream instead of white.
- The list of models and the size of the blocks (7.9 m wide) are Claude's choices.
- TiamDesigns has not reviewed these models yet.

## Next

Open any `SM_` file from `Art/Environment/Godot` in Godot, with `Art/Environment/Textures` beside it. The density tool, the styled train scenes and the ice smash use these models in their own tasks.
