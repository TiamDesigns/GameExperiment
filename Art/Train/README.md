# VH_NightTrain: the train, version 2

Follows TiamDesigns's second concept art of 2026-12-25, a day view and a night view with a blue spirit aura under the train. The concept pictures are AI-made, so they are not in the repo (`AGENTS.md` section 6). TiamDesigns has not reviewed this version yet.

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
- `SM_Track_Straight` is a simple stand-in, 16.8 m long.

### The aura

`SM_Aura_Engine` and `SM_Aura_Carriage` lie on the ground and are separate from the hull, so the game can hide, brighten or animate them. `train_aura.gdshader` adds light and streams the glow backwards. `strength` 0 turns it off.

- Keep `lod_bias` at 128 on both, as in the scene. Without it, Godot's automatic simplifying breaks the texture on the engine's aura.
- Keep the aura on the ground, outside the deck. Bright cyan is reserved for things players can use, and this blue is close to it.

## The five cars

| Car | On deck |
|---|---|
| 1, engine | Tall chimney, headlamp, and a 3.0 x 2.8 m fuel hole over a coal fire |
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
| Beside the fuel hole | 3.0 m on each side |
| Tightest curve | about 44 m radius; cars touch at 22 degrees |
| Triangles | engine 33,623, carriage 16,927, deck boiler 7,004, stations 2,600 to 4,300 each |
| Textures | 4096 px for engine and carriage, 2048 px for the rest |

## Not in the model

- **Smoke and steam.** They are game effects. `Socket_MainSmoke`, `Socket_Smoke`, `Socket_Steam_F` and `Socket_Steam_R` mark where they start.
- **Fading.** The chimney and boiler can hide a hero standing behind them, so the game should fade them.
- Lighter versions for distance and normal maps. Godot makes its own simpler versions on import.
- Guessed, because the art doesn't show it: real size, the far side, the back of the last car, the underside and the inside behind the doors.

## Rebuild

The order is `01_shells.py`, `02_retopo.sh`, `02b_snap.py`, `03_build.py`, `bake_all.sh`, `finish_all.sh`, `08_godot.py`, then the `check_` scripts. Each file starts with its usage line. Sizes are in `nt_dims.py`. `bake_all.sh`, `finish_all.sh` and `02_retopo.sh` need `blender` (5.2) on the PATH. `02_retopo.sh` also needs the free program QuadWild Bi-MDF, which is not in the repo. A full rebuild has not been tried from this folder. To change one part, edit `VH_NightTrain_master.blend` and run `08_godot.py`.
