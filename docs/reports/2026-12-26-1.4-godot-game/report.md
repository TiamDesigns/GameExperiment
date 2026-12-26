# 1.4: The Godot game is in the repo, with coal, hills, track laying, a testing area and effects

| | |
|---|---|
| Date | 2026-12-26 |
| Task | 1.4, with parts of the coal, track laying, testing area and effects work |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | `1.4-godot-game` at `51eaa5e`. Only text files changed after that |
| Result | Works |

## What was done

- The game moved to Godot 4.8, in `Game/`. The Unreal version is unchanged and only kept to look things up.
- Heroes run, climb and ride on TiamDesigns's five-car train, on two sets of tracks.
- Players fetch coal, stop the train with a brake and climb hills. Without enough coal the train rolls back.
- Four ways to lay track can be compared in one level.
- A testing area has sliders for the camera, light, lens and movement, and ways to see a hero behind a wall.
- There are 21 sample effects for fog, coal fire and spells.
- `main` was merged in up to `cb55a64`, with no conflicts.

| Part | Level or start file | Its own report |
|---|---|---|
| Train by day | `PlayTrainTest.bat` | [New train and town](../2026-12-25-1.4-new-train-and-town/report.md) |
| Night town | `PlayTownTest.bat` | The same report |
| Coal, brake and hills | `PlayCoalTest.bat`, `PlayHillTest.bat` | [Coal, brake and fuel](../2026-12-25-3.2-coal-brake-and-fuel/report.md) |
| Testing area | `PlayTestingArea.bat` | This one, and `Game/testing_area/README.md` |
| Track laying | `Game/track_laying/track_laying_test.tscn` | This one |
| Effects | `Game/effects/viewer/effects_viewer.tscn` | This one, and `Game/effects/README.md` |

## Evidence

**The train runs with its smoke and paint** (Windows, RX 6700 XT, 323 frames a second at 1080p).

![The train by day](train-by-day.jpg)

**The testing area works without the painted heroes.** They are not in this public repo, so the game's block figure stands in.

![Block figures in the testing area](testing-area.jpg)

**Four ways to lay track.** The same trip, played four ways.

![Four ways to lay track](track-laying.jpg)

**The sample effects.** One frame of every version.

![One frame of each effect](effects.jpg)

**Automatic tests.** `python Tools/test_game.py` on Linux ran all 61 tests with every part together. 60 passed. The other one expected at least two painted heroes. It now checks that the key goes to the next hero in the list, and all 14 testing area tests pass, both without and with the painted heroes. GitHub's own checks then ran the whole set on commit `51eaa5e`, and it passed.

`python Tools/ci/check_repo.py` found 0 problems.

## Not tested

- Track laying and the effects on Windows or a real graphics card.
- A controller, and two players.
- TiamDesigns's PC.

## Problems and choices

- The painted hero models are left out, because they have been kept out of the public repo so far.
- `Game/train_look` still holds the train and town look from December 25. The newer version 5 of the train, thinner outlines and walkable town are in `Art/GodotLook`, and are not in the game yet.
- The checks on GitHub now download the game's models. A cache keeps this from using up the monthly limit.
- Nothing on `main` is deleted, and no model, picture or sound is replaced. `AGENTS.md` still describes the Unreal version. A Godot version of it is drafted, and will come in its own pull request.
- Two scripts lost their class name, because the names didn't match the file names. Nothing used them.

## Next

Run `PlayTestingArea.bat` once, because it also gets Godot. Then try any of the levels above. The next step is to bring version 5 of the train and the thinner outlines into the game.
