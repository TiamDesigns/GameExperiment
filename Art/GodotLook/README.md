# The Night Train: look test

Made for Godot 4.8 (standard) with the Forward+ renderer and Effekseer for Godot 4 plugin 1.80.5.1. It is a separate project, so it can't clash with the game.

**Open it:** in Godot's project list choose Import, pick `project.godot`, wait for the first import, then press F5.

| Key | What it does |
|---|---|
| 1 / 2 | Day scene / night town |
| R | The picture's camera |
| G | Play from the game's 25 m camera with a stand-in hero |
| Arrow keys, C, T, V (after G) | Walk, change the camera, turn it round the train, switch the smoke's clear view on or off |
| Right mouse + W A S D, Q E, Shift | Fly around, down and up, faster |

The window title shows frames a second.

## Move it into the game project

Copy the `train_look` folder and `addons/effekseer`. Then copy the two entries under `[shader_globals]` from `project.godot`, because the shaders need them. Paths start with `res://train_look/`, so keep the folder's name and place.

- **Paint any model:** put it under a node with `nt_look.gd`. It keeps the model's textures and adds the light steps. `aura_strength` 0 turns the blue light off.
- **Ink lines:** copy the `InkLines` node from a scene's camera to your own camera. They are thin and only run round the outside of an object, never on corners or details inside it. Everything under one `nt_look.gd` node counts as one object, so give each building, prop or character its own. A model without `nt_look.gd` gets a line too if its roughness is 0.55 or more.
- **Effects:** `effects/*.efkefc` go on an EffekseerEmitter3D node. The editable versions are `effects/source/*.efkproj`, for the Effekseer 1.80.8 editor.
- **Smoke that never hides players:** put `clear_view.gd` on the node that holds the smoke and steam emitters, and add every hero to the `heroes` group. `tools/measure_view.tscn` measures how much is hidden.
- **Looks:** sun, fog, glow and shadow color are on the `MainLight` and `Look` nodes. Line width is on `InkLines`.
- **If it runs slowly:** lower Project Settings > Rendering > Scaling 3D > Scale from 1.5 to 1.

`tools/build_scenes.gd` rebuilt both scenes from code. Running it again overwrites changes made by hand.
