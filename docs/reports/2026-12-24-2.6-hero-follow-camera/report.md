# 2.6: A camera that follows the heroes, as a preview to agree on

| | |
|---|---|
| Date | 2026-12-24 |
| Task | 2.6 follow camera, a new idea for it. There is no issue yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-276p0b` at `8a8aef5` |
| Result | Partly works: the browser preview works, and the Unreal code has not been compiled |

## What was done

- A playable browser preview shows the idea with the new train model: the camera follows one or two heroes from 25 meters, and the screen splits when they get far apart.
- New Unreal code does the same for one hero: a flat walkway over all cars, a stand-in hero who can run across it, and a camera that follows the hero.
- The game itself doesn't change. The current camera, its settings and the test level are untouched, and the new code runs only when it is asked for by name.

Main files: `Source/NightTrain/Heroes/`. The browser preview is not in this repo, because the train model in it is large.

## Evidence

### Heroes look about twice as big

The browser preview uses the same angle and field of view as `TrainCameraSettings.csv`. Its pictures aren't in this folder yet, because the large-file storage could not be reached from where this was made. Tiam has them.

| At 1920 x 1080, calculated from the camera's settings | Today, 55 m | Idea, 25 m |
|---|---|---|
| Height of a 1.8 m hero in the middle of the screen | 35 pixels | 77 pixels |
| Width of the ground in view | 64 m | 29 m |

### Two players split and join

This is only in the browser preview, not in the Unreal code. In the preview each hero stayed on their own picture for a whole test run:

```
ok   both move at once, opposite ways 33.8 m apart
ok   screen split
ok   split starts without a visible jump mean difference 0.08 of 255
ok   each hero stays on own picture worst 81% to the edge
```

### The rules of the Unreal code pass their tests outside Unreal

There is no Unreal here, so the C++ was compiled with g++ against small stand-ins for the Unreal types. This runs the real files of this branch, but it can't prove that they compile in Unreal.

```
48 runs, 0 stuck. The biggest step was 14.1 cm and a normal one is 10.0 cm.
Success  NightTrain.Heroes.CanRunAcrossTheTopOfEveryCar
Five minutes of random running visited 4 cars and left the deck in 0 frames. The furthest from the middle of a gangway was 85 cm.
Success  NightTrain.Heroes.StaysOnTheDeckWhereverTheyPush
The hero's feet got at most 22% of the way from the middle of the screen to its edge.
Success  NightTrain.Heroes.CameraKeepsTheHeroNearTheMiddle
Success  NightTrain.Train.CameraShowsTheTrainAndRoomToRun
```

The first test found two real mistakes, which are fixed. Without each fix it fails:

```
Without easing between cars:    The biggest step was 30.3 cm. Fail
Without sliding to the gangway: 48 runs, 48 stuck. Fail
```

## Not tested

- **Unreal:** the code has not been compiled, opened or played there, and its tests have not run there. The PC it was made for had no C++ compiler when it was last checked.
- The other tests in `Train/Tests/NTTrainTests.cpp` were not run. No file they cover was changed.
- The two pictures of the preview still have to be added to this folder.
- A gamepad, and frame rate on the RX 6700 XT.

## Problems and choices

- **The whole train is never in view.** The preview adds a small map of the train that shows which car each hero is on. That was not asked for.
- **The gangway is 80 cm to each side of its middle,** and on this tight test loop a hero can step 5 cm past that for a moment while changing cars. The wider curves that the new train needs will make this smaller.
- **The deck is a flat plate laid over the block cars,** because the block engine has no flat top. The new train model has a real deck.
- **The camera's numbers are in code for now.** Moving them to `TrainCameraSettings.csv` also means importing the table again in Unreal.
- **To decide together:** follow the heroes from 25 meters or keep today's view, and whether two players on one PC get a split screen.

## Next

Build the project, then start the preview with this command from the project folder:

```
"<Unreal folder>\Engine\Binaries\Win64\UnrealEditor.exe" "%CD%\NightTrain.uproject" "/Game/NightTrain/Train/L_Test_Train?game=/Script/NightTrain.NTHeroPreviewGameMode" -game -windowed -resx=1600 -resy=900
```

Move with W A S D, the arrow keys or the left stick. If both owners like it, the next step is to move the settings into the table and put the new train on wider track.
