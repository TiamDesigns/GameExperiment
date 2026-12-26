# 6.1: A hero can walk through both towns, up the platform stairs and onto the train

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-40b3rn` at `9602dcc` |
| Result | Works in Godot 4.8 with a stand-in hero |

## What was done

- **Models are solid.** 100 of the 112 environment models carry simple solid shapes inside their own file. The other 12 are small plants that heroes walk through.
- **The platform has stairs, and a bridge folds down to the train.** Before, there was no way from the street to the deck.
- **A stand-in hero walks with the arrow keys** in both towns. It shows through walls that hide it, and the station roof hides while a hero is under it.
- **Heroes can't get into the train's way.** The line is closed until the train has stopped and its ramps are down. The town has invisible borders, so nobody walks off the ground.

Main files: `Art/Environment/source/collision.py` makes the shapes. In `Art/GodotLook/train_look/`, `walker.gd` is the hero, `tools/build_town.gd` places the stairs, bridge and borders, and `tools/test_walking.gd` is the test.

| | Before | After |
|---|---|---|
| Solid shapes in the environment models | 0 | 695, on 100 of 112 models |
| Way from the street to the train deck | None | Two stairs and one bridge |
| Walking test | None | 15 checks in two towns |

## Evidence

**A hero can walk from the street to the train.** Frames from the running town scene. The red capsule is the stand-in hero: the foot of the stairs (1), the top (2), the platform with its roof hidden (3), the bridge (4) and the deck (5, 6).

![Six frames of the walk](walk.jpg)

**The platform can be reached.** Same view before and after. Look at the right end of the platform.

![Station before and after](station-before-after.jpg)

**The models are solid.** Same view twice, with the solid shapes drawn in green on the right. Before this work, only the train had any. Roof edges are left out on purpose, because no hero reaches them.

![Solid shapes in the town](collision.jpg)

**The routes work.** Run on `9602dcc` with `godot --headless --fixed-fps 60 --path . -s train_look/tools/test_walking.gd -- town_arrival`, then with `night_town`. Both ended with exit code 0.

```
OK    Hero kept 7.9 m from the middle of the line until the train stopped
OK    Street, square and tower door (8 s)
OK    Stairs, platform, bridge, deck to the engine, and back down the other stairs (24 s)
OK    Home lane to the gate (8 s)
OK    Pilgrims' path to the altar (5 s)
OK    Moon gate (1 s)
OK    Through the wheel arch (3 s)
OK    Over the crossing to the works and the windmill (19 s)
OK    Up the stepped shrine (1 s)
OK    Tea pagoda's porch (1 s)
OK    Courtyard hall's porch (1 s)
OK    Back way from the square (3 s)
0 problems

OK    Round the rocks and through the wheel arch (6 s)
OK    Round the front of the engine (8 s)
OK    Station tower's door (1 s)
0 problems
```

**There are no traps or closed-off places.** A search spread out from the start over a grid of the ground. It reached 18,874 of 19,022 m² of free space in the arrival town, and 6,881 of 6,931 m² in the night town. Almost all of the rest is the flat top of rocks, walls and porches.

![Where a hero can go in the arrival town](walkable-map.png)

**The shapes fit the models.** 32 stand-in heroes walked at every solid model from all sides, and 1,807 stops were measured. In 95 of the 100 models no hero sank more than 5 cm into the visible surface. The worst is 14 cm, at the ruined viaduct. No solid shape sticks out more than 39 cm beyond what you see (the courtyard hall's porch).

![Every model from above. Grey is the model, red blocks, blue can be walked over](shapes.jpg)

**The hero stays visible.** On the left the station roof is hidden. On the right the hero is behind a house and shows as a pink shape.

![Roof hidden, and hero showing through a house](seeing-the-hero.jpg)

## Not tested

- Frame rate, and any real graphics card. All pictures were rendered on a processor. The arrival town now has about 1,060 solid bodies.
- The real heroes, a gamepad and split screen.
- The desert scene (`day_sand`) was built again and has the solid models, but no route was tested there.
- The final version ran only with Godot's standard physics. An earlier version also ran with Jolt.

## Problems and choices

Chosen without asking:

- Two new models, the platform stairs and the folding bridge.
- One bridge, at the front of the platform. A second one at the back would have landed on the camp on the deck.
- Small plants don't block, so heroes don't snag on them. Tree trunks, rocks and logs do.
- Buildings are solid, because the models have no rooms inside. Ladders can't be climbed.
- The line stays closed until the ramps are down. In a first version a ramp could push a hero into the ground.
- Some plants in the arrival town moved a little, because the stairs take up space.

Limits: nobody can ride the train while it moves. The train's side doors have ramps, but there is nothing to walk into behind them.

## Next

Open `Art/GodotLook` in Godot 4.8 and press F5. Press **3** for the arrival town, wait until the train has stopped, then press **G** and walk with the arrow keys.

The next step is to put the real heroes in place of the capsule. This branch builds on pull request 9, which has to merge first.
