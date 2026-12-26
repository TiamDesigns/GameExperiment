# Environment assets for The Night Train

110 models for Godot 4.8: buildings, shrines, ruins, trees, plants, rocks and props. This is the second version, repainted and with new plants to match TiamDesigns' picture of the night town. `catalog.csv` lists them all with size, triangles and group.

![The night town](pictures/town-night.jpg)

## Use a model in Godot

1. Copy the `SM_<Name>.glb` files you want from `Godot/` and their pictures from `Textures/` into the game, keeping the two folders next to each other. The models look for their pictures in `../Textures`. `T_Env_Leaves.png` and `T_Env_Glow.png` are shared, so always take them.
2. Put the model under a node that has the painted look script, `nt_look.gd`. It adds the stepped light, the shiny brass and the leaf shader, the same way as for the train. The script and its shaders are in the Godot look project, [`Art/GodotLook`](../GodotLook/README.md), under `train_look/`. That project already shows 24 of these models in a town.
3. Without that script the models still show up with their colors, leaves and lights, but flatter.

- 1 unit = 1 m, a person is 1.8 m. Doors face +Z in Godot (-Y in Blender). The origin is on the ground.
- The game camera is 25 m away and looks down 50 degrees. Each model has a picture from that angle, `<Name>_top.jpg`.

![A town square by day and by night, from the ground and from the game camera](pictures/town-square-day-night.jpg)

## What is in the folders

| Folder | What is in it |
|---|---|
| `Godot/` | `SM_<Name>.glb`, the models for Godot |
| `Textures/` | `T_<Name>_D.png` color, `T_<Name>_ORM.png` metal map (green = roughness, blue = metal), and two shared pictures: `T_Env_Leaves.png` and `T_Env_Glow.png` |
| `Blender/` | `SM_<Name>.blend`, to edit a model by hand |
| `previews/` | Two pictures of every model, made in Godot |
| `pictures/` | Overview sheets, the town and before and after |
| `source/` | The Python that builds everything |

## Wild models

68 more models for the land between the towns, with light trees for forests and an ice block to smash, are described in [WILD.md](WILD.md).

## Materials

| Name | On | Notes |
|---|---|---|
| `M_Painted_<Name>` | Walls, wood, stone, metal | One color texture per model |
| `M_Env_Leaves` | All leaves, grass and ferns | Cut-out cards with one shared neutral texture. The color is in the vertex colors. |
| `M_Env_Glow` | Windows, flames, berries, runes | One shared texture |
| `M_Env_Veil` | The light inside `Ruin_WheelArch` and `Ruin_Portal` | `nt_look.gd` gives it moving light |

- Glow rule: bright cyan means a player can use it. Decoration uses the dim version.
- The roof of `Rail_StationHall` is its own part, `SM_Rail_StationHall_Roof`, so the game can fade it when a hero walks under it.
- Brass follows the train: the same bronze colors, tarnish and polished edges.

## Build or change a model

Install Python 3.13 and `pip install bpy==5.2.6 pillow scipy numpy opencv-python-headless`. Then:

```
cd source
python atlas.py ../Textures                      # the shared leaf and glow pictures
NT_OUT=out NT_SHARED=../Textures python run.py --fast Town_Well
```

Leave out `--fast` for full quality. Each model is one function in `assets_town.py`, `assets_nature.py` or `assets_faith.py`. `foliage.py` makes leaf clumps, `nt_look.py` holds the colors and paint, and `assets_faith.py` holds the railway signs (wheel, spike, ticket, track, stack, lantern, flame).

## Not done

The version 1 models for Unreal (`.fbx`) are gone from this folder, but Git still has them in its history.

There is no collision, and there are no lighter versions for distance (LODs, though Godot makes its own on import) and no normal maps. Frame rate on the RX 6700 XT hasn't been measured.
