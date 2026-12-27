# Model assets and styles

Start here to use, match or add 3D models. These are source files made in Blender. **The train and all the environment models open in Godot 4.8.** TiamDesigns has not reviewed the finished models, so shapes and colors may still change.

| Folder | What is in it |
|---|---|
| [Style](Style/README.md) | The look: art direction, colors, outlines, and rules for the game camera |
| [Train](Train/README.md) | The five-car train: 18 parts and a track piece as Godot files, a ready scene, textures, sizes, collision and attachment points |
| [Environment](Environment/README.md) | 112 buildings, shrines, ruins, trees, plants, rocks and props as Godot files, with collision, textures and pictures |
| [Creatures](Creatures/README.md) | Six monsters with skeletons and idle animations, as Godot and Blender files |
| [Palettes](Palettes/README.md) | Night colors and light for 12 zones, as data |
| [GodotLook](GodotLook/README.md) | A Godot 4.8 project that shows the train and town in the concept art's look, with smoke, steam and glow |

![Train and town together](Environment/pictures/town-night.jpg)

## Get the files

The models, textures and pictures are in Git LFS. If one opens as a few lines of text, run:

```
git lfs pull --include="Art/**"
```

That downloads about 535 MB, or about 300 MB for `Art/Environment` alone. For the pictures only, about 25 MB, use `--include="Art/**/*.jpg"`.

## Find a model

[Environment/catalog.csv](Environment/catalog.csv) lists every environment model with its size in meters, triangles and texture size. The overview pictures are in [Environment/pictures/sheets](Environment/pictures/sheets), and [Environment/previews](Environment/previews) has a picture of each model from the side and one from the game camera's angle (`_top`). The train's parts are in [Train/asset-manifest.json](Train/asset-manifest.json).

## Make a model that matches

1. Read [Style/README.md](Style/README.md) and [Style/top-down-readability.md](Style/top-down-readability.md).
2. Look at the closest existing model and its pictures.
3. Use 1 Blender unit = 1 m. A person is 1.8 m. Doors face -Y, and the train faces +X.
4. Reuse the colors in `PAINTS` in [Environment/source/nt_look.py](Environment/source/nt_look.py), and the signs in [assets_faith.py](Environment/source/assets_faith.py).
5. Check it from the game camera beside its neighbors.

## Before you change or import anything

- `.blend`, `.glb`, `.png` and `.jpg` files are lockable. Lock a file before you edit it (`AGENTS.md` section 4).
- The train's cars touch at a 23 degree bend, so track curves need a radius of about 42 m or more. The Unreal test loop is too tight for it.
- There are no normal maps, and no lighter versions for distance (LODs). Godot makes its own LODs on import.
