# 6.1: In the game, the coal rules turn the train blue in a perfect burn

| | |
|---|---|
| Date | 2026-12-29 |
| Task | 6.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-puef4s` at the commit that adds this report |
| Result | Works |

## What was done

- The game's train has the brass pit frame and the moving fire from pull request 25.
- A perfect burn, from the right amount of coal or from oil, turns the pit, the windows, the boiler's grille and the light around the train blue. Before, the night train always had the blue light and orange windows.
- Too much coal or a parked train burns low. Without coal the pit and the windows are dark.
- The pieces of coal are lumps with glowing cracks instead of cubes. Players can still count them.

Main files: `Game/train/nt_train.gd`, `Game/coal/nt_fire_looks.gd`, `Game/coal/nt_coal_glow.gdshader`. `Tools/copy_look.py` copied the rest from `Art/GodotLook`.

## Evidence

**The coal rules drive the fire.** The coal test level on this branch, with night light. One coal state in each row.

![Normal fire, perfect burn and no coal in the game](game.jpg)

**Tests.**

```
tests/run_tests.gd
ok    test_fuel.test_only_a_perfect_burn_is_blue
RESULT 90 tests, 0 failed
```

The new test burns normal coal, adds oil and lets it run out. Each time it checks the fire, the windows and every piece of blue light.

## Not tested

- Frame rate on a real graphics card, and Windows. This computer has neither.
- How the train looks in the intro's hangar. The intro's tests pass, but nobody has looked at the train there since this change.

## Problems and choices

- Every train in the game now has a normal orange fire, also in levels without coal rules.
- The light around the train uses the wisps from the night town scene. The older Effekseer version is no longer used.
- The intro keeps the blue light off, as its own settings say.

## Next

Start the coal test level, `Game/coal/levels/test_coal.tscn`. Feed the fire to the blue zone, or add oil.
