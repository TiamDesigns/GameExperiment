# 6.1: the real train can be compared in six art styles

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-hgaoil` at the pull request's latest commit |
| Result | Works |

## What was done

- **Before:** the train had one look, with rust, scratches, rivets and dark lines on every part.
- **After:** the same 3D train also shows as anime painterly, 16-bit pixel art, ink and wash, art deco poster, cozy low-poly and graphic / Arcane. The current look is style 0 in the test, for comparison.
- The Godot look project now has version 5 of the train, with refined plate frames, so its day and night scenes use it too.
- That version lights the nose windows itself, so `nt_paint.gdshader` no longer adds a second glow on top.
- **Fuller surroundings:** the first version of this scene had a bare field around the train. It now has two seasons, woods and snow, built from 39 new nature models plus the older oaks, bushes and ferns. Every style shows the same plants in the same places.
- `nt_style.gd` can put any environment model into any of the six styles, so other scenes can use it.
- Keys 0 to 6 switch the style live, B switches between woods and snow, and G switches to the game's camera with a stand-in hero.

Everything is in `Art/GodotLook/style_test/`. Its README lists the keys and files.

## Evidence

**The surroundings before and after**, in two of the styles.

![Bare field and full woods](before-after.jpg)

**Woods, from the style sheet's angle.** Drawn by Godot 4.8. Look at the bronze, the plates, the lines and how the train stands out from the plants.

![Seven looks in the woods](styles-woods.jpg)

**Snow**, from the same angle.

![Seven looks in the snow](styles-snow.jpg)

**From the game's camera**, 25 m away. The red capsule is a stand-in hero, 1.8 m tall.

![Seven looks from the game's camera](styles-game-camera.jpg)

**How busy the train looks.** This is the average brightness step between neighboring pixels on the train in the game view, from `tools/make_sheets.py`. It is a rough guide to "too much going on", not a measure of taste.

| Style | Compared with now | Lines | Rivets |
|---|---|---|---|
| Cozy low-poly 3D | 52% | none | hidden |
| 16-bit retro pixel art | 60% | silhouettes | hidden |
| Anime / Ghibli painterly | 62% | silhouettes, thin | hidden |
| Stylized graphic / Arcane | 87% | silhouettes, thin | shown |
| Now | 100% | all edges | shown |
| Vintage art deco poster | 106%, partly from its paper grain | silhouettes, thin | hidden |
| Dark gothic / ink and wash | 237% | all edges, plus pen hatching | shown |

**How full it is.** Real densities are from the biome research done for this project. The scene has fewer trees than a real forest, because at full density the crowns hide most of the train.

| Season | Trees a hectare in the scene | In a real forest |
|---|---|---|
| Woods | about 230 | 438, temperate forest |
| Snow | about 210 | 2,000 thin trunks, boreal forest |

**It runs.** The project imported twice in Godot 4.8 on Linux with no errors. A script pressed 0 to 6, B, G and F and checked the style, camera and hero each time.

## Not tested

- Speed on a real graphics card. The pictures were drawn without one.
- How the pixels and pen lines look while the camera moves. Both can shimmer.
- Heroes, enemies and the town in these styles.
- Walking among the plants. The models carry collision, but this scene only draws them.
- The day, night and town scenes with version 5. Only its look in this test scene was checked.

## Problems and choices

- Ink and wash can't follow the rule of thin lines on silhouettes only, because the style is made of lines.
- The spirits and tickets on the style sheet are left out, because this compares the train.
- The smoke and the blue light have a simpler shape than on `main`, so each style can draw them its own way.
- The style sheet is AI-made, so it isn't in the repo.

## Next

- Pick one or two styles to carry on with. Parts can be mixed, such as the current model with the anime style's clean plates.
