# 6.1: The night town has the clean look, gentle hills and thick grass

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 6.1, art style. There is no separate issue for this change |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/clean-town-179836030019471` at the commit after `5e4b16c`, which only packs the ground files smaller, scene `Art/GodotLook/train_look/scenes/town_arrival.tscn` |
| Result | Works in Godot 4.8. Speed on a real graphics card is not measured yet |

## What was done

- The town now has the look picked from the comparison: thin outlines, softer paint, plain ground, fewer small things and a brighter night.
- The land is no longer flat. The town climbs gently to the square and the tower, and low hills lie around it. The highest is 4.5 m.
- Grass grows in patches, short at the edges and tall in the middle. Before, it was an even sprinkle.
- Plain green bushes stand in groups in the fields and along the sides and backs of houses. A few of the glowing blue and orange ones are left as accents.
- Carts, crates, banners, signs, jars, loose boulders and dead trees are gone from the town.

The land and planting are in `tools/build_town.gd`, the grass in `meadow.gd`, and the softer paint in `soft/`, made by `tools/soften_paint.py`.

## Evidence

**The whole town.** Both halves are the same camera at the same moment. "Before" is `main` at `736b066`.

![The town from above, before and after](from-above.jpg)

**The fields behind the houses.** The grass now has tall and short patches, and the ground rises towards the town.

![The fields, before and after](fields.jpg)

**A hill beside the first engine.** The land climbs behind the engine to the trees on the right.

![The hill, before and after](hill.jpg)

**The home lane.** Houses stand level, and the path and grass meet cleanly.

![The home lane, before and after](homes.jpg)

**Heroes can still walk everywhere.** The walking test sends a stand-in hero along the town's routes and checks where the feet end up. Two new routes go over the hills. `godot --headless --fixed-fps 60 --path . -s train_look/tools/test_walking.gd -- town_arrival`:

```
OK    Hero kept 8.0 m from the middle of the line until the train stopped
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
OK    Out to the fields and over the hill behind the houses (8 s)
OK    Over the hills by the first engine (10 s)
0 problems
```

This ran on a fresh copy of the committed project, imported from nothing.

**Nothing overlaps or stands in the train's way.** `godot --headless -s train_look/tools/build_town.gd`:

```
Hills: up to 4.5 m high, steepest slope 33 degrees
Checked 352 lots, 0 problems.
```

A hero can climb 45 degrees.

**The day scene and the first night town did not change.** Both were rebuilt with the new code, and every point and triangle of their ground is the same as before.

## Not tested

- Frame rate. The pictures come from a computer without a graphics card. The scene ran at 110 frames a second on the RX 6700 XT before this change (1080p, see the 1.7 report). Grass is now about 440,000 triangles, up from about 200,000, and is drawn in squares so the ones out of view cost nothing. There are also 243 bushes.
- The arrival film with the hills. Only the parked train was pictured.
- The softer textures as the project stores them, on screen. The pictures used uncompressed copies, because compressed ones draw very slowly without a graphics card.

## Problems and choices

- The line, station, old shrine line and gate stay level, so the train, its ramps and the track models fit as before.
- Every building got a level place, and neighbors were moved closer in height, so no cliff forms between two houses.
- The green bush is our jungle undergrowth model, toned down. The bushes used before are all teal and glow, which made the fields look busy.
- The way out to the fields used to start underneath a house. It now starts beside it.
- The softer paint is made from the finished textures, so it goes out of date when a model's texture changes. Run `soften_paint.py` again then.
- The night sky has a visible seam in one direction. You can see it at the top left of the hill picture. It was there before and was left alone.

## Next

Open `Art/GodotLook` in Godot, press F5, then 3. When the train has stopped, press G and walk up the main street. The window title shows frames a second, which is the number still missing here.
