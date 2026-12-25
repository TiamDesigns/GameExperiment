# The Night Train: developer rules

These rules apply to both owners and to every AI agent working in this repo: Claude, OpenAI Codex and Gemini. Read the whole file before you change anything. In this file, "your person" is whoever started you, and "the other person" is the other owner.

The three rules that matter most:

1. **One task, one owner, one branch.** Never work on a task the other person has claimed.
2. **Lock a model, picture or sound before you edit it.** These files can't be merged, so if two people edit one, somebody's work is lost. Godot scenes and scripts are text and need no lock.
3. **Never push to `main`, force-push, or break a lock.** Work reaches `main` only through a pull request with green checks. The other person doesn't have to approve it.

If a rule stops you from finishing, stop and tell your person. Don't work around it.

## 1. Project facts

- 3D train game in **Godot 4.8**, written in GDScript. Forward+ renderer and Jolt physics. Don't upgrade the engine or add plugins unless both people agree.
- The game is the Godot project in `Game/`. Open `Game/project.godot`.
- The Unreal 5.9 version in `Source/`, `Content/`, `Config/` and `NightTrain.uproject` is kept to look things up. Don't change it.
- The first goal is a 15-minute solo test in the Desert theme. Two-player comes later.
- It must run well on an RX 6700 XT with 16 GB of RAM.
- All player-facing text exists in English and Chinese.
- One unit is one meter and Y is up. The train and its models face +X, and its right side is +Z. The top of the rails is at height 0.
- Agreed design lives in `docs/design/`, and decisions in `docs/decisions/`. If code and design disagree, ask your person which is right.

## 2. Before you start

1. Read the GitHub issue. Check that every task it needs is already merged into `main`.
2. Check that the issue is assigned to your person. If it's unassigned, ask them to claim it. If it's assigned to the other person, stop.
3. Run `git status`. If there are changes you didn't make, stop and ask. Don't stash, commit or discard them.
4. Save your scenes and close the Godot editor before you pull, merge or switch branches.
5. Start from the latest `main`:

   ```
   git switch main
   git pull --ff-only
   git switch -c 2.4-fog
   ```

6. Tell your person which files you expect to change. If any belong to another open branch or pull request, settle who goes first.

Only one agent works in a project folder at a time. A second agent needs its own clone. Locks belong to a GitHub account, so they do **not** protect one person's two agents from each other.

## 3. Branches

- Name: `<task number>-<short-name>`, lowercase with hyphens, such as `2.4-fog`. For work without a task number, use `fix-`, `docs-` or `chore-`, such as `fix-train-stuck-on-curve`.
- One task per branch, and only one person pushes to it.
- Always branch from `main`, never from another unmerged branch.
- Keep branches short, ideally merged within a few days. Split a size L task into several pull requests.
- To catch up, run `git fetch` and then `git merge origin/main`. Don't rebase a branch you have pushed.
- Delete the branch after it merges, and don't reuse it.

## 4. Locking files that can't be merged

This covers models, pictures and sounds: every type marked `lockable` in `.gitattributes`, such as `.blend`, `.fbx`, `.glb`, `.png` and `.wav`. These files are read-only until you lock them. Godot's own files (`.gd`, `.tscn`, `.tres`, `.gdshader`) are text and are never locked.

**Before editing an existing file:**

1. Run `git fetch`, then `git log HEAD..origin/main -- <path>`. If it prints anything, your copy is old, so merge `origin/main` first.
2. Run `git lfs locks` to see who holds what.
3. Run `git lfs lock <path>`. If this fails, don't edit the file.

**While you hold a lock:**

- Lock only what you need, just before you need it.
- Locks cover the file on every branch.
- Don't make a read-only file writable by hand. That bypasses the lock.
- If you'll be away for more than two days, merge or hand over the work so the lock can be released.

**After the pull request merges:** switch to `main`, pull, then run `git lfs unlock <path>`. Unlocking before the merge lets the other person edit an old copy. If you abandon a change, restore the file to the version on `main`, then unlock.

Never use `git lfs unlock --force`. Only the two people can decide to do that, together.

## 5. Avoiding clashes

- Keep tunable numbers in a settings resource: a `.gd` class with `@export` values, and a `.tres` file with the numbers. Don't put them in the middle of the code.
- Give each feature its own folder and its own test level.
- Build big scenes from small ones. Two people can work on two small scenes, but one large scene causes conflicts.
- Put each new object of a shared level in its own scene, and only place that scene in the level.
- Rename, move or delete files inside the Godot editor, so it updates every scene that uses them. Do this in its own pull request.
- Commit the `.uid` and `.import` files that Godot makes next to your files. Never commit the `.godot/` folder.
- Godot can rewrite a scene or `project.godot` when it saves. Read the diff and commit only the changes you meant to make.
- Don't edit a scene file as text while it is open in the editor, because the editor will save over it.
- Change only the lines your task needs. Don't reformat, reorder or tidy nearby code.
- Keep rows in shared `.csv` files sorted by key. Adding rows at the end causes conflicts.

### Shared files

Both people build against these. Say what you will change in its GitHub issue first, so the other person knows, then make it in a small pull request of its own. You don't have to wait for an answer.

| What | Path | Task |
|---|---|---|
| Track and train | `Game/track/nt_track.gd`, `Game/train/nt_train.gd`, `Game/train/nt_train_drive.gd` | 2.1 |
| Class and enemy sheets | `docs/design/classes-and-enemies.md` | 4.1 |
| Track and battle hand-off | `Game/shared/`, not made yet | 5.1 |
| Art style guide | `docs/design/art-style.md` | 6.1 |
| Text table | `Game/shared/text/game_text.csv` | 7.1 |
| Project settings | `Game/project.godot`, `Game/addons/` | any |
| These rules | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.gitattributes`, `.gitignore` | any |

### If there is a conflict anyway

- **Text or code:** read both sides and keep what both were trying to do. If they want different behavior, ask both people. Then test again.
- **Scene or resource file:** keep the nodes and values from both sides. Then open it in Godot and play its test level, because a scene can load and still be wrong.
- **Model, picture or other binary file:** don't choose a side yourself. Tell your person. The usual fix is to keep the version on `main` and redo the smaller change on top of it.

## 6. Folders

```
Game/<feature>/          scripts, scenes, settings and assets of one feature
Game/<feature>/tests/    its automatic tests
Game/shared/             things used by several features: look, text, data
Game/levels/             levels that put features together
Game/tests/              the test runner
Game/addons/             plugins both people agreed on
Art/                     Blender source files (Art/README.md)
Tools/                   scripts for tests and checks
docs/design/             agreed design
docs/decisions/          one file per decision
```

Features are `track`, `train`, `coal`, `fog`, `battle`, `heroes`, `enemies`, `town`, `camera`, `ui`, `audio`, `effects`, `track_laying` and `testing_area`. Ask before adding one. Put only the finished `.glb` or `.fbx` and its textures in `Game/`, and leave the `.blend` in `Art/`. Keep raw AI images, rejected models and working files out of the repo, because every saved version uses up the 10 GB of large-file storage.

## 7. Naming

Use English and no spaces. Use a full word instead of an unclear abbreviation. Use the same game words everywhere: `Track`, `Carriage`, `Engine` (the locomotive), `Fog`, `Coal`, `Citizen`, `Traveler`, `Hero`, `CityOfLight`.

### GDScript

| Kind | Pattern | Example |
|---|---|---|
| Class | `NT` and PascalCase | `class_name NTTrain` |
| File | the class name in snake_case | `nt_train.gd` |
| Settings class | `NT…Settings` | `NTHeroSettings` in `nt_hero_settings.gd` |
| Function | snake_case, verb first | `place_track_piece()` |
| Variable | snake_case | `front_distance` |
| Yes/no variable | a statement | `is_on_track`, `controls_enabled` |
| Private function or variable | starts with `_` | `_place_cars()` |
| Constant | capitals | `BRAKING` |
| Signal | what happened, in the past | `carriage_lost` |
| Test | `test_` and what it proves | `test_land_where_they_jumped()` |

- Give every variable, parameter and return value a type.
- Values are in meters, seconds and degrees. Say so in the comment, and use the name if another unit is needed, such as `width_pixels`.
- Otherwise follow Godot's GDScript style guide, with tabs.

### Scenes and assets

| File | Pattern | Example |
|---|---|---|
| Scene | snake_case | `hero_camera.tscn` |
| Test level | `test_<feature>.tscn` | `test_heroes.tscn` |
| Settings | `<thing>_settings.tres` | `train_settings.tres` |
| Node in a scene | PascalCase | `HeroCamera` |
| Model | `SM_`, or `SK_` if it has bones | `SM_Carriage_Damaged_A.glb` |
| Texture | `T_`, ending with its use | `T_Train_Engine_D.png` |
| Sound | `SW_` | `SW_Whistle.wav` |

- Models, textures and sounds keep the names they have in `Art/`, so a file is easy to follow from Blender to the game.
- Texture endings: `_D` color, `_E` glow, `_N` normal, `_ORM` packed occlusion, roughness and metallic.
- Never leave names like `Node3D2`, `new_scene` or `final_v3`.

### Data and text

- Tables: snake_case, such as `game_text.csv`.
- Text keys: `Area.Screen.Item`, such as `Battle.Hud.ParryHint`.
- Docs: lowercase with hyphens, such as `art-style.md`.

## 8. Comments

- Write comments in English, in full sentences.
- Explain **why**, or a limit the reader can't see. Don't repeat what the code says.
- Put a short `##` comment on every class and public function. Include units and what happens on failure. Godot shows these in its help and in the Inspector.
- Give every `@export` value a `##` comment that says what a higher value does, and an `@export_range` so it gets a slider.
- Mark unfinished work with a task number, so it can be searched:

  ```gdscript
  # TODO(2.4): Fade the fog out when the run ends.
  # FAKE(5.1): Always returns a win until the battle hand-off is merged.
  ```

- Update or delete a comment when you change the code it describes.
- Don't leave commented-out code, author names, dates or change history. Git keeps those.

## 9. Player-facing text

Never type player-facing text directly into a script or scene. Add a key to `Game/shared/text/game_text.csv` with both English and Chinese, and show it with `tr("Battle.Hud.ParryHint")`. If you can't check one of the translations, say so in the pull request.

## 10. Commits

```
type(area): what this commit does

Why it was needed, if that isn't obvious.

Task: 2.4
```

- Types: `feat`, `fix`, `balance` (numbers only), `art`, `audio`, `text`, `refactor`, `test`, `docs`, `chore`.
- The area is a feature name in lowercase, such as `fog`, or `repo` or `shared`.
- Start the summary with a verb such as "add" or "stop". Keep the first line under 72 characters, with no period at the end.
- One purpose per commit. The project should still open and run after each one.
- Stage files by name. Don't use `git add .` or `git add -A`.
- For binary files, say in the body what changed, because nobody can see it in the diff.
- An agent may add its usual `Co-Authored-By` line.

Good: `feat(fog): take the last carriage first`
Good: `balance(battle): widen the parry window to 0.35 seconds`
Bad: `update files`, `fix stuff`, `WIP`

## 11. Pull requests

Before you open one, merge `origin/main` into your branch, run the tests and read your own diff. Write the title like a commit summary. In the description, include:

- **What changed**, and the issue it closes (`Closes #12`).
- **How to try it:** which level to open and what to do.
- **Scenes and art changed**, with one line each on what changed, and a screenshot if it's visible.
- **Proof:** what you ran and the result, as section 12 asks. If you didn't run something, say so.
- **Still fake or unfinished.**

Then:

1. You don't have to wait for the other person's review or approval. Both people look at the work together at playtests and design reviews, and change or revert it then if needed.
2. If the other person does comment, the author fixes it. The reviewer doesn't push to the author's branch.
3. If `main` moved, merge it in and test again.
4. **Squash and merge**, one pull request at a time. An agent merges only when its person tells it to and the checks are green.
5. Unlock the files, delete the branch, and write the hand-over in the issue: what changed, where it is, and what is still fake.

## 12. Test

Godot needs no build. Run every automatic test, without opening a window:

```
python Tools/test_game.py
```

To run some of them, add part of a name, such as `python Tools/test_game.py heroes`. If Godot isn't on the PATH, set the `GODOT` environment variable to its program file. On Windows, use the one that ends in `_console.exe`.

- Tests are `test_*.gd` files in a feature's `tests` folder and extend `NTTest`.
- New game rules need an automatic test. Looks and feel need a person to play them.
- Godot can report success although a script has an error. `test_game.py` looks for those, so use it instead of starting Godot by hand.
- Never delete, skip or weaken a test to make it pass.
- Never say something works if you haven't run it.

### Proof of work

An agent tests its own work before it calls a task done, and shows proof in its work report and to its person. Proof comes from running the final version of the change:

- **Code:** the test command, the commit they ran on, and the lines that show the result.
- **Anything visible or that moves:** a screenshot or short clip from the running game.
- **A bug fix:** a test or steps that fail without the fix and pass with it.
- **Anything not tested:** say what and why.

"It should work" is not proof, and neither is reading the code.

### Work reports

Every time an agent changes the project, it writes a report that shows what was done, with evidence. Questions and reviews that change nothing don't need one.

1. Copy `docs/reports/TEMPLATE.md` to `docs/reports/<date>-<task>-<short-name>/report.md`, such as `docs/reports/2026-12-24-2.4-fog/report.md`. Keep every section.
2. Put the pictures in the same folder: screenshots or renders for visible work, and graphs for speed or balance. Use real output from the tested version, never a mock-up or an invented number.
3. Commit the report on the same branch as the work, and link it in the pull request's Proof section. Also post the report itself, with its pictures, in the chat or thread where you did the work, so your person can review it there. A link alone isn't enough.
4. Keep one report per task and update it until the work merges. After that, leave it as a record and write a new one.

The repo is public and large-file storage is limited, so:

- Keep each picture under 1 MB, and use only the ones that prove something. Upload longer clips to the pull request instead.
- Capture only the game, editor or graph window, never the whole desktop. Leave out real names, emails, personal folder paths and keys.

### Automatic checks

GitHub runs the game's tests and `Tools/ci/check_repo.py` on every push and pull request. Run both yourself first, after staging your files:

```
python Tools/test_game.py
python Tools/ci/check_repo.py
```

The second one checks large-file storage, file and class names, data files, leaked secrets, work reports, the pull request title and that Proof links a report. Neither can judge how the game looks or feels, so a green check doesn't replace proof. Don't merge while it is red.

## 13. What an agent must never do

- Push to `main`, force-push, or rewrite pushed history.
- Run `git reset --hard`, `git clean`, `git restore` or `git stash drop` on changes it didn't make.
- Make a locked file writable, force an unlock, turn off lock checking, or use `--no-verify`.
- Change or close the other person's branch, issue or pull request.
- Commit passwords, API keys, or assets with an unclear license.
- Change the agreed design or these rules unless its person asks for it.

## 14. Decisions and rule changes

Record each decision that affects both people as its own file, such as `docs/decisions/2026-12-24-use-hex-map.md`. Give the decision, the reason and who made it. Separate files never conflict.

To change these rules, open a pull request and update `docs/AGENTS.zh-CN.md` in the same one. Tell the other person what changed. If the two differ, this English file wins.
