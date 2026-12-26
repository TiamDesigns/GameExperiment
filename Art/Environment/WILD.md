# Wild models

68 models that fill the land between the towns: trees, ground plants, rocks, snow and ice for eight biomes. `catalog-wild.csv` lists them with biome, size and triangles. They sit in the same folders as the [town models](README.md) and are used the same way.

![The same town on bare ground, in boreal forest, in jungle and in snow](pictures/wild/town-in-biomes.jpg)

![All wild models](pictures/wild/all-models.jpg)

## Leave room to play

A forest at real density hides the heroes. These rules keep it playable for the game camera, 25 m away and 50 degrees down:

- **Clearings** are 18 m across or more, and **paths** 5 m wide. Only plants under 0.5 m grow there, and few of them.
- **Trees** stand in groves of 3 to 8 with open ground between: about 200 per hectare in boreal forest and 60 in jungle, plus a few tree ferns and bananas.
- **On the camera side**, a tree hides 0.84 m of ground for each meter of its height. Keep that much space between it and a path or clearing.
- **Ground plants** grow in patches of one main plant. An even sprinkle looks like clutter.
- **At a zone border**, a wall of plants about 14 m deep, open only for the rails (20 m) and a gate (6 m). `Tree_ThicketConifer`, `Tree_ThicketSnow`, `Tree_ThicketLeafy` and `Tree_ThicketJungle` are ready-made pieces, about 6 m long, that block heroes along their whole length. Mix them with single trees and turn them a little, or they look like hedges.

With these rules, plants hid no hero on the paths and clearings of three test forests. Inside groves the game still has to fade a tree that covers a hero.

![The three test forests from above](pictures/wild/layouts-from-above.jpg)

![A zone border with the rails and a gate](pictures/wild/zone-border.jpg)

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

Trees block at the trunk, and stones, drifts and logs block with their outline. Thickets block along their whole length. Heroes walk through all `Plant_` models. The broken blocks have no collision, because their pieces are meant to become bodies. `source/wild_collision.py` makes the shapes.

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
