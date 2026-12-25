# 6.1: The train follows the new concept art, glows from below and opens in Godot

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1 (art style), in part. No issue exists for it yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-puef4s` at `89fd783`. Only this report changed after it |
| Result | Works |

## What was done

- **Before:** the train in `Art/Train` followed the first concept sheet, had four cars and was exported for Unreal.
- **After:** it follows TiamDesigns's new concept art. Car 1 has a tall chimney, a long fuel hole and a brass-trimmed prow. A new car 2 carries a large boiler. The hero camp, armor forge and train workshop are on cars 3 to 5.
- A blue spirit aura lies under the train as separate pieces, so the game can animate it or turn it off.
- The parts are now `.glb` files for Godot in `Art/Train/Godot`, with a scene of the whole train. The `.fbx` files for Unreal are removed.
- A second pass followed TiamDesigns's review: bronze that shines and joins like the art, more rivets and rust, a lower lip and a full fence around the fuel hole, no ladder, and a thinner glow that leaves the wheels dark. Seven metal maps (`_ORM.png`) are new.
- A third pass, also from TiamDesigns's review, placed every rivet by the plate it holds and gave the roof over the boarding doors new plates.
- [Art/Train/README.md](../../../Art/Train/README.md) explains how to use it.

## Evidence

![Before and after](before-after-hero.jpg)
The whole train before and after. The colored figures are the size of a hero.

![Before and after from the game camera](before-after.jpg)
The fuel hole and a battle deck from the game camera, 24 to 25 m away.

![The other four cars](stations.jpg)
Cars 2 to 5: boiler, hero camp, armor forge and train workshop.

![Night, with the aura](night.jpg)
The spirit aura at night, drawn in Blender.

![The nose, first and second pass](second-pass-nose.jpg)
Second pass on the nose: joined bronze, plate seams with rivets, and wear.

![The side, first and second pass](second-pass-side.jpg)
Second pass on the side of car 1.

![The boarding roof, second and third pass](third-pass-roof.jpg)
Third pass on the roof over the boarding doors, from the game camera. Before, rivets sat on the gaps between plates.

![The nose, second and third pass](third-pass-nose.jpg)
Third pass on the nose. Rivets run in matching rows on both sides of each seam.

**Rivets sit on their plates.** `Art/Train/build/check_rivets.py` tests every rivet for flat support, gaps, covering parts and neighbours.

```
second pass: RIVETS total 1362, badly placed 514
third pass:  RIVETS total 1103, badly placed 4
```

**It opens in Godot 4.8.** `Art/Train/build/check_godot.gd` compared every part with its listed size, triangles, collision and attachment points, checked its texture, and dropped rays along the deck of the assembled train.

```
18 of 18 parts OK
deck ray: 741 points, 0 misses, floor 4.40 to 4.47 m
ALL OK
```

![Godot and Blender](godot.jpg)
Top: Godot 4.8 with plain lighting. Bottom: the Blender picture, which adds outlines and light bands.

**Heroes can walk it, and it can turn.**

```
turn 0 degrees at each gap: widest clear route through every car 3.3 m
turn 20 degrees at each gap: widest clear route through every car 3.2 m
clear floor beside the fuel hole, each side: ['3.1', '3.1'] m
hulls first touch at 23 degrees
```

![Walking route](walk.jpg)
The dark green is the open route, seen from above.

**The hull meshes are clean.** Carriage 2,356 and engine 3,014 faces after retopology, all four-sided, with no open edges.

## Not tested

- Godot's Forward+ renderer, frame rate, and any graphics card. The test ran without one, in the Compatibility renderer.
- A real character walking on it in a game.
- A full rebuild from the scripts in this folder.

## Problems and choices

- **Stations stay on cars 3 to 5.** The new art shows empty decks there, but TiamDesigns asked for stations earlier.
- **The front ballistas are gone**, because the new art has the chimney there. Two remain on the last car.
- **The tall chimney and boiler can hide a hero** standing behind them. The game should fade them.
- **The train is longer:** about 92 m, and it needs curves of about 42 m radius.
- **The bronze turned black in Godot** when it was fully metal, because the scene had no sky to reflect. The materials now use the metal map at 0.35 strength.
- **Bigger pipes between the cars touched at 17 degrees.** They were moved and made shallower.
- **A plate was missing under one side of the nose.** The step that removes hidden faces deleted it by mistake. Fixed.
- **Four rivets on the engine still fail the strict rivet check** by a small margin: one beside a pipe, two by the front windows and one on the chimney.
- **The fuel hole has no gate**, so coal has to go over the rail.
- **Smoke isn't modelled.** Attachment points mark where it starts.
- **Godot's automatic simplifying broke the engine's aura.** The scene turns it off for the aura.
- The concept art is AI-made, so it isn't in the repo.
- The other rules and folders in this repo still describe Unreal.

## Next

Open `Art/Train/Godot/train_on_track.tscn` in a Godot 4.8 project that contains `Art/Train/Godot` and `Art/Train/Textures`. The outline and light shader for Godot is being made separately.
