# 1.4: A block train follows a curved track, and the camera follows the train

| | |
|---|---|
| Date | 2026-12-24 |
| Task | 1.4, plus the follow camera from 2.6 |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `claude/project-thread-aadpqx` at `188be37` |
| Result | Works |

## What was done

- An engine and three carriages, made of plain blocks, drive around a loop that bends left and right.
- A camera follows the middle of the train from above. It shows the whole train and leaves room to run beside and behind it.
- The camera never turns, so moving "up" will mean the same direction on every curve.
- The train moves at 4 meters per second. Unreal's default running speed is 6, so a runner will be able to catch up.
- Speed, train length, zoom and angle are in two CSV files.

Main files: `Source/NightTrain/Train/`, `Source/NightTrain/Track/`, `Content/NightTrain/Data/TrainSettings.csv`, `Content/NightTrain/Data/TrainCameraSettings.csv` and the level `L_Test_Train`.

## Evidence

### The train drives a lap and stays in view

Played in the editor, with a frame captured every second for a whole lap.

![Four moments of one lap, with the whole train in view each time](lap-four-moments.png)

*Look for the whole train in every picture, with ground on both sides of it. The small posts are the size of a person, and the cubes are 1 meter wide.*

### All six automatic tests pass

Run with `Automation RunTests NightTrain` after a clean result from `Build.bat NightTrainEditor Win64 Development`:

```
Result: Succeeded
Success  NightTrain.Train.CameraShowsTheTrainAndRoomToRun
Success  NightTrain.Train.KeepsCarsApart
Success  NightTrain.Train.KeepsEveryCarOnTheCurve
Success  NightTrain.Train.MovesWhenTheTestLevelIsPlayed
Success  NightTrain.Train.StopsWhenTheTrackRunsOut
Success  NightTrain.Train.WaitsWithoutTrack
```

| Measured over one lap | Result | Limit in the test |
|---|---|---|
| Furthest a car gets from the middle of the track | 33 cm | 75 cm, where the rails are |
| Furthest a car points away from the track | 2.2 degrees | 10 degrees |
| Room kept in view, 8 m beside every car and 5 m behind the last | Reaches 89% of the way to the screen edge | 100% |
| Biggest camera step in one frame | 6.5 cm | 13.3 cm |

### The bug that kept the train still is fixed

When the level was first played, the train did not move, although the rule tests passed. Playing a level copies it, and the copy lost the list of cars. A new test plays the real level:

```
Without the fix:  Fail     MovesWhenTheTestLevelIsPlayed - The train did not move in the level being played.
With the fix:     Success  MovesWhenTheTestLevelIsPlayed
```

## Not tested

- The second PC.
- A character running out of the train and back. There is no character yet, so only the space in view was checked.
- A packaged Windows build. It has only run in the editor.
- Screens that aren't 16:9.

## Problems and choices

- **Train speed:** lowered from 6 to 4 meters per second without asking. Change it in `TrainSettings.csv`.
- **Zoom:** a camera 50 meters away cut off part of the room to run, so it is 55 meters away. People look small from there. Playtesting should decide.
- **Unreal's video recorder** wrote a damaged MP4, so the proof is made from still frames.
- **Smart App Control** in Windows blocked one build of the game. It was turned off by the PC's owner.
- Some includes use `../` paths. Adding the module folder to `NightTrain.Build.cs` would tidy this, but that is a shared file.

## Next

To try it, open `L_Test_Train` in `Content/NightTrain/Train` and press Play. Next come the track data (2.1) and a character who can run out of the train (3.1, 3.4). Damage for falling too far behind the camera comes after that.
