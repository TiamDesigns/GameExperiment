# Testing area

Walk around as any hero, or fly, and change the camera, lens, light and movement while playing.

**Start:** open `Game/project.godot` in Godot 4.8, open `testing_area/testing_area.tscn` and press **F6**. The keys are on the screen.

- **Add a hero:** put a `.glb` named `Class_Design.glb` in `heroes/`. It has to face +Z, with its feet at 0. `tools/hero_blend_to_glb.py` makes one from a class design. Copy the `.import` file of another hero next to it and rename it, so outlines and collision are added. The painted heroes are not in the public repo yet, so a fresh copy shows the game's block figure instead.
- **Add or move scenery:** open `world/test_town.tscn` and move things in the editor. New models need the same import script (Import tab, Import Script: `import/nt_prop_import.gd`).
- **Add a slider:** one line in `nt_test_settings.gd`, then use it in `_apply()` in `nt_testing_area.gd`.
- **Saved looks** are small text files in `looks/`, so they can be shared.
- **Starting values** for the camera and movement come from `camera/hero_camera_settings.tres` and `heroes/hero_settings.tres`. The sliders never change those files.
- **Tests:** `python Tools/test_game.py testing_area`. With a window: `tests/check_every_setting.gd` (every slider changes the picture) and `tests/measure_speed.gd` (frames per second).

The town is made of Tiam's models from `Art/`, copied into `models/`.

The parked and the moving train are the game's own `train/train.tscn`, so changes to it show up here by themselves. The train keeps Tiam's own paint: the "Painted light" sliders change the town and heroes, but not the train. The ink lines around scenery are the ones the game uses. Heroes have their own.
