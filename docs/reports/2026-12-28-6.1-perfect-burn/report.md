# 6.1: The train's fire, windows and aura turn blue only in a perfect burn

| | |
|---|---|
| Date | 2026-12-28 |
| Task | 6.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-puef4s` at the commit that adds this report |
| Result | Works in the look scenes. The game's part is written and tested, and waits for pull request 23 |

## What was done

- The frame around the pit in car 1 is tarnished brass like the other trims, instead of yellow paint.
- The pit has a real fire: moving flames, sparks, coal with glowing cracks, and fire brick walls lit from below. Before, it was one flat glowing picture.
- The blue light and wisps around the train show only during a perfect burn. The pit, the engine's windows and the boiler's fire grille on car 2 turn blue with it. At any other time they are orange and there is no blue light.
- With no fire, the windows and the pit are dark.

Main files: `Art/GodotLook/train_look/nt_furnace_fire.gd`, `shaders/nt_flame.gdshader`, `shaders/nt_paint.gdshader`, `nt_look.gd`, and the engine and boiler models in `Art/Train`.

## Evidence

**The pit before and after.** Same camera, night town scene, Godot 4.8. Look at the frame, the walls and the flames.

![Before, normal fire, perfect burn](pit.jpg)

**The fire moves.** Top row: a normal fire over about 2 seconds. Bottom row: a perfect burn.

![Eight frames of the fire](frames.jpg)

**Blue only in a perfect burn.** Before, the aura was always on and the windows were always orange.

![The engine from the front, before and after](front.jpg)

**The game's coal rules drive it.** Taken in a scratch copy of pull request 23 with the game's part of this change added, in the coal test level with night light. The rows are one state each: normal fire, oil added, no coal.

![The coal level in three states](game.jpg)

```
tests/run_tests.gd
ok    test_fuel.test_only_a_perfect_burn_is_blue
RESULT 81 tests, 0 failed

train_look/tools/test_walking.gd -- town_arrival
0 problems

03_build.py
STRUCTURE Engine_PARTS 1014 pieces, 0 held by nothing, 0 of 50 pipe ends open
```

The 81 game tests ran on that scratch copy, not on this branch, because this branch doesn't change `Game/`. The new test burns normal coal, adds oil, lets the oil run out, and checks the fire, the windows and every piece of blue light each time.

## Not tested

- Frame rate on a real graphics card. This computer has none. The flames and sparks are 69 flat shapes in one draw, plus one lamp without shadows.
- Windows, and the Compatibility renderer. The pictures use Forward+.

## Problems and choices

- "The fire in the windows should also be blue" was read as blue during a perfect burn, and orange the rest of the time.
- Chosen without asking: fire bricks on the pit walls, the boiler's grille on car 2 changing too, dark windows when the fire is out, and lanterns and the headlamp staying yellow.
- The game's own files change in pull request 23 as well, so the game's part goes in after that merges. Doing both at once would clash.

## Next

Open `Art/GodotLook` in Godot, press 2 for the night town, then B to switch the perfect burn on and off. After pull request 23 merges, add the game's part.
