# Environment assets for The Night Train

110 models in `models/<Name>/`: `SM_<Name>.blend`, `SM_<Name>.fbx`, `T_<Name>_D.png` (painted colour), two pictures (`<Name>.jpg` and `<Name>_top.jpg`) and `check.json` (mesh numbers). `catalog.csv` lists them all with size, triangles and group.

![The sample town](pictures/far.jpg)

TiamDesigns has not reviewed these models yet. The concept sheets they came from are AI-made pictures, so they are not in the repo (`AGENTS.md` section 6).

- 1 unit = 1 m, a person is 1.8 m. Doors face -Y, towards the game camera. The origin is on the ground.
- The outline and the light bands are not in the models. They come from `source/nt_look.py` in Blender, and need an Unreal post-process material.
- Build or change a model: install Python 3.13 and `pip install bpy==5.2.6 pillow scipy numpy OpenEXR`, then run `python source/run.py --fast Town_Well`. The result goes to an `nt_out` folder, or the one named in `NT_OUT`. Leave out `--fast` for full quality. Each model is one function in `source/assets_town.py`, `assets_nature.py` or `assets_faith.py`.
- `python source/town.py out.jpg far 1920 1080` draws the sample town with the train.
- `source/assets_faith.py` holds the railway signs (wheel, spike, ticket, track, stack, lantern, flame), so any model can use them.
- Glow rule: bright cyan means a player can use it. Decoration uses the dim version.
- Not done: Unreal import, collision, lighter versions for distance (LODs), normal maps.

## If the set changes again

Notes from the top-down readability check, which the town passed (marked picture: `../Style/town-check.jpg`):

- Soften the dark paving cracks by about half, because heroes stand on them.
- Scatter fewer loose spikes, because they look like pickups.
- Bring the palest ruin stone from L* 80 to about 70.
- Keep roofs over walkable space, such as the station canopy, as separate parts so the game can fade them.
