# 1.4: The game runs with TiamDesigns's new train, night town and Godot effects

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 1.4 |
| Agent and person | Claude for yoyo |
| Branch and tested commit | `1.4-tiams-train` at `e70ad68` (local, not pushed) |
| Result | Works |

## What was done

- The game now uses the new five-car train: engine, boiler, camp, forge and workshop. It is 92 m long, was 75 m, and still runs on two sets of tracks.
- The painted look, ink lines, chimney smoke, steam, brake dust and blue spirit light are on the moving train.
- A hero can walk through the night town beside the train.
- The coal controls were moved, because the new fire box blocked the brake lever.
- `main` was merged into this branch. The copy on the PC got the game files and the `Art` folder only.

Levels: `Game/levels/test_town.tscn` (night town) and `Game/levels/test_heroes.tscn` (train by day). Main files: `Game/train/nt_train.gd`, `Game/train/nt_train_effects.gd` and `Game/train_look/`, a copy of `Art/GodotLook/train_look`.

## Evidence

**The new train, town and effects show in the game on the PC** (Windows, RX 6700 XT).

![The new train by day on the PC](pc-train-by-day.jpg)
*The moving train with chimney smoke, steam, dust and ink lines.*

![The night town on the PC](pc-night-town.jpg)
*The train in the night town, with the blue spirit light. The cloud seam is at the top right.*

![The edge of the town](pc-town-edge.jpg)
*The last car in the town level. The ground ends behind it, at the top left.*

**The coal controls and the map table can be reached.** These pictures, and the two wider ones, come from the running game on Linux with a software renderer.

![The new train by day](train-by-day.jpg)
*The five cars by day, with ink lines and smoke.*

![The night town](night-town.jpg)
*The night town with the game's own train.*

![The town from the game camera](town-game-camera.jpg)
*The same town from the camera a player uses.*

![The fire and the brake](fire-and-brake.jpg)
*The new fire box, with the coal controls in reach.*

![The map table](map-table.jpg)
*The track laying map table still fits, beside the boiler.*

**All automatic tests pass.**

| Where | What | Result |
|---|---|---|
| Linux | `python Tools/test_game.py`, with coal, testing area, track laying and effects added | 59 tests, 0 failed |
| Windows, RX 6700 XT | The same import and test steps, with the seven test files at once instead of through the script | 49 tests, 0 failed |
| Linux | `python Tools/ci/check_repo.py` | 1616 files, 0 problems |

The PC runs fewer tests because the track laying and effects folders are not on it.

**It is fast on the PC.** RX 6700 XT, 1920x1080 window:

| Level | Frames a second | Slowest frame |
|---|---|---|
| Train by day | 323 | 3.9 ms |
| Night town | 236 | 4.8 ms |
| Coal | 340 | 3.7 ms |
| Hill | 304 | 4.2 ms |
| Testing area | 466 | 3.5 ms |

**Heroes stay steady on it.** 25 heroes slid at most 0.2 cm in a 682 m lap, and at most 0.3 cm on the hill. The wheels stay within 1 cm of the rails, and the cars stay 30 cm apart in the tightest bend (42 m).

## What clashed

- **The PC's branch and `main`:** 19 files, mostly the Unreal version, the rules and the setup files. `main` was not merged there, so the PC's unpushed work is unchanged.
- **Two scripts called `NTLook`:** ours kept the name. The copied one is used without a class name.
- **Two copies of the Effekseer plugin:** the same version. The one from `main` is used.
- **Coal controls:** the brake lever was behind the new fire fence. The levers, fire opening and tray were moved.
- **Rules:** the change that a pull request no longer needs the other owner's approval was merged into the Godot rules.

## Not tested

- Smoke while driving the coal and hill levels on the PC. Those pictures were taken with the train standing still.
- A person playing it. The tests can't judge the feel.
- Track laying with the new train on Windows.

## Problems and choices

- The night sky has a visible straight seam through the clouds.
- The town's ground ends behind the last car, so the edge of the world shows from there.
- The engine and boiler fill the middle of their cars. Heroes fight in the 3.1 m wide sides and at the rear.
- The camp and the forge still block four of the 20 ladders, which are switched off.
- The front ballistas are gone. The two at the rear remain.
- The extra-sharp drawing and very large shadows in the original scenes were left out to save speed.

## Next

On the PC, double-click `PlayTrainTest.bat` (day) or `PlayTownTest.bat` (night town). TiamDesigns should decide about the sky seam, the town's edge and the four blocked ladders.
