# Repo setup

The locking rules in `AGENTS.md` only work after this setup. It is part of task 1.1.

## Once for the repo

Do this before the first Unreal file is committed.

1. Put `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and this `docs` folder in the top folder of the repo.
2. Create `.gitattributes` in the same place:

   ```gitattributes
   * text=auto

   # Unreal files
   *.uasset filter=lfs diff=lfs merge=lfs -text lockable
   *.umap   filter=lfs diff=lfs merge=lfs -text lockable

   # Models, images and sound
   *.fbx    filter=lfs diff=lfs merge=lfs -text lockable
   *.glb    filter=lfs diff=lfs merge=lfs -text lockable
   *.blend  filter=lfs diff=lfs merge=lfs -text lockable
   *.psd    filter=lfs diff=lfs merge=lfs -text lockable
   *.png    filter=lfs diff=lfs merge=lfs -text lockable
   *.jpg    filter=lfs diff=lfs merge=lfs -text lockable
   *.tga    filter=lfs diff=lfs merge=lfs -text lockable
   *.exr    filter=lfs diff=lfs merge=lfs -text lockable
   *.wav    filter=lfs diff=lfs merge=lfs -text lockable
   *.ogg    filter=lfs diff=lfs merge=lfs -text lockable
   *.ttf    filter=lfs diff=lfs merge=lfs -text lockable
   *.otf    filter=lfs diff=lfs merge=lfs -text lockable
   ```

3. Create `.gitignore`:

   ```gitignore
   # Made by Unreal, different on each PC
   Binaries/
   DerivedDataCache/
   Intermediate/
   Saved/

   # Made by code editors
   .vs/
   .idea/
   *.sln
   *.slnx

   # Personal agent settings
   CLAUDE.local.md
   .claude/settings.local.json

   # Secrets
   .env
   ```

4. On GitHub, make the repo private. In **Settings > General > Pull Requests**, allow only squash merging and turn on automatic branch deletion.
5. If the repo owner's plan allows it, protect `main`: require a pull request with no required approvals, require the `repo-checks` status check, and block force pushes. This is free while the repo is public. GitHub offers this for private repos on Pro and Team, not on the free plan. Without it, GitHub won't stop a direct push to `main`, so the rule depends on both of you and your agents following it.

## Once on each PC

```
git lfs install
git clone https://github.com/TiamDesigns/GameExperiment.git
cd GameExperiment
git config lfs.https://github.com/TiamDesigns/GameExperiment.git/info/lfs.locksverify true
git config pull.ff only
```

The `locksverify` line makes Git refuse a push that changes a file the other person has locked.

## Check that each agent has the rules

| Agent | File it reads |
|---|---|
| Claude Code | `CLAUDE.md`, which imports `AGENTS.md` |
| OpenAI Codex | `AGENTS.md` |
| Gemini CLI | `GEMINI.md`, which imports `AGENTS.md` |
| A chat app that can't see the repo | Attach `AGENTS.md` to the chat |

Start each agent in the repo's top folder and ask: "Which file types must I lock, and when do I unlock them?" It should answer Unreal files and the other lockable types, unlocked after the pull request merges.

## Check that locks work

Do this together in task 1.6.

1. One of you locks a test asset with `git lfs lock <path>`.
2. The other runs `git lfs locks` and sees it.
3. The other tries to lock the same file and is refused.
4. The first person changes it, merges it, pulls `main` and unlocks it.
5. The other pulls, locks it and sees the new version.
