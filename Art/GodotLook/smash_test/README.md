# Smash through ice

A test scene where the train smashes ice on the track. The ice has a new shape every time, it never breaks the same way twice, and the train's speed decides how hard it breaks. The scene compares seven ways for the ice to break. Number 7 is the chosen one: big chunks, glass splinters and snow in one.

**Open it:** import `Art/GodotLook/project.godot` in Godot 4.8, open `smash_test/smash_test.tscn` and press F6.

| Key | What it does |
|---|---|
| 1 to 7 | Pick an effect and run at the ice again |
| Space | Run again at new ice |
| R | Run again at the same ice, to compare speeds |
| X | Pick one shape, or go back to random |
| S | Slow motion on or off |
| C | Next camera: picture, game (25 m), trackside |
| H | Hide or show the panel |

The sliders set the train's speed and weight, the size of the ice and how many blocks stand in a row.

## How it works

- `train_momentum.gd` holds the speed rule. The train and the ice share the train's momentum: new speed = old speed × train mass ÷ (train mass + ice mass). The engine then pulls back up to its set speed.
- `ice_shapes.gd` builds the ice from random numbers. There are eight kinds: block, boulder, stacked plates, spires, jagged wall, frozen drift, leaning tower and heap of lumps.
- `ice_block.gd` cuts the ice in the background when `prepare()` is called, about three seconds before the hit. On the hit it swaps the ice for loose pieces that Jolt moves. Together the pieces carry exactly the momentum the train lost.
- `ice_fracture.gd` does the cutting. It can also read a model that is made of convex parts, one mesh each.
- `smash_styles.json` holds the numbers of each effect: how many pieces, how far they fly, how long they stay.
  A `big` entry makes one block break in two ways: splinters near the hit and big pieces further away.
- `smash_rules.json` holds what the train's speed changes (number of pieces, share of big chunks, throw, powder, shake), how much each break may stray by chance, and the least and most ice.
- `effects/` holds the Effekseer part. `effects/source/make_effects.py` writes it.

**The same ice again:** everything random comes from `shape_seed`. In a two-player game, send both players the same seed and speed, and they see the same ice break the same way.

**Something other than ice:** add a kind to `ice_shapes.gd`. `_block()` there shows how to read a ready-cut model. Then set `density_kg_m3` on the block and give it another material.

**Jolt** is part of Godot. This project turns it on with one line under `[physics]` in `project.godot`, so there is nothing to install.

**Check it:** `godot --headless --path . -s smash_test/tools/test_smash.gd`
