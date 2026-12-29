# 6.1: The town's buildings have rooms, working doors and people who walk out of them

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 6.1, art style. There is no separate issue for this change |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `6.1-real-town-buildings`, built on `main` at `b25ac62`, not pushed. The tests ran on the files in this commit |
| Result | Works in Godot 4.8 |

## What was done

- **Rooms:** 16 buildings (14 houses, the station and the windmill) have a furnished room behind a real door. The corner inn has two.
- **Doors and people:** doors swing open when somebody comes near. Every room has a resident who comes out, strolls and goes home. When a hero goes in, the upper part of the house disappears so the player can see the room.
- **Wheels:** gone from every building that isn't religious. Only the sacred station tower and the stepped shrine keep them, as iron rim wheels.
- **No more fire inside:** windows show calm lamplit rooms with curtains. The workshop's sheet of flame is now a forge with embers, and ordinary chimneys no longer burn.
- **Wall texture:** bricks, stones and roof tiles are back at about two thirds of their old strength, without the specks.

The models come from `Art/Environment/source/` (`assets_rooms.py` is new). In Godot the work is done by `nt_house.gd`, `nt_townsperson.gd` and `nt_townsfolk.gd` in `Art/GodotLook/train_look/`. The 30 other iron wheel pieces come from the wheel work and have their own report, `docs/reports/2026-12-27-6.1-iron-wheels/report.md`.

## Evidence

All pictures are from Godot. "Before" is `main`.

**The town, same cameras.** Look at the roofs, the windows and the people in the street.

![Main street and market square, before and after](town-1.jpg)
![Homes and corner inn, before and after](town-2.jpg)

**Nothing looks on fire.** The workshop is the clearest case.

![Workshop and works yard, before and after](fire.jpg)

**Wall texture.** The full paint, the cleaned-up version and the new setting on the same models. The new one keeps the stones, bricks and tiles but not the grit.

![Three texture strengths side by side](wall-texture.jpg)

**Somebody walks out of the bazaar** and the door closes behind them.

![Four frames of a person leaving a building](leaving-the-house.jpg)

**Rooms in the town.** The first two pictures show people in open doors. The others show the view while a hero (the red stand-in) is inside.

![Open doors and rooms in the town](rooms-in-town.jpg)

**All 16 buildings, and their rooms in the same order.**

![All 16 buildings](all-buildings.jpg)
![All 16 rooms with the upper part taken off](all-rooms.jpg)

**Every door works.** `godot --headless --fixed-fps 60 --path . -s train_look/tools/test_doors.gd` sends a person and a hero in and out of all 17 rooms and pushes the hero against the walls:

```
16 buildings
0 problems
```

**A whole town of people works.** The same test with `-- town_arrival` runs the town for two minutes:

```
OK    23 people live in 21 houses
OK    23 of 23 came out within 120 s, and went home 98 times
0 problems
```

**Heroes still get everywhere.** `test_walking.gd` walks 14 checks in `town_arrival` and 3 in `night_town`: `0 problems` in both. `build_town.gd` found no overlapping buildings among 352 placed pieces.

**The models are clean.** The build check found no empty faces, loose points, shared edges or texture positions out of range in any of the 16.

## Not tested

- Frame rate. The pictures come from a computer without a graphics card. Room lamps only burn while a door is open or a hero is inside, to keep the cost down.
- The real heroes. The tests use the red stand-in capsule.
- `Game/`. It holds older copies of seven of these houses, which were not replaced.

## Problems and choices

- The tea pagoda and the station were counted as not religious, so they lost their wheels. The boiler house keeps the working wheels under its boiler.
- The townspeople are stand-ins made of simple shapes. They walk through heroes, so nobody can be shut in.
- The train keeps the calmer texture setting it had, so heroes stay easy to see on deck.
- One home in each building: upper floors are not modelled inside.

## Next

- The combined scene picks up these files. To try it now, open `Art/GodotLook/project.godot`, run `train_look/scenes/town_arrival.tscn`, press G and walk into a house with the arrow keys.
- Texture strength is one line, `TOWN_MIX` in `Art/GodotLook/train_look/tools/soften_paint.py`.
- Real townspeople can replace the stand-ins once they are designed.
