# VH_NightTrain: the train, version 5

Follows TiamDesigns's second concept art of 2026-12-25, a day view and a night view with a blue spirit aura under the train. The concept pictures are AI-made, so they are not in the repo (`AGENTS.md` section 6). Version 5 follows TiamDesigns's note of the same day: refine the bronze frames and make the train make structural sense. TiamDesigns has not reviewed version 5 yet.

![Day](pictures/art.jpg)
![Night, with the aura](pictures/night.jpg)

## Use it in Godot

Made for Godot 4. Checked in 4.8.

1. Copy `Godot/` and `Textures/` side by side into the project. The `.glb` files share the pictures in `../Textures`.
2. Open `Godot/train_on_track.tscn` to see the train on track, with a camera that matches the concept art.
3. Use `Godot/night_train.tscn` in the game. `Car1` to `Car5` are separate nodes, so the train can bend.

- The train faces -Z, 1 unit is 1 m, and the top of the rails is at height 0.
- Collision shapes arrive with each part. Attachment points are nodes named `Socket_...`: stations, gangway, ballistas, doors, ramps, wheels, smoke, steam and the fuel drop.
- Any station fits any carriage at `Socket_Station`.
- The dark outline and hard light bands in the Blender pictures are not in these files. Godot needs its own shader for them.
- `SM_Track_Straight` is 16.8 m of both tracks, as long as a car and its gap, and repeats end to end.
- `SM_Track_Parts` has the same pieces apart, for track that bends. `Game/track/nt_track.gd` places them along a line.

### Track

- **Rails** have a head, web and foot. The head is polished steel, so it is the brightest line on the ground at night.
- **Sleepers** lie 0.84 m apart in four versions. Each has iron end bands, two tie plates and two gold spikes a plate.
- **Joints** come every 8.4 m: a gap in the rail, a bar on both sides and four bolts. A tie rod comes every 4.2 m.
- **The stone bed** ends in the ground at -0.26 m and stays 16 cm under the rail tops. It has large stones only along its edges.
- One texture set, `T_Train_Track`, 1024 px. Triangles: 20,700 for the straight piece, about 300 a sleeper.
- Materials are `M_Track_Rail`, `M_Track_Sleeper` and `M_Track_Bed`. Rebuild with `build/track_all.sh WORK OUT`.

### Metal and shine

Each `T_Train_<Set>_ORM.png` holds roughness in green (0.3 polished edges and rivets, 0.5 flat bronze, 0.8 worn steel) and metal in blue (1 bronze, about 0.5 steel, 0 wood, cloth and paint). Red marks what the furnace lights: 0 on the engine's windows, the coal and fire bricks in the pit, and the boiler's fire grille, and 1 everywhere else. `nt_paint.gdshader` uses it to turn those parts blue or dark.

- The materials use the metal map at 0.35 strength. At full strength the bronze turns black in a scene with no sky to reflect.
- A shader that adds its own reflection should read the blue channel directly, at full strength.

### Rivets

- Edge irons have big rivets (8.5 cm radius), plate seams have medium ones (6 cm) in matching rows on both plates, and small fittings have little ones.
- `Part.set_rivets` in `nt_kit.py` places them after everything else is built. It leaves out any that would hang over an edge, sit on a seam or hide under a fitting.
- `check_rivets.py` measures the result.

### What holds it up

- Each car rests on a frame: long sills, a bolster over every pair of bogies, cross-bearers under the boarding bays, ribs beside them, and truss rods. A keel and two braces carry the prow.
- The side tank hangs in four straps with riveted feet. The steam main runs out of the tank, behind the ladder and back into the hull.
- `check_structure.py` finds pieces that nothing holds and pipes that end in the open. `03_build.py` runs it on every build and prints `LOOSE` for each one.

### The aura

`SM_Aura_Engine` and `SM_Aura_Carriage` lie on the ground and are separate from the hull, so the game can hide, brighten or animate them. `train_aura.gdshader` adds light and streams the glow backwards. `strength` 0 turns it off.

- It belongs to a perfect burn only, together with a blue fire. `nt_look.gd` in `Art/GodotLook` hides it the rest of the time.

- Keep `lod_bias` at 128 on both, as in the scene. Without it, Godot's automatic simplifying breaks the texture on the engine's aura.
- Keep the aura on the ground, outside the deck. Bright cyan is reserved for things players can use, and this blue is close to it.

## The five cars

| Car | On deck |
|---|---|
| 1, engine | Tall chimney, headlamp, and a 6.0 x 2.8 m fuel hole over a coal fire, with fire brick walls, a 10 cm brass lip and a fence on all four sides |
| 2 | Large boiler with its own chimney, set in the middle so heroes can pass on both sides |
| 3 | Hero camp, red |
| 4 | Armor forge, orange |
| 5 | Train workshop, teal, and two ballistas at the back |

The concept art shows empty decks behind the boiler. The stations come from TiamDesigns's first request.

## Sizes (person 1.8 m)

| | |
|---|---|
| Deck | 10 m wide, floor 4.4 m above the rails |
| Hull at its widest | 13.6 m for the engine, 14.3 m for a carriage with its awnings |
| Each car | 16 m long, 0.8 m gap |
| Whole train | about 92 m |
| Walking route through every car | 3.3 m wide on straight track, 3.2 m with 20 degree bends |
| Beside the fuel hole | 3.1 m on each side |
| Tightest curve | about 42 m radius; cars touch at 23 degrees |
| Triangles | engine 45,627, carriage 24,889, deck boiler 10,038, stations 2,600 to 4,300 each |
| Textures | 4096 px for engine and carriage, 2048 px for the rest; the metal maps are half that |

## Not in the model

- **Smoke and steam.** They are game effects. `Socket_MainSmoke` (engine chimney), `Socket_Steam` (engine, valve behind the chimney), and `Socket_Smoke`, `Socket_Steam_F` and `Socket_Steam_R` (boiler) mark where they start.
- **A way through the fence.** The fuel hole has no gate, so coal has to be thrown over the rail.
- **Fading.** The chimney and boiler can hide a hero standing behind them, so the game should fade them.
- Lighter versions for distance and normal maps. Godot makes its own simpler versions on import.
- Guessed, because the art doesn't show it: real size, the far side, the back of the last car, the underside and the inside behind the doors.

## Rebuild

The order is `01_shells.py`, `02_retopo.sh`, `02b_snap.py`, `03_build.py`, `bake_all.sh`, `finish_all.sh`, `08_godot.py`, then the `check_` scripts. Each file starts with its usage line. Sizes are in `nt_dims.py`. `bake_all.sh`, `finish_all.sh` and `02_retopo.sh` need `blender` (5.2) on the PATH. `02_retopo.sh` also needs the free program QuadWild Bi-MDF, which is not in the repo. A full rebuild has not been tried from this folder. To change one part, edit `VH_NightTrain_master.blend` and run `08_godot.py`.
