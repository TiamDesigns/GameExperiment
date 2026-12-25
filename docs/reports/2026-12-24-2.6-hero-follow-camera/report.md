# 2.6: The camera follows the player's hero from 25 meters

| | |
|---|---|
| Date | 2026-12-24, finished 2026-12-25 |
| Task | 2.6 follow camera. There is no issue yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-276p0b` at `33a3e32` |
| Result | Not proven yet: the code has never been compiled or run in Unreal |

## What was done

- As soon as a player controls a character, the view follows that character from 25 meters. The mouse wheel zooms between 15 and 82 meters.
- It works in every level that has a train camera, without changing the level. Without a character, the level still shows the whole train.
- It keeps the angle, field of view and direction of today's camera, and it never turns.
- On `main` nothing looks different yet, because `main` has no hero. The hero is on the branch `claude/project-thread-0bt68n`.

Main files: `NTHeroCamera` and `NTHeroCameraSubsystem` in `Source/NightTrain/Heroes/`.

## Evidence

### Heroes look about twice as big as from 55 meters

These pictures come from a browser preview of the idea with the new train model, **not from Unreal**.

![The camera 55 meters away, and following a hero from 25 meters](before-after.jpg)

*Look for the hero with the red ring.*

| At 1920 x 1080, calculated from the camera's settings | 82 m, hero branch | 55 m, `main` | 25 m, this change |
|---|---|---|---|
| Height of a 1.8 m hero in the middle of the screen | 23 pixels | 35 pixels | 77 pixels |
| Width of the ground in view | 95 m | 64 m | 29 m |

### The rules pass their tests outside Unreal

There is no Unreal here, so the files of this branch were compiled with clang against small stand-ins for the Unreal types. This checks the logic. It can't prove that they compile in Unreal.

```
The hero got at most 15% of the way from the middle of the screen to its edge.
Success  NightTrain.Heroes.CameraKeepsTheHeroNearTheMiddle
Success  NightTrain.Heroes.CameraTakesOverWhenAPlayerHasACharacter
Success  NightTrain.Train.CameraShowsTheTrainAndRoomToRun
```

Without the check that protects other views, the second test fails as it should: `FAILED: It doesn't interrupt another view`.

### It fits with the hero branch

No file is changed by both branches. These files also compile, with the same stand-ins, against the camera headers of `claude/project-thread-0bt68n` at `e87782a`.

## Not tested

- **Unreal:** the code has not been compiled, opened or played, and its tests have not run there.
- Following the real hero, zooming with a real mouse wheel, and frame rate.
- The tests in `NTTrainTests.cpp`. No file they cover was changed.

## Problems and choices

- **A first version had its own stand-in hero and walkway.** They were removed, because the hero branch already has a real hero who runs, jumps and climbs.
- **The whole train is no longer in view during play.** Zooming out to 82 meters still shows it, centered on the hero.
- **The mouse wheel now changes this camera** instead of the train camera's own zoom from the hero branch, which isn't used while a hero is followed.
- **The numbers are in code for now.** Moving them to `TrainCameraSettings.csv` also means importing the table again in Unreal, and the hero branch has changed that table.
- **Split screen isn't in the game.** It is only in the browser preview:

![Two heroes sharing a screen, then split](split-screen.jpg)

*Left: close together. Right: far apart.*

## Next

1. Merge the hero branch, then build and run `Automation RunTests NightTrain`.
2. Open `L_Test_Heroes` and press Play. The view should start close to the hero and follow them across the train.
3. Decide in a playtest if 25 meters feels right. It is `Settings.DistanceCm` in `NTHeroCamera.cpp`.
