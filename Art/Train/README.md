# VH_NightTrain: what was decided and why

Source: TiamDesigns's concept sheet "Gargantuan Medieval High Fantasy Steampunk Train". The sheet is an AI-made picture, so it is not in the repo (`AGENTS.md` section 6). TiamDesigns has not reviewed this model yet.

![The train](pictures/hero.jpg)

## Where the sheet disagrees with itself

| Conflict on the sheet | Choice | Reason |
|---|---|---|
| Front and top views span two or three tracks, side views sit on ordinary wheels | Two parallel tracks, with ordinary wheel sets under both edges | Both views become true at once |
| Notes ask for a flat, open deck, but cars 1 and 4 carry a boiler and buildings on top | Every deck is flat. The boiler and chimneys sit on the sloped sides | Heroes need the floor for battles |
| Car 1's rear is drawn as a classic locomotive, with a note to match car 2 | Same hull shape, deck height and ladders as the other cars | The note says so |
| The fueling pit is drawn on a wall in one picture and as deck hatches in others | One big hole in car 1's deck, over a coal fire | TiamDesigns asked for a hole in the top |
| Side views slope the car ends back, the 3/4 view has one unbroken deck | Upright ends with cut-back corners and a gangway | Keeps the deck joined and still lets cars turn |
| The label says "45 degrees", the front view measures about 60 | 60 degrees | Matches the drawing |

## Sizes (1 unit = 1 m, person 1.8 m, front of the train faces +X)

| | |
|---|---|
| Deck | 10 m wide, floor 4.4 m above the rails |
| Hull at its widest | 13.2 m, or 14.3 m with the door awnings |
| Each car | 16 m long, 0.8 m gap |
| Prow | about 8 m in front of the engine |
| Whole train, 4 cars | about 75 m |
| Walking lane through every car | 3.4 m wide on straight track, 3.3 m with 20 degree bends |
| Tightest curve | about 42 m radius; cars touch at 23 degrees |
| Triangles | engine hull 19,424, carriage hull 11,095, stations 2,600 to 4,300 each |

## Guessed, because the sheet doesn't show it

Real size, the back of the last car, the underside, the inside behind the doors, what each station looks like, the turning corners, the lids' hinges, the weapon mechanism.

## How it fits together

- 14 game objects in `FBX/`, each with simple collision (`UCX_`). Attachment points are `SOCKET_` empties: stations, gangway, ballistas, doors, ramps, wheels, smoke and the fuel drop.
- Any station fits any carriage at `SOCKET_Station`, facing the same way.
- `VH_NightTrain_master.blend` holds the separate parts, all sitting on the origin. `build/nt_scene.py` shows how they assemble into a train.
- The paint is in the textures. The dark outline and hard light bands in the pictures come from the render, so Unreal needs its own outline and light material.

## Rebuild

The order is `01_shells.py`, `02_retopo.sh`, `02b_snap.py`, `03_build.py`, `bake_all.sh`, `finish_all.sh`, then the `check_` scripts. Each file starts with its usage line. Sizes are all in `nt_dims.py`.

`bake_all.sh` and `finish_all.sh` need `blender` (5.2) on the PATH. `02_retopo.sh` needs the free program QuadWild Bi-MDF, which is not in the repo. A full rebuild has not been tried from this folder. To change one part, edit `VH_NightTrain_master.blend` instead.

`build/nt_look.py` is the version of the look file the train was made with. New work should use the newer `../Environment/source/nt_look.py`.
