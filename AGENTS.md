# The Night Train: developer rules

These rules apply to both owners and to every AI agent working in this repo: Claude, OpenAI Codex and Gemini. Read the whole file before you change anything. In this file, "your person" is whoever started you, and "the other person" is the other owner.

The three rules that matter most:

1. **One task, one owner, one branch.** Never work on a task the other person has claimed.
2. **Lock an Unreal file before you edit it.** `.uasset` and `.umap` files can't be merged, so if two people edit one, somebody's work is lost.
3. **Never push to `main`, force-push, or break a lock.** Work reaches `main` only through a pull request with green checks. The other person doesn't have to approve it.

If a rule stops you from finishing, stop and tell your person. Don't work around it.

## 1. Project facts

- 3D train game in Unreal Engine **5.9**, C++ plus Blueprints. Don't upgrade the engine or add plugins unless both people agree.
- The first goal is a 15-minute solo test in the Desert theme. Two-player comes later.
- It must run well on an RX 6700 XT with 16 GB of RAM.
- All player-facing text exists in English and Chinese.
- The code prefix is `NT`, and the main module and content folder are both named `NightTrain`.
- Agreed design lives in `docs/design/`, and decisions in `docs/decisions/`. If code and design disagree, ask your person which is right.

## 2. Before you start

1. Read the GitHub issue. Check that every task it needs is already merged into `main`.
2. Check that the issue is assigned to your person. If it's unassigned, ask them to claim it. If it's assigned to the other person, stop.
3. Run `git status`. If there are changes you didn't make, stop and ask. Don't stash, commit or discard them.
4. Close the Unreal Editor before you pull, merge or switch branches.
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

## 4. Locking Unreal files

This covers `.uasset`, `.umap` and every other type marked `lockable` in `.gitattributes`. These files are read-only until you lock them.

**Before editing an existing file:**

1. Run `git fetch`, then `git log HEAD..origin/main -- <path>`. If it prints anything, your copy is old, so merge `origin/main` first.
2. Run `git lfs locks` to see who holds what.
3. Run `git lfs lock <path>`. If this fails, don't edit the file.

**While you hold a lock:**

- Lock only what you need, just before you need it.
- Locks cover the file on every branch.
- If the editor offers **Make Writable**, refuse. It bypasses the lock.
- If you'll be away for more than two days, merge or hand over the work so the lock can be released.

**After the pull request merges:** switch to `main`, pull, then run `git lfs unlock <path>`. Unlocking before the merge lets the other person edit an old copy. If you abandon a change, restore the file to the version on `main`, then unlock.

Never use `git lfs unlock --force`. Only the two people can decide to do that, together.

## 5. Avoiding clashes

- Write game rules in C++ and keep tunable numbers in text files (`.csv` or `.json`). Use Blueprints for looks and simple connections.
- If a Data Table asset is imported from a text file, the text file is the original. Edit the text, re-import, and commit both.
- Give each feature its own folder and its own test level.
- In shared levels, keep **Use External Actors** on, so each object has its own file. Never rename, move or hand-edit files in `__ExternalActors__` or `__ExternalObjects__`.
- Rename, move or delete assets only inside the Unreal Editor, then run **Fix Up Redirectors**. Lock the asset and everything that refers to it first. Do this in its own pull request.
- Save only the assets you meant to change, never **Save All** without reading the list.
- Change only the lines your task needs. Don't reformat, reorder or tidy nearby code.
- Keep rows in shared `.csv` files sorted by key. Adding rows at the end causes conflicts.

### Shared files

Both people build against these. Say what you will change in its GitHub issue first, so the other person knows, then make it in a small pull request of its own. You don't have to wait for an answer.

| What | Path | Task |
|---|---|---|
| Track data | `Source/NightTrain/Shared/NTTrackData.h` | 2.1 |
| Class and enemy sheets | `docs/design/classes-and-enemies.md` | 4.1 |
| Track and battle hand-off | `Source/NightTrain/Shared/NTBattleHandoff.h` | 5.1 |
| Art style guide | `docs/design/art-style.md` | 6.1 |
| Text table | `Content/NightTrain/Text/` | 7.1 |
| Project settings | `Config/`, `*.uproject`, `*.Build.cs` | any |
| These rules | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.gitattributes`, `.gitignore` | any |

The editor may rewrite files in `Config/` by itself. Commit only the lines you meant to change.

### If there is a conflict anyway

- **Text or code:** read both sides and keep what both were trying to do. If they want different behavior, ask both people. Then build and test again.
- **Unreal or other binary file:** don't choose a side yourself. Tell your person. The usual fix is to keep the version on `main` and redo the smaller change on top of it.

## 6. Folders

```
Source/NightTrain/<Feature>/         C++ for one feature
Source/NightTrain/<Feature>/Tests/   its automated tests
Source/NightTrain/Shared/            data shared between features
Content/NightTrain/<Feature>/        assets and test level for one feature
Content/NightTrain/Data/             tunable numbers as text
Content/NightTrain/Text/             English and Chinese text
docs/design/                         agreed design
docs/decisions/                      one file per decision
```

Features are `Track`, `Train`, `Fog`, `Battle`, `Heroes`, `Enemies`, `Town`, `UI` and `Audio`. Ask before adding one. Keep raw AI images, rejected models and working files out of the repo, because every saved version uses up the 10 GB of large-file storage.

## 7. Naming

Use English, PascalCase and no spaces. Use a full word instead of an unclear abbreviation. Use the same game words everywhere: `Track`, `Carriage`, `Engine` (the locomotive), `Fog`, `Coal`, `Citizen`, `Traveler`, `Hero`, `CityOfLight`.

### C++

| Kind | Pattern | Example |
|---|---|---|
| Actor class | `ANT…` | `ANTTrain` |
| Component or other object | `UNT…` | `UNTFogComponent` |
| Struct | `FNT…` | `FNTTrackPiece` |
| Enum | `ENT…` | `ENTPieceType::CurveLeft` |
| Interface | `INT…` | `INTTrainJob` |
| File | class name without its first letter | `NTTrain.h`, `NTTrain.cpp` |
| Function | verb first | `PlaceTrackPiece()` |
| Yes/no variable | `b` plus a statement | `bIsOnTrack` |
| Number with a unit | unit at the end | `FogDelaySeconds`, `SpeedCmPerSecond` |
| Event | `On…` | `OnCarriageLost` |
| Test | `NightTrain.<Feature>.<WhatItProves>` | `NightTrain.Fog.TakesLastCarriageFirst` |

Otherwise follow Epic's C++ coding standard: tabs, and braces on their own line.

### Unreal assets

Pattern: `Prefix_Name_Detail_Variant`, such as `SM_Carriage_Damaged_A`. Leave out the parts you don't need.

| Asset | Prefix | Asset | Prefix |
|---|---|---|---|
| Blueprint | `BP_` | Material | `M_` |
| Widget Blueprint | `WBP_` | Material Instance | `MI_` |
| Animation Blueprint | `ABP_` | Texture | `T_` |
| Blueprint Interface | `BI_` | Static Mesh | `SM_` |
| Actor Component | `AC_` | Skeletal Mesh | `SK_` |
| Data Table | `DT_` | Skeleton | `SKEL_` |
| Data Asset | `DA_` | Animation Sequence | `AS_` |
| Blueprint Enum | `E_` | Animation Montage | `AM_` |
| Blueprint Structure | `F_` | Niagara System | `FXS_` |
| Input Action | `IA_` | Niagara Emitter | `FXE_` |
| Input Mapping Context | `IMC_` | Sound Wave | `SW_` |
| Level | `L_` | MetaSound Source | `MSS_` |
| Level Sequence | `LS_` | Physics Asset | `PHYS_` |

- Test levels are `L_Test_<Feature>`, such as `L_Test_Fog`.
- Textures end with their use: `_D` color, `_N` normal, `_ORM` packed occlusion, roughness and metallic.
- Never leave names like `NewBlueprint`, `Cube2` or `Final_v3`.

### Data and text

- Data files: `PascalCase.csv`, such as `FogSettings.csv`.
- Text keys: `Area.Screen.Item`, such as `Battle.Hud.ParryHint`.
- Docs: lowercase with hyphens, such as `art-style.md`.

## 8. Comments

- Write comments in English, in full sentences.
- Explain **why**, or a limit the reader can't see. Don't repeat what the code says.
- Put a short `/** … */` comment on every class and public function in a header. Include units and what happens on failure.
- Give every variable designers can edit a tooltip that says what a higher value does.
- Mark unfinished work with a task number, so it can be searched:

  ```cpp
  // TODO(2.4): Fade the fog out when the run ends.
  // FAKE(5.1): Always returns a win until the battle hand-off is merged.
  ```

- In Blueprints, put a comment box around each group of nodes that says what the group is for.
- Update or delete a comment when you change the code it describes.
- Don't leave commented-out code, author names, dates or change history. Git keeps those.

## 9. Player-facing text

Never type player-facing text directly into C++ or a Blueprint. Add a key to the text table with both English and Chinese. If you can't check one of the translations, say so in the pull request.

## 10. Commits

```
type(area): what this commit does

Why it was needed, if that isn't obvious.

Task: 2.4
```

- Types: `feat`, `fix`, `balance` (numbers only), `art`, `audio`, `text`, `refactor`, `test`, `docs`, `chore`.
- The area is a feature name in lowercase, such as `fog`, or `repo` or `shared`.
- Start the summary with a verb such as "add" or "stop". Keep the first line under 72 characters, with no period at the end.
- One purpose per commit. The project should still open and build after each one.
- Stage files by name. Don't use `git add .` or `git add -A`.
- For binary files, say in the body what changed, because nobody can see it in the diff.
- An agent may add its usual `Co-Authored-By` line.

Good: `feat(fog): take the last carriage first`
Good: `balance(battle): widen the parry window to 0.35 seconds`
Bad: `update files`, `fix stuff`, `WIP`

## 11. Pull requests

Before you open one, merge `origin/main` into your branch, build, run the tests and read your own diff. Write the title like a commit summary. In the description, include:

- **What changed**, and the issue it closes (`Closes #12`).
- **How to try it:** which level to open and what to do.
- **Unreal files changed**, with one line each on what changed, and a screenshot if it's visible.
- **Proof:** what you ran and the result, as section 12 asks. If you didn't run something, say so.
- **Still fake or unfinished.**

Then:

1. You don't have to wait for the other person's review or approval. Both people look at the work together at playtests and design reviews, and change or revert it then if needed.
2. If the other person does comment, the author fixes it. The reviewer doesn't push to the author's branch.
3. If `main` moved, merge it in and test again.
4. **Squash and merge**, one pull request at a time. An agent merges only when its person tells it to and the checks are green.
5. Unlock the files, delete the branch, and write the hand-over in the issue: what changed, where it is, and what is still fake.

## 12. Build and test

<!-- Task 1.5 replaces this line with the real commands. -->
There is no build command yet. Until task 1.5 is merged, build and test by hand in the editor and say so in the pull request.

- New game rules need an automated test. Looks and feel need a person to play them.
- Never delete, skip or weaken a test to make it pass.
- Never say something works if you haven't run it.

### Proof of work

An agent tests its own work before it calls a task done, and shows proof in its work report and to its person. Proof comes from running the final version of the change:

- **Code:** the build and test commands, the commit they ran on, and the lines that show the result.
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

GitHub runs `Tools/ci/check_repo.py` on every push and pull request. Run it yourself first, after staging your files:

```
python Tools/ci/check_repo.py
```

It checks large-file storage, asset and class names, data files, leaked secrets, work reports, the pull request title and that Proof links a report. It can't compile the C++ or open Unreal, so a green check doesn't replace proof. Don't merge while it is red.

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
