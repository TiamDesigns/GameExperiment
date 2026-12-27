# 6.1: Every wheel outside the buildings is now the iron wheel

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 6.1, art style. There is no separate issue for this change |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `6.1-iron-wheels`, built on `main` at `b25ac62`, not pushed. The tests ran on the files in this commit |
| Result | Works in Godot 4.8 |

## What was done

- The old wheel had gold rims, open spokes and often a ring of points, which looked like the Rotary Club emblem. Wheels are now a smooth grey iron rim round a dark disc with five openings.
- 30 shrines, ruins, gates, street pieces and wheel-shaped plants and rocks were rebuilt with it. They keep the same place, size and collision rules.
- The train's 40 wheelsets and the workshop's spare wheel match them.
- The workshop's five loose gears are now iron wheels, and the gear painted on its floor is a flat picture of the same wheel.
- The circle under the spells and the wheels of the ghost trains match too. The ties in the circle no longer stick out like cogs.
- Buildings are not part of this change. The branch that gives them rooms removes most of their wheels.

The design is one function, `wheel()` in `Art/Environment/source/assets_faith.py`. The train uses the same one through `Art/Train/build/09_iron_wheel.py`.

## Evidence

**In the town, in Godot.** Top row before, bottom row after, same camera.

![Four town pieces before and after](town.jpg)

**On the train.** The running wheels, and the spare in the workshop. Top row before, bottom row after.

![Train wheels before and after](train.jpg)

**In the workshop, in Godot.** Top row before, bottom row after: the whole floor, the crane, and the shelf.

![Workshop gears before and after](workshop.jpg)

**Spells.** Top row before, bottom row after, at the same moment.

![Three spells before and after](spells.jpg)

**All 30 rebuilt pieces**, rendered in Blender, old on the left and new on the right.

![All rebuilt pieces, old and new](all-pieces.jpg)

**The models are clean.** The build check found no empty faces, loose points, shared edges or texture positions out of range in any of the 30 or in the train wheel.

**The game still works.** `python Tools/test_game.py`:

```
RESULT 61 tests, 0 failed
```

**Heroes can still walk the town.** `godot --headless --fixed-fps 60 --path Art/GodotLook -s train_look/tools/test_walking.gd -- town_arrival`:

```
0 problems
```

## Not tested

- Frame rate. The pictures come from a computer without a graphics card. A running wheelset went from 772 to 3,528 triangles, so 40 of them add about 110,000. They are mostly hidden under the train. The workshop went from 4,364 to 13,944, because even the small wheels on its shelf use the full model. A simpler wheel for those would be the first saving.
- Every spell. Three were pictured. The others use the same circle picture.

## Problems and choices

- yoyo asked for the "iron rim wheel". None of the eight concepts has exactly that name, so the Iron Box Wheel was used.
- The red hand wheels that open valves and brakes were left. They are handles, not train wheels.
- The workshop's gears were not wheels, but they were the closest thing to the Rotary emblem left on the train, so they were changed too.
- Three heroes wear wheels: the Engine Knight and two Star Timekeepers. Hero models are kept out of this repo, so their iron wheel versions are stored outside it, beside the current ones.
- The softened paint copies were remade at today's strength. They need another run of `soften_paint.py` when the new strength is chosen.
- The pictures in `Art/Environment/previews` still show the old wheels.
- A few loose stones moved in the rebuilt ruins, because the builder scatters them again.
- The other seven wheel designs are kept for later zones, outside the repo.

## Next

Open `Art/GodotLook` in Godot, press F5, then 3. The Shrine of the Wheel stands beside the tea pagoda.
