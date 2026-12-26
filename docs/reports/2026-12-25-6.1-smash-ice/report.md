# 6.1: The train smashes through ice, with six effects to compare

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1, no issue yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-xpvy7p` at `058c5a1` |
| Result | Works |

## What was done

- Before, the train passed through anything on the track. Now it smashes a block of ice, slows down a little and pulls back up to speed.
- The ice can break in six ways, picked with keys 1 to 6. Sliders change the train's speed and weight, the ice size and the number of blocks.
- The physics engine is Jolt, which is built into Godot, so nothing was installed. Jolt's own project list names Death Stranding 2 and Horizon Forbidden West.

Main files: `Art/GodotLook/smash_test/`. Its `README.md` explains the parts. `project.godot` gained one line that turns Jolt on.

## Evidence

**Six effects.** Top two rows: the moment of the hit. Bottom two rows: a little later, in slow motion.

![Six effects at the hit and a little later](six-effects.jpg)

**From the game's 25 m camera.** The red stand-in hero stays in view.

![Six effects from the game camera](game-camera.jpg)

**The train loses a tiny bit of speed.** Three blocks in a row, read from the running scene. The block weighs 51.6 t (56.3 cubic meters at 917 kg each) and the train 1,500 t.

![Train speed over three hits](speed.png)

**The rules hold.** `godot --headless --path . -s smash_test/tools/test_smash.gd`, 17 checks:

```
PASS  Jolt is the physics engine
PASS  chunks keeps the total momentum  (24000000 before, 24000000 after, train loses 3.33%)
PASS  chunks: Jolt moves the pieces forward at that speed
      (the same two checks pass for the other five)
PASS  every style weighs the same  (51616 to 51617 kg)
PASS  40 random shapes: pieces fill the block exactly  (worst gap 0.0017%)
PASS  ice as heavy as the train halves its speed
PASS  the engine wins its speed back and stops there
0 failed
```

**No ice lands on the deck.** Counted at every physics step over one run of each effect: 0 pieces.

**Heroes stay visible.** Six flat pink heroes on the engine, counted in pixels from the game camera. Snow burst hides up to 9% of them for a moment. The other five hid nothing. Those five were measured with the first ice model, which was smaller.

**It runs fast on a strong card.** RX 9070 XT, 1920x1061, vsync off, one run each. The pieces are now made before the hit, which removed a slow frame.

| Effect | Average FPS | Longest frame after the hit, before | After |
|---|---|---|---|
| Heavy chunks | 274 | 12.9 ms | 4.8 ms |
| Glass shatter | 273 | 17.8 ms | 5.6 ms |
| Snow burst | 276 | 10.0 ms | 4.6 ms |
| Spirit crack | 275 | 16.8 ms | 4.7 ms |
| Bow wave | 274 | 14.4 ms | 5.1 ms |
| Graphic burst | 276 | 14.4 ms | 4.9 ms |

## Not tested

- Speed on an RX 6700 XT.
- Sound. There is none yet.
- The train on a curve.
- Two players seeing the same pieces. The speed loss is the same every time, but loose pieces may land differently on each PC.

## Problems and choices

- The train's weight (1,500 t), its speed (58 km/h) and how fast it recovers are first guesses.
- The speed loss is a fixed rule and does not come from Jolt, so every effect costs the same and the result is easy to tune.
- Cutting the block takes 13 to 67 ms, so the game should place blocks while loading, not in view.
- From in front of the train the hit falls off the bottom of the game camera's picture. This scene looks forward along the train instead.
- The panel's text is in English only, because this is a test tool.
- The scene uses the train that is on `main`, not the newer one in pull request 13.

## Next

Open `Art/GodotLook` in Godot 4.8, open `smash_test/smash_test.tscn` and press F6. Pick an effect, or say which parts to mix.
