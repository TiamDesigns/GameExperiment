# 1.4: TiamDesigns's train drives on two sets of tracks

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 1.4, with the new train model |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `1.4-tiams-train` at `a607059`, local only, not pushed |
| Result | Works on Linux. Not played yet on a Windows PC. |

## What was done

- TiamDesigns's train from `Art/Train` replaces the plain blocks: the engine, three carriages, the camp, forge and workshop, the ballistas, and wheels that turn.
- It runs on two sets of tracks side by side, 8.4 meters apart.
- The test loop is wider, because the longer cars need wider bends. A lap is now 682 meters.
- Heroes climb the sloped ladders, walk the decks and gangways, and stand beside the fire hole.
- The track can go up and down, and the train can roll back. The coal rules for hills are not made yet.

The level is `Game/levels/test_heroes.tscn`. The code is in `Game/train/`, `Game/track/` and `Game/shared/look/nt_model.gd`.

## Evidence

### The train looks right and follows the tracks

![The train from the front on two sets of tracks](two-tracks.jpg)

*Two sets of tracks, with the prow between them.*

![Wheels on the rails under two cars](wheels.jpg)

*Every wheel sits on a rail. This is in a bend.*

![The train in a bend from above](curve.jpg)

*The cars turn without touching.*

### The whole level can be finished with the real controls

A script pressed the real keys in the running game and finished all three goals.

![The hero at a ladder](ladder.jpg)

*Ready to climb the last carriage.*

![The hero on a gangway](gangway.jpg)

*Crossing from one car to the next.*

![The hero jumping on the engine's deck](engine-deck.jpg)

*On the engine, next to the hole over the coal fire.*

![All goals ticked](test-done.jpg)

*All three goals are ticked at the top left.*

### The track can climb

![The train on a slope](hill.jpg)

*On a slope that climbs 1 meter in 10. There is no hillside under it, because this picture only tests the train.*

### Measurements

`python Tools/test_game.py` in Godot 4.8 on Linux has 22 tests. 21 passed in the full run. The last one had a mistake in the test itself, and passed on its own after that was fixed.

| Question | Measured |
|---|---|
| How far do 20 standing heroes slide in a 682 m lap? | 0.2 cm at most |
| How far do they slide going up a 10% slope and rolling back down? | 0.3 cm at most |
| How far are the wheels from the middle of their track? | 1 cm at most |
| How close do two cars get in the sharpest allowed bend, 42 m radius? | 30 cm |
| How long does it take to catch a ladder from the ground? | 2.2 seconds at most |
| How far does the train push someone in its way in one step? | 8 cm at most |

The coal test was also tried on this train, in a copy. It passed after four positions in that test were moved to fit the bigger train. The coal work itself was not changed.

## Not tested

- Windows and a real graphics card, so the frame rate with this model is unknown. It is much heavier than the blocks.
- Slopes steeper than 10%.
- How it feels to play. That needs a person.

## Problems and choices

- **Blocked ladders:** the camp and the forge stand right in front of the two rear ladders of their carriages, so nobody can step onto the deck there. Those four ladders can't be used for now. The other 12 work.
- The doors are closed and the ramps folded up, because the train is moving.
- An unseen lid covers the fire hole, because a hero who fell in couldn't get out.
- When the hero stands behind the train, the train hides them from the camera. The testing area is trying ways to solve that.

## Next

Open the level, press F5 and check the size and speed of the train. TiamDesigns should decide whether the stations move away from the rear ladders.
