# Wild models

64 models that fill the land between the towns: trees, ground plants, rocks, snow and ice for eight biomes. `catalog-wild.csv` lists them with biome, size and triangles. They sit in the same folders as the [town models](README.md) and are used the same way.

![The same town on bare ground, in boreal forest, in jungle and in snow](pictures/wild/town-in-biomes.jpg)

![All wild models](pictures/wild/all-models.jpg)

## Use them

- Take `T_Env_Leaves.png`, `T_Env_Leaves2.png` and `T_Env_Glow.png` along with the models. The wild plants use the second leaf picture, some of them both.
- Forests need the light versions. Every tree has one, `SM_<Name>_Light.glb`, made of fewer and larger leaf cards. Nine town trees have one too: Acacia, Baobab, Blossom, CloudPine, Cypress, DatePalm, Juniper, Maple and Oak. Most have between 160 and 1,400 triangles, and the Baobab has about 1,870.
- Grass, moss and small flowers have 14 to 48 triangles, so a `MultiMeshInstance3D` can scatter thousands. Bigger bushes, ferns and mushrooms have 72 to 1,126.
- Snow is `M_Env_Snow` and ice is `M_Env_Ice`, so a style can treat them apart from stone.
- They also work in the six art styles of the style test: `NTStyle.apply(node, 1)`.

![The models of the style sheet in six styles](pictures/wild/six-styles.jpg)

## Blocks on the track

`Ice_Block` and `Rock_Block` are about 7.9 m wide, wider than the rails and narrower than the train. `Ice_BlockBroken` and `Rock_BlockBroken` are the same shapes cut into 25 convex pieces.

- Each piece is its own node, `Piece_01` to `Piece_25`, with its origin at its center of mass. Give each one a `RigidBody3D` with a convex shape.
- No two pieces overlap, and together they fill the whole block, so swapping one for the other doesn't push anything apart.

## Collision

Trees block at the trunk, and stones, drifts and logs block with their outline. Heroes walk through all `Plant_` models. The broken blocks have no collision, because their pieces are meant to become bodies. `source/wild_collision.py` makes the shapes.

## Build or change a model

```
cd source
python atlas2.py ../Textures                     # the second leaf picture
NT_OUT=out python run.py Tree_Spruce             # the model and its light version
python collect.py out ..                         # into Godot/, Textures/ and Blender/
python wild_collision.py Tree_Spruce             # needs shapely and scipy
```

Each model is one function in `assets_wild.py`. Trunks and stones start as rough forms and are rebuilt as even quads with QuadriFlow. The wild models also compare the rebuilt surface with the rough form and try again if a limb was pinched or lost.

![Rough form and rebuilt mesh](pictures/wild/retopology.jpg)

## Not done

- Speed on a real graphics card hasn't been measured. A forest at real density needs the light versions and `MultiMeshInstance3D`.
- Leaves move with the wind only through the look scripts.
- In the art deco style, snow turns cream.
