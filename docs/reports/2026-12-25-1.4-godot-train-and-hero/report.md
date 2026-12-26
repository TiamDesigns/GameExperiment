# 1.4: The train and the climbing hero run in Godot

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 1.4 rebuilt in Godot, with the hero and the follow camera |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `chore-godot-project` at `c309fe6`, local only, not pushed |
| Result | Works on Linux. Not tried yet on a Windows PC. |

## What was done

- The engine and three carriages drive around the curved loop in Godot 4.8.
- The hero runs on the moving roofs, crosses between cars, climbs the ladders, jumps, gets off and catches the train again.
- The camera follows the hero from 25 meters, the closer distance both owners agreed on. The mouse wheel zooms from 15 to 82 meters.
- On-screen text is in English and Chinese.
- The shared agent rules are drafted for Godot in both languages, with matching automatic checks. Both owners still have to approve them.

The game is in `Game/` and the level is `Game/levels/test_heroes.tscn`. The Unreal version was not changed.

## Evidence

### The whole test level can be finished with the real controls

A script pressed the real keys in the running game and finished all three goals.

![The hero at a yellow ladder on the side of the train](ladder.jpg)

*The hero has caught the moving train and is at a ladder.*

![The hero crossing between two cars](bridge.jpg)

*Crossing from one roof to the next while the train moves.*

![The hero in the air above the roof](jump.jpg)

*Jumping on the moving train, with 4 of 4 platforms visited.*

![The hero on the ground beside the train](off-the-train.jpg)

*The hero has left the moving train.*

![The whole train seen from far away with all three goals ticked](zoomed-out.jpg)

*Zoomed out. All three goals are ticked at the top left.*

![The same view with Chinese text](chinese.jpg)

*The same moment in Chinese.*

### The hero doesn't slide, sink or fall through

`python Tools/test_game.py` in Godot 4.8 on Linux: **17 tests, 0 failed**. What the tests measured:

| Question | Measured |
|---|---|
| How far do 20 standing heroes slide in a full 315 m lap? | 0.04 cm at most |
| How far from the take-off spot on the roof do jumps land? | 12 cm at most |
| Is a hero ever inside a car? | Never. The biggest push was 10 cm. |
| How long does it take to catch a ladder from the ground? | 1.8 seconds at most |
| How far do cars sit off the middle of the track in curves? | 35 cm at most |
| How far does the hero drift from the middle of the screen? | 9% at most |

The sliding test was also run with the code that carries the hero taken out. It failed, with heroes sliding 57 to 100 meters, so it does catch the problem.

### The rules and checks

`python -m unittest discover -s Tools/ci`: 14 tests passed. `python Tools/ci/check_repo.py`: 900 files, 0 problems.

## Not tested

- Windows, and a real graphics card. The pictures were drawn without one, so smoothness and frame rate are unknown. That is task 1.7.
- A controller. The buttons are set up, but nobody has pressed them.
- The GitHub workflow that downloads Godot and runs the tests, because nothing is pushed.
- How it feels to play. That needs a person.

## Problems and choices

- Godot's usual moving platform moves one step late, which made heroes slide. The cars are moved directly by code instead, and the hero is carried along with the car.
- The train is still made of plain blocks. The larger train model in `Art/` needs curves of at least 42 meters radius, and this loop is tighter.
- The last three pictures are smaller because drawing without a graphics card is slow.

## Next

Install Godot 4.8 (the standard version, not .NET), import `Game/project.godot` and press F5. Then say how the running, jumping and camera feel.
