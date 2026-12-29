# The Night Train: look test

Made for Godot 4.8 (standard) with the Forward+ renderer and Effekseer for Godot 4 plugin 1.80.5.1. It is a separate project, so it can't clash with the game.

**Open it:** in Godot's project list choose Import, pick `project.godot`, wait for the first import, then press F5.

| Key | What it does |
|---|---|
| 1 / 2 / 3 | Day scene / night town / the train arriving in town |
| Space, F (scene 3) | Play the arrival again, film cameras on or off |
| R | The picture's camera |
| B | Perfect burn on or off: blue fire, blue windows and the blue light under the train |
| G | Play from the game's 25 m camera with a stand-in hero |
| Arrow keys, C, T, V (after G) | Walk through the town and on the train, change the camera, turn it round the train, switch the smoke's clear view on or off |
| Right mouse + W A S D, Q E, Shift | Fly around, down and up, faster |

The window title shows frames a second.

## The train arriving in town

`train_look/scenes/town_arrival.tscn` is a planned railway town. `arrival.gd` drives the train in, stops it at the platform, opens the doors and drops the ramps. Its settings are on the scene's top node: starting distance, speed, braking and film length.

- **Record it:** `godot --path . --write-movie out.avi --fixed-fps 30 res://train_look/scenes/town_arrival.tscn -- film`. Godot closes when the film ends.
- **Move a building:** edit the lots in `tools/build_town.gd` and run `godot --headless -s train_look/tools/build_town.gd`. It reports overlapping buildings and anything the train would hit. Why each building stands where it does is in `docs/reports/2026-12-25-6.1-train-arrives-in-town/report.md`.

- **Hills:** the land's shape is in `land()` and the `RISES` list of `tools/build_town.gd`. The line, the station and the gate stay level, and every building gets a level place of its own. The same heights are used for the picture, the floor heroes walk on and the grass.
- **Grass and bushes:** `meadow.gd` grows the grass when the scene opens, `short_tufts` and `tall_tufts` on the `Meadow` node set how thick it is. `growth()` and `green()` in `tools/build_town.gd` decide where patches of grass and bushes stand.
- **Softer paint:** `soft_paint` on an `nt_look.gd` node swaps the color textures for the calmer copies in `train_look/soft/`. Run `python train_look/tools/soften_paint.py` after a model's texture changes, because the copies only fit the layout they were made from. The file's top explains how. `TOWN_MIX` in it sets how much brick, stone and tile shows on town pieces, and `TRAIN_MIX` does the same for the train.
- **Houses:** `nt_house.gd` opens doors, lights rooms and hides the upper part of a house while a hero is inside. `nt_townsfolk.gd` gives every room somebody who lives there. See "Rooms and doors" in `Art/Environment/README.md`.

## Walking in the towns

Press G, then use the arrow keys. In scene 3 the hero starts in the station yard. The stairs at both ends of the station lead to the platform, and a bridge folds down from the platform to the train's deck when the train has stopped.

- **Models** bring their own collision, see `Art/Environment/README.md`. Floor, track bed, low walls and the invisible town borders are under each scene's `Walking` node, written by `walking()` in `tools/build_scenes.gd`.
- **The hero** is `walker.gd`, a stand-in capsule. Swap in the real hero as a `CharacterBody3D` and add it to the `heroes` group. `walker.gd` also hides a roof while its hero stands under it, and shows the hero through walls.
- **The moving train** never touches heroes: `LineBarrier` keeps them off the line until the ramps are down. Heroes can't ride the train while it moves.
- **Test after moving buildings:** `godot --headless --fixed-fps 60 --path . -s train_look/tools/test_walking.gd -- town_arrival` walks the main routes and names any that are blocked. `test_doors.gd` in the same folder does the same for every door.

## Move it into the game project

Copy the `train_look` folder and `addons/effekseer`. Then copy the two entries under `[shader_globals]` from `project.godot`, because the shaders need them. Paths start with `res://train_look/`, so keep the folder's name and place.

- **Paint any model:** put it under a node with `nt_look.gd`. It keeps the model's textures and adds the light steps. `aura_strength` 0 turns the blue light off for good.
- **Furnace fire:** `nt_furnace_fire.gd` draws the flames, sparks and light in the engine's pit. `level` is how high the fire burns, and 0 is out. `perfect` goes from 0, a normal orange fire, to 1, the blue perfect burn. It passes both on to the `painters` you give it, so the windows, the coal and the light under the train always match the fire.
- **Ink lines:** copy the `InkLines` node from a scene's camera to your own camera. They are thin and only run round the outside of an object, never on corners or details inside it. Everything under one `nt_look.gd` node counts as one object, so give each building, prop or character its own. A model without `nt_look.gd` gets a line too if its roughness is 0.55 or more.
- **Effects:** `effects/*.efkefc` go on an EffekseerEmitter3D node. The editable versions are `effects/source/*.efkproj`, for the Effekseer 1.80.8 editor.
- **Spirit wisps:** the `SpiritAura` node holds one wisp mesh per car and moves with the train. `drag` on `nt_wisp.gdshader` is 0 when the train stands and 1 at full speed. The older `FX_Spirit*` effects are no longer used.
- **Smoke that never hides players:** put `clear_view.gd` on the node that holds the smoke and steam emitters, and add every hero to the `heroes` group. `tools/measure_view.tscn` measures how much is hidden.
- **Looks:** sun, fog, glow and shadow color are on the `MainLight` and `Look` nodes. Line width is on `InkLines`.
- **If it runs slowly:** lower Project Settings > Rendering > Scaling 3D > Scale from 1.5 to 1.

`tools/build_scenes.gd` rebuilt the first two scenes from code and `tools/build_town.gd` the third. Running them again overwrites changes made by hand.
