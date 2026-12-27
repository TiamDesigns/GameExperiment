# Smash through ice

A test scene where the train smashes a block of ice on the track. It compares seven ways for the ice to break. Number 7 is the chosen one: big chunks, glass splinters and snow in one.

**Open it:** import `Art/GodotLook/project.godot` in Godot 4.8, open `smash_test/smash_test.tscn` and press F6.

| Key | What it does |
|---|---|
| 1 to 7 | Pick an effect and run at the ice again |
| Space | Run again |
| S | Slow motion on or off |
| C | Next camera: picture, game (25 m), trackside |
| H | Hide or show the panel |

The sliders set the train's speed and weight, the size of the ice and how many blocks stand in a row.

## How it works

- `train_momentum.gd` holds the speed rule. The train and the ice share the train's momentum: new speed = old speed × train mass ÷ (train mass + ice mass). The engine then pulls back up to its set speed.
- `ice_block.gd` cuts the block when it enters the level. On the hit it swaps it for loose pieces that Jolt moves. Together the pieces carry exactly the momentum the train lost.
- `ice_fracture.gd` does the cutting. It works on any model that is made of convex parts, one mesh each.
- `smash_styles.json` holds the numbers of each effect: how many pieces, how far they fly, how long they stay.
  A `big` entry makes one block break in two ways: splinters near the hit and big pieces further away.
- `effects/` holds the Effekseer part. `effects/source/make_effects.py` writes it.

**Something other than ice:** set `density_kg_m3` on the block and give it another model and material.

**Jolt** is part of Godot. This project turns it on with one line under `[physics]` in `project.godot`, so there is nothing to install.

**Check it:** `godot --headless --path . -s smash_test/tools/test_smash.gd`
