# 6.1: the train and town show in Godot in the concept art's look, and smoke never hides the players

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-sojcdu` at the pull request's latest commit |
| Result | Works |

## What was done

- A small Godot 4.8 project, `Art/GodotLook`, shows the train on sand by day and in a town at night, with painted light, ink lines, shining bronze and the blue spirit glow.
- Smoke, steam, dust and glow are Effekseer effects.
- While there is a hero in the level, wind carries smoke off the far side of the train, puffs get smaller, and a plume that still crosses a hero fades. Without a hero the smoke looks like the concept art.
- Press G to walk a stand-in hero round the deck and C, T and V to change the camera and compare.

Main files: `train_look/nt_look.gd` (materials), `train_look/clear_view.gd` (smoke), `train_look/tools/build_scenes.gd` (writes both scenes).

## Evidence

**The look.** Drawn by Godot 4.8 from the picture's camera.

![Night town and day sand](day-and-night.jpg)

**The game's camera**, 25 m away, with the finished train and town models.

![Game camera](game-camera.jpg)

**Smoke no longer hides the hero.** The red capsule is a stand-in, 1.8 m tall. Left is the smoke as in the concept art, right is the clear view.

![Smoke before and after](smoke-before-after.jpg)

`train_look/tools/measure_view.tscn` measures how much light passes through the effects, over the hero's body. Each camera was tried from 8 directions at 14 places on the deck, 112 spots in all. "Hidden" means under 30% shows through.

| Camera | Hidden before | Hidden after | Worst spot after (day / night) |
|---|---|---|---|
| Game, 25 m, 50 degrees down | 13% | 0% | 72% / 85% shows through |
| Steep, 25 m, 60 degrees | 17% | 0% | 65% / 66% |
| Far, 55 m, 50 degrees | 12% | 0% | 70% / 75% |
| Close, 12 m, 45 degrees | 12% | 0% | 79% / 88% |
| Low, 8 m, 22 degrees | 4% | 0% | 78% / 78% |

**Opens from GitHub.** A fresh clone imported twice in Godot 4.8 on Linux and ran, with no errors.

**Keys.** A script pressed G, the arrows, C, T, V and R, and checked the hero, camera and smoke after each. All did what the README says.

**Speed.** The version before the smoke change ran at 240 FPS or more from both cameras at about 1080p on an RX 9070 XT, vsync off.

## Not tested

- Speed on the target RX 6700 XT, and speed of this exact version on a real graphics card.
- A moving or turning train, more than one hero at a time, sound, and an exported game.
- macOS: the Effekseer plugin here has only its Windows and Linux files.

## Problems and choices

- This is a look test, not the game's Godot project, so it can't clash with the testing environment that is being made.
- The Effekseer for Godot 4 plugin 1.80.5.1 (MIT license) is included. TiamDesigns said both owners chose Effekseer.
- `.gitattributes` now sends `.so` and `.dll` files to Git LFS, and `.gitignore` skips Godot's `.godot` folder.
- The before and after pictures of the smoke show earlier train and town models. The numbers don't depend on the models, because only the smoke, steam, dust and glow are drawn for them.

## Next

Import `Art/GodotLook/project.godot` in Godot 4.8 and press F5. `Art/GodotLook/README.md` says how to move the look into the game.
