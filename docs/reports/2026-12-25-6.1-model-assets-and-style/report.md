# 6.1: Both owners' agents can find the train and town models and match their style

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1 (art style guide), in part. No issue exists for it yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-o85av3` at `adc241c`. Only this report and one line about download size came after it |
| Result | Works |

## What was done

- **Before:** the repo had a block train and test ground. The painted models and the look they follow were only in one owner's Claude project, where the other owner's agent couldn't see them.
- **After:** the new `Art/` folder holds the four-car train (14 parts), 110 town, shrine, ruin and nature models, and the art direction.
- [Art/README.md](../../../Art/README.md) is the starting point. It says how to download the files, find a model and make a new one that matches. The main `README.md` links to it.
- The scripts that build the models are included, with the shared colors, outlines and railway signs.

## Evidence

**The files on GitHub are the finished ones and open.** The branch was downloaded fresh from GitHub. Every model and texture was compared with its original, and every FBX was opened in an empty Blender 5.2.6 and checked against its listed size, triangles and texture.

```
files compared with originals: 357 different: 0 []
train parts:        14 of 14 OK, with collision and attachment points
environment models: 110 of 110 OK
```

**They work together.** This town was rendered from the fresh download, with the included `town.py`. Look for the train at the bottom, and the colored figures, which are the size of a hero.

![Town and train rendered from the fresh download](town-from-fresh-download.jpg)

![A sample of the environment models, seen from above](model-samples.jpg)
A sample of the environment models from above: buildings, shrines, trees and rocks.

![The four-car train](train.jpg)
The train, from the pictures in `Art/Train/pictures`.

**A model can be built from the included scripts.** `run.py --fast Town_Well` gave the same size and triangle count as the finished well (2,124).

**Repo rules.**

```
Checked 826 files and found 0 problem(s).
```

## Not tested

- Nothing was imported into Unreal, so scale, collision, materials and frame rate there are unknown.
- yoyoxu07's agent has not tried the guide.
- The train's full rebuild from its scripts. It needs a separate program that is not in the repo.

## Problems and choices

- **New top folder.** `AGENTS.md` has no place for Blender source files, so they are in `Art/`. Files inside `Content/` could be picked up by Unreal by mistake. TiamDesigns chose to go ahead and review it together later.
- **Not the agreed style guide.** The style notes are TiamDesigns's direction. The shared guide, `docs/design/art-style.md`, is still to be written, after a review together.
- **The camera is still open.** The rules are written for a camera 25 m away. The game uses 55 m now.
- **Left out:** the AI-made concept sheets, because section 6 of `AGENTS.md` keeps raw AI images out. Pictures that contained them, a pipeline test model and other tools were also left out.
- **Preview pictures** were saved as JPG instead of PNG to save space. Models and textures were not changed.
- The files use about 0.27 GB of the 10 GB large-file storage. The repo is public, so anyone can download them.
- The train is too big for the current test loop. It needs curves of about 42 m radius or more.

## Next

yoyoxu07's agent should read `Art/README.md` first. Then import one house and one carriage into Unreal to test scale, collision and an outline material.
