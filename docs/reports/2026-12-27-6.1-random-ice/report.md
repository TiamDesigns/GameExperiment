# 6.1: Track ice comes in random shapes and breaks harder the faster the train goes

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 6.1, no issue yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-xpvy7p` at `3c5e101` |
| Result | Works |

## What was done

- Before, every run had the same block with the same cuts, and speed only changed how far the pieces flew.
- Now there are eight kinds of ice: block, boulder, stacked plates, spires, jagged wall, frozen drift, leaning tower and heap of lumps. Seven of them are built from random numbers, so two of the same kind also differ. The block is a fixed model that only turns and breaks differently.
- Every break is random too: where the nose strikes, how many pieces there are, which way the splinters run and how far they fly.
- The train's speed decides how hard it breaks. A slow train cracks the ice into a few heavy lumps and shoves them. A fast one turns it into splinters and powder.
- Bigger ice slows the train more. A hit costs about 2% to 4% of its speed.

Main files: `ice_shapes.gd`, `ice_block.gd` and `smash_rules.json` in `Art/GodotLook/smash_test/`.

## Evidence

**The same boulder at three speeds.** 22, 58 and 115 km/h from top to bottom, and time runs left to right.

![One boulder hit at 22, 58 and 115 km/h](speeds.jpg)

**Eight kinds of ice.** One random example of each.

![The eight kinds of ice in front of the train](shapes.jpg)

**A faster hit breaks every kind finer.** `godot --headless --path . -s smash_test/tools/test_smash.gd`, three random versions of each kind per speed. The lines for the heap:

```
PASS  heap: 30 random ones block the track and no parts overlap  (53 to 66 t, 0 of 6000 test points in two parts)
PASS  heap: a faster hit breaks it finer  (pieces [8, 60, 104, 153, 205], typical piece [8515, 3900, 2146, 1157, 696] kg at [6.0, 11.0, 16.0, 24.0, 32.0] m/s, slowest cut 153 ms)
PASS  the same seed breaks the same way and another seed doesn't
0 failed
```

The test also checks that the train and the ice together keep their momentum in every style.

**Heroes stay clear.** Six flat pink heroes counted in pixels from the game camera, at 58, 86 and 115 km/h: at least 99.3% of them showed in every frame, and the rest is camera shake. No piece was on the deck at any moment in 20 runs, four at each of five speeds.

![The game camera at 58 and 115 km/h](game-camera.jpg)

**The hit itself is cheap.** Processor time for all eight shapes on a cloud machine without a graphics card: the hit takes at most 2 ms, even at 115 km/h. The cutting runs in the background, and its busiest frame took 6 ms. Placing new ice takes 16 to 43 ms, so it should happen while loading or far ahead.

## Not tested

- Frame rate on a real graphics card with this version. The version before it ran at 342 FPS on an RX 9070 XT, with about half as many pieces as the fastest hit has now.
- An RX 6700 XT, sound, a curved track, and two players.

## Problems and choices

- The eight kinds, and all numbers for speed and chance, are first guesses. They are in `smash_rules.json`.
- Very large random shapes are shrunk, so that no hit costs the train more than about 4%.
- For two players, both games need the same seed and speed number to show the same break.
- The effect is in the look project only. It is not in `Game/` yet.

## Next

Open `Art/GodotLook` in Godot 4.8, open `smash_test/smash_test.tscn` and press F6. Space brings new ice, R repeats the same ice, X picks a shape, and the slider sets the speed.
