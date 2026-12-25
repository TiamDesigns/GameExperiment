# Train style test

The real train in six art styles, to compare them. Nothing here replaces the current look.

Open `style_test.tscn` in the Godot look project and press F6.

| Key | What it does |
|---|---|
| 0 | The look on `main` |
| 1 to 6 | Anime painterly, 16-bit pixel art, ink and wash, art deco poster, cozy low-poly, graphic / Arcane |
| G | Switch between the picture's camera and the game's 25 m camera |
| Arrow keys | Walk the stand-in hero in the game view |
| F | Show or hide the poster frame |

- Every color, line width and amount of texture is in the `looks()` table at the top of `style_test.gd`.
- `shaders/` has one surface shader for each style, plus the outline, the sky, the spirit ribbons and the last screen step.
- `meshes/` is made from the train's own parts by `tools/make_style_meshes.py`. Run it again when the train changes: `python3 tools/make_style_meshes.py ../train_look/train/Godot ../train_look/train/Textures meshes`
- `tools/take_pictures.gd` and `tools/make_sheets.py` make the comparison sheets.
