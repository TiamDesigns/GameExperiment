# 6.1: The track has real rails, spikes, plates and stones, on straight line and bends

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 6.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-puef4s` at `7757b81`. The clean town was tested after merging `main` at `a31aec7` |
| Result | Works |

## What was done

- The track was plain boxes. It is now built from the parts a real track has, painted like the train.
- Rails have a head, web and foot. Each sleeper has iron end bands, two tie plates and four gold spikes.
- A bolted joint comes every 8.4 m, and a tie rod every 4.2 m. A low stone bed carries it all.
- Track in the game bends with the line and uses the same parts, so all levels get it.
- Bridges in the track laying level are 4.2 m wide instead of 2.9 m, so the stones don't hang over the edge.

Main files: `Art/Train/Godot/SM_Track_Straight.glb`, `SM_Track_Parts.glb`, `Art/Train/build/09_track.py` and `Game/track/nt_track.gd`.

## Evidence

**More structure, close by at night.** `night_town.tscn` in `Art/GodotLook`, same camera and light.

![Before and after, close by](before-after-near.jpg)

**It bends with the line.** `test_heroes.tscn` in `Game`, with the night town's light added for the picture.

![Before and after on a bend](before-after-bend.jpg)

**It stays calm from the game's camera**, 25 m away and looking down 50 degrees. The rails are the brightest lines and the stones stay close to the ground's color.

![From the game camera](game-camera.jpg)

**Up close**, every part can be seen.

![Rails, plates, spikes, a joint and a tie rod](close.jpg)

**In the night town** with the train.

![Night town](night-town.jpg)

**In the new clean town** (`town_arrival.tscn`, after merging pull request 20). The track has its own calmer color texture there, like the rest of the train. The walking test reports `0 problems`.

![Clean town](clean-town.jpg)

**On a bridge** in the track laying level.

![Bridge](bridge.jpg)

**Automatic tests.** The game's test runner in Godot 4.8 on Linux: `RESULT 64 tests, 0 failed`. Three are new:

- The rail pieces meet within 1.9 cm in the sharpest bend the train can take (42 m radius).
- No part of the track sticks out above the rails, so nothing can touch the wheels.
- Sleepers that are already there don't move when the player lays more track.

**Speed of drawing the track again**, for 1,205 m of line, on a cloud computer without a graphics card:

| | Before | After |
|---|---|---|
| First time | 11 ms | 22 ms |
| Again, with nothing changed | 4.8 ms | 1.2 ms |

**Triangles:** 20,732 in a straight piece of 16.8 m with both tracks. The game splits the line into blocks of 34 m, so blocks out of view are skipped.

`python3 Tools/ci/check_repo.py` found 0 problems.

## Not tested

- Frame rate on a real graphics card. The new track has far more triangles than the boxes had.
- Windows, and playing the levels by hand.

## Problems and choices

- The gold spikes, the iron bands and the stone bed are Claude's choices. The concept art shows bare sleepers on sand, without stones.
- Sleepers in the game are 0.84 m apart instead of 0.80 m, so both kinds of track match.
- The stone color is made for the night ground. On bright orange desert ground it looks more grey than the sand.
- The old line at the shrine and the track pieces among the town models keep their own simple look.
- `Art/Train/build/06_render.py` still draws the old boxes in the Blender pictures.

## Next

Run `PlayTownTest.bat` or `PlayTrainTest.bat` and look at the track from the hero's camera. If the frame rate drops, lower the stones first.
