# Train style test

The real train in six art styles, to compare them. Nothing here replaces the current look.

Open `style_test.tscn` in the Godot look project and press F6.

| Key | What it does |
|---|---|
| 0 | The current look |
| 1 to 6 | Anime painterly, 16-bit pixel art, ink and wash, art deco poster, cozy low-poly, graphic / Arcane |
| B | Switch between woods and snow |
| G | Switch between the picture's camera and the game's 25 m camera |
| Arrow keys | Walk the stand-in hero in the game view |
| F | Show or hide the poster frame |

- Every color, line width and amount of texture is in the `looks()` table at the top of `nt_style.gd`.
- `PLANTS` in `style_test.gd` says which trees, rocks and plants stand around the track in the woods and in the snow, and how many.
- `shaders/` has one surface shader for each style, plus the outline, the sky, the spirit ribbons and the last screen step.
- `meshes/` is made from the train's own parts by `tools/make_style_meshes.py`. Run it again when the train changes: `python3 tools/make_style_meshes.py ../train_look/train/Godot ../train_look/train/Textures meshes`
- `tools/take_pictures.gd` and `tools/make_sheets.py` make the comparison sheets.

## Use a style on other models

`nt_style.gd` is a kit. Style is 1 to 6, as in the keys above.

```gdscript
NTStyle.apply(some_node, 1)                                  # every model below the node, MultiMeshes too
NTStyle.light(self, $Camera3D, 1)                            # sun, sky, fog, outlines, screen effect
$Ground.material_override = NTStyle.ground(1, {"ground_far": Color("e8f0f4")})
```

Models are told apart by material name:

| Material | Treated as |
|---|---|
| `M_Env_Leaves` (or any cut-out material) | Leaves. Art deco and low-poly show only the solid middle of each clump |
| `M_Env_Glow` | Lit by its own texture |
| `M_Env_Ice` | Ice, with the model's own light and dark in the style's color |
| `M_Env_Snow` | Snow. It keeps its own white instead of the style's forest tint |
| Anything else | A painted surface. A metal map with blue 1 is brass and 0.5 is steel |

The train's own parts are skipped, because their versions are in `meshes/`.
