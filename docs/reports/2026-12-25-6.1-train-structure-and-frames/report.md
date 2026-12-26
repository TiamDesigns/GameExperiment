# 6.1: Every part of the train is held up by something, and its bronze frames are cleaner

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1 (art style), in part. No issue exists for it yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-puef4s` at `85e2579`. Only this report changed after it |
| Result | Works |

## What was done

- **Windows behind the nose:** the opening now runs parallel to the bronze bars round it. The frame has an outer edge, a flat face and a lower inner step, and the glass behind it glows orange.
- **Bronze and iron edges:** every edge iron has a narrow beveled edge that catches the light. The cast joints at the corners of the prow cover the bar ends that used to poke out.
- **Underneath:** each car has side sills, bolsters over the bogies, cross-bearers and truss rods. A keel and two braces carry the prow.
- **Sides:** the tank hangs in four straps with riveted feet. The steam main runs behind the ladder and back into the hull instead of stopping in the open. Ribs stand beside the boarding bays.
- **Boarding roof:** it rests on a front beam with a braced bracket at each end. The old brackets went through the open doors.
- **Small parts:** lanterns hang from real arms, bunks have posts, and the ballistas, the tail lamp and the tools at the stations are attached.

Part names, attachment points, collision and the meaning of the metal maps are unchanged. The main file is `Art/Train/build/03_build.py`.

## Evidence

![Window frame before and after](window-shape.jpg)
The window frame without paint. The gap to the bars round it is now even.

![A car from below, before and after](frame-below.jpg)
A car from below. Look at the frame between the wheels, the roof bracket and the bunks.

![Side of car 1, before and after](tank.jpg)
Car 1. The tank has straps with feet, and the steam main returns to the hull.

![Boarding side, before and after](side.jpg)
The painted boarding side.

![Before and after in Godot](godot.jpg)
The exported files in Godot 4.8, before the outline and light shader.

**Nothing floats.** `Art/Train/build/check_structure.py` is new. It starts from the hull and follows every piece that touches something already held. It also checks that every pipe end leads into another part. It ran on both versions:

```
before: 71 pieces held by nothing, 20 of 86 pipe ends open
after:   0 pieces held by nothing,  0 of 86 pipe ends open
```

**Rivets sit on their plates.** `check_rivets.py`:

```
before: RIVETS total 1103, badly placed 4
after:  RIVETS total 1156, badly placed 1
```

**It opens in Godot 4.8.** `check_godot.gd` compared each part's size, triangles, collision and attachment points with the list, and dropped rays along the deck.

```
deck ray: 741 points, 0 misses, floor 4.40 to 4.47 m
ALL OK
```

**Walking and curves did not change.** The route through all cars is 3.3 m wide on straight track and 3.2 m on 20 degree bends, with 3.1 m on each side of the fuel hole. Cars touch at 23 degrees.

**Hull mesh.** The engine hull was remade by the retopology program because its window opening changed: 3,082 faces, 2 of them not four-sided, 0 open edges.

## Not tested

- A graphics card, the Forward+ renderer and the frame rate. The checks used Godot's Compatibility renderer without a graphics card.
- A character walking on the train.
- Whether the frame would really carry the weight. The check only proves that parts touch.

## Problems and choices

- The engine went from 40,277 to 45,627 triangles, and a carriage from 22,874 to 24,889.
- One rivet on the main chimney still misses the strict check by a little.
- A new pipe on the car ends first cost one degree of turning, so it was made slimmer.
- `Art/GodotLook` holds its own copy of the train. This pull request doesn't change that copy.

## Next

Open `Art/Train/Godot/train_on_track.tscn` to see it. The next step is to refresh the copy in `Art/GodotLook` once TiamDesigns likes this version.
