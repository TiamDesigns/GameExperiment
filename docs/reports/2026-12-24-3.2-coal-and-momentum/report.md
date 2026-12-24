# 3.2: The train runs on coal, and a blue peak burn makes its momentum last longer

| | |
|---|---|
| Date | 2026-12-24 |
| Task | 3.2, the coal and speed part only. Repairs and citizens are not included |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `claude/project-thread-i848ax` at `f6c6e90` |
| Result | Works |

## What was done

- The train needs coal to move. It speeds up while coal burns, and coasts to a stop when the coal runs out.
- An on-screen button, or the F key, adds one coal.
- The coal burns orange-red. Keep between 5 and 8 coal in the engine for 3 seconds and it turns blue, which is peak burn.
- During peak burn, coal lasts twice as long. It also saves up to 20 seconds of extra momentum, which makes the train slow down 4 times more gently once the coal is gone.
- More than 8 coal smothers the fire. It turns dark red, still pulls, and can't turn blue until it burns down below 5.

Main files: `Source/NightTrain/Train/NTCoalFire.cpp` (the rules), `Content/NightTrain/Data/CoalSettings.csv` (the numbers) and the new level `L_Test_Coal`. `L_Test_Train` is unchanged and still runs at a fixed speed.

## Evidence

### Peak burn keeps the train moving longer

Two runs played in `L_Test_Coal`, with the speed read from the running train. Each run started with a real click on the button, and the rest of the coal was added with the F key.

![Speed over time: 8 coals with peak burn stop after 53 seconds, 9 smothered coals after 35](speed-over-time.png)

*Look at the right half: after peak burn the train coasts for 23 seconds instead of 8.*

| Measured in the rule test, with the same 8 coals | Normal fire | With peak burn |
|---|---|---|
| Time until the train stops | 32.0 s | 53.0 s |
| Coasting after the last coal | 8.0 s | 23.0 s |

### The fire changes color, and the button works

![Four moments of the 8-coal run](fire-four-moments.png)

*Top left: orange, about to turn blue. Top right: peak burn. Bottom left: no coal left, but still at 3.4 meters per second. Bottom right: stopped.*

### All twelve automatic tests pass

Run with `Automation RunTests NightTrain` after a clean result from `Build.bat NightTrainEditor Win64 Development`:

```
Result: Succeeded
Success  NightTrain.Coal.GivesSpeedThatFadesWhenItRunsOut
Success  NightTrain.Coal.KeepsItsLimits
Success  NightTrain.Coal.MovesTheTrainAndColorsTheFire
Success  NightTrain.Coal.PeakMakesMomentumLastLonger
Success  NightTrain.Coal.ReachesPeakOnlyInTheBlueZone
Success  NightTrain.Coal.ReachesPeakWhenTheTestLevelIsPlayed
Success  NightTrain.Train.CameraShowsTheTrainAndRoomToRun
Success  NightTrain.Train.KeepsCarsApart
Success  NightTrain.Train.KeepsEveryCarOnTheCurve
Success  NightTrain.Train.MovesWhenTheTestLevelIsPlayed
Success  NightTrain.Train.StopsWhenTheTrackRunsOut
Success  NightTrain.Train.WaitsWithoutTrack
12 tests performed
```

The rules give the same result on a slow PC: 8 coals last 53.07 seconds at 15 frames per second and 53.00 at 144.

## Not tested

- Whether it is fun, or whether peak burn is too easy or too hard. That needs a person to play it.
- The dark red smothered fire has no picture here. It was seen in an earlier build, and its brightness changed slightly after that.
- The F key before the first click on the game window. In the test, the window needed a click first.
- The second PC, a packaged Windows build, and the frame rate with the fire on.

## Problems and choices

- **How to reach peak burn** wasn't specified, so the 5 to 8 zone and the 3 seconds are a first guess. Every number is in `CoalSettings.csv`.
- **Top speed** stays at 4 meters per second, even at peak burn, so a runner at Unreal's default 6 can still catch the train.
- **One test failed on its first run.** The test added one coal too few to go over the zone. The test was corrected and the rules were not changed.
- **The test panel is in English only.** It is a test tool and the shared text table doesn't exist yet. The real display needs both languages.
- **This branch starts from pull request 1**, which isn't merged yet, because it needs the train from there.
- **The new test level is called `L_Test_Coal`**, although coal belongs to the Train feature, so that `L_Test_Train` didn't have to change.

## Next

To try it, open `L_Test_Coal` in `Content/NightTrain/Train`, press Play, click the game window and add 7 or 8 coals. To change a number, edit `CoalSettings.csv` and re-import `DT_CoalSettings`. A character who shovels the coal (3.3) replaces the button later.
