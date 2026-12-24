# 3.1: A character can climb on and off a wide, moving train with room for battles on every car

| | |
|---|---|
| Date | 2026-12-24 |
| Task | 3.1, plus a first try at running out for coal (3.4). No battles yet |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `claude/project-thread-0bt68n` at `02e8a67`, built on the coal branch |
| Result | Works |

## What was done

- The train is 5 meters wide. Every car has an 8 by 5 meter platform on top, 3 meters above the rails, with bridges between the cars.
- The cars behind the engine are blue passenger cars with windows and doors. The coal fire sits at the front of the red engine.
- Every car has a yellow ladder on both sides.
- A generic block character runs, climbs, jumps, carries up to 8 coal and feeds the fire. Its look is separate from its movement, so finished hero models can replace it.
- A new level, `L_Test_Heroes`, has a five-step mini player test with a checklist on screen.

Main files: `Source/NightTrain/Heroes/`, `Source/NightTrain/Train/NTTrain.cpp`, and the numbers in `TrainCarSettings.csv` and `HeroSettings.csv` under `Content/NightTrain/Data/`.

## Evidence

### A platform has room for two heroes against three enemies

Five characters were placed on one platform, two facing three, and the running game was captured.

![Two characters face three others on one platform, with space between them](battle-size.jpg)

*Look at the open floor between the two groups. All five are copies of the test character, not enemies.*

### The train has passenger cars, platforms, bridges and ladders

![The red engine and three blue passenger cars on a curve, with the character on the ground](train-and-character.jpg)

*The character with the light blue arrow is the one you control. The orange lumps are coal.*

### The mini test can be finished

An automatic player did all five steps in `L_Test_Heroes` in about 36 seconds and put 8 coal in the fire.

![Six moments of the automatic run](mini-test-six-moments.jpg)

*Watch the checklist at the top right. Picture 6 is just before the last step is ticked. The automatic check confirmed that step a moment later.*

### The controls work

A script sent key, mouse wheel and gamepad button events to the game window.

![Climbing, feeding the fire, leaving the moving train and returning to it](played-with-keys.jpg)

| Input | What happened |
|---|---|
| Mouse wheel up, four notches | Camera moved in from 81 m to 31 m, then to 19 m with four more |
| Hold D | Ran 4.4 m |
| E at a ladder | Climbed to the platform |
| E at the fire | Coal went in, and the train started |
| F three times | Coal rose from 0.9 to 3.7 |
| Space, and gamepad A | Jumped, and landed on the same moving car |
| S and A | Ran off the side at 4 m/s, onto the ground |
| R | Back on the train |

### Moving, curves and camera

Measured by the automatic tests:

| Check | Result |
|---|---|
| 20 characters stand still on the platforms for a full lap | Slid 0.00 cm |
| Jump straight up on the moving train | Landed within 15 cm |
| Climb all 8 ladders up and down while moving | All worked |
| Smallest space between platforms on the test track | 22 cm |
| Platforms on a curve of 12 m map tiles | **Overlap by 84 cm** |
| Platforms on a curve of 24 m map tiles | 22 cm apart |
| Whole train and 8 m of ground on each side stay in view | Yes. The furthest point is 94% of the way to the screen edge |

The level ran at about 117 frames per second at 1600 x 900 on an RX 6700 XT, in the editor without a visible window.

### All automatic tests pass

The tests ran on `02e8a67`. The pictures and key presses are from the version just before it, which differs only in the names of three constants.

`Build.bat NightTrainEditor Win64 Development`, then `Automation RunTests NightTrain`:

```
Result: Succeeded
Success  NightTrain.Coal.GivesSpeedThatFadesWhenItRunsOut
Success  NightTrain.Coal.KeepsItsLimits
Success  NightTrain.Coal.MovesTheTrainAndColorsTheFire
Success  NightTrain.Coal.PeakMakesMomentumLastLonger
Success  NightTrain.Coal.ReachesPeakOnlyInTheBlueZone
Success  NightTrain.Coal.ReachesPeakWhenTheTestLevelIsPlayed
Success  NightTrain.Heroes.ClimbEveryLadderOfAMovingTrain
Success  NightTrain.Heroes.GetOutOfTheWayOfTheTrain
Success  NightTrain.Heroes.LandWhereTheyJumpedOnAMovingTrain
Success  NightTrain.Heroes.PlayTheMiniTestInTheTestLevel
Success  NightTrain.Heroes.StandStillOnEveryMovingPlatform
Success  NightTrain.Train.CameraShowsTheTrainAndRoomToRun
Success  NightTrain.Train.KeepsCarsApart
Success  NightTrain.Train.KeepsEveryCarOnTheCurve
Success  NightTrain.Train.KeepsWideCarsFromTouchingOnCurves
Success  NightTrain.Train.MovesWhenTheTestLevelIsPlayed
Success  NightTrain.Train.StopsWhenTheTrackRunsOut
Success  NightTrain.Train.WaitsWithoutTrack
18 tests completed
```

## Not tested

- No person has played it, so how it feels is unknown.
- The gamepad stick. Only the A button was tried.
- Two players, a packaged game, and any other PC.
- Real battles. Only the space was checked.

## Problems and choices

- **Ladders, not ramps.** A walkable ramp up to 3 m would be about 5 m long and stick out more than a meter on each side. A ladder is also quick to grab while the train moves.
- **Map tiles need to be about 24 m, not 12 m.** The technical outline suggests 12 m tiles, which are too tight for a train this wide. Both owners need to settle this before track tiles are built.
- **The test loop is 1.5 times bigger**, because wide cars touched on the old one.
- **The camera is further back**, 82 m instead of 55 m, to show the wider train. The character looks small, so it has an arrow, and the mouse wheel zooms in.
- **A build error was found and fixed.** The first saved version didn't compile, because constants in different files had the same name. It only showed after committing.
- **Not updated:** `DT_TrainSettings` still holds the old car length and gap. They are ignored, and the file is locked by the first train branch.
- The test text on screen is English only, because the text table doesn't exist yet.

**To decide:** the agreed design says the laid route decides where a battle happens. Are battles now always on top of the train, or is the ground beside it still used?

## Next

Open the project from this branch, open `Content/NightTrain/Heroes/L_Test_Heroes`, press Play and **click once in the game**. Run with WASD, climb and feed the fire with E, jump with Space, zoom with the mouse wheel, and press R to get back on the train.
