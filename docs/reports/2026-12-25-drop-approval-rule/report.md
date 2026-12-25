# Drop the approval rule: either owner can merge without waiting

| | |
|---|---|
| Date | 2026-12-25 |
| Task | No task number, asked for by TiamDesigns |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-o85av3`, tested with all files staged, before the commit |
| Result | Works |

## What was done

- **Before:** the other person had to approve every merge, design change and rule change.
- **After:** a pull request can be merged when its checks are green and the author's person asks for it. Review happens together at playtests and design reviews.
- Changed `AGENTS.md`, its Chinese version, and the branch protection advice in `docs/repo-setup.md`. The decision is in `docs/decisions/`.

## Evidence

The rule lines that changed:

```diff
-3. **Never push to `main`, force-push, or break a lock.** Work reaches `main` only through a pull request that the other person has approved.
+3. **Never push to `main`, force-push, or break a lock.** Work reaches `main` only through a pull request with green checks. The other person doesn't have to approve it.
-Both people build against these. Agree on a change in its GitHub issue first, then make it in a small pull request of its own.
+Both people build against these. Say what you will change in its GitHub issue first, so the other person knows, then make it in a small pull request of its own. You don't have to wait for an answer.
-1. The other person's agent reviews it and the other person plays it. An agent's review never counts as the person's approval.
-2. The author fixes the comments. The reviewer doesn't push to the author's branch.
+1. You don't have to wait for the other person's review or approval. Both people look at the work together at playtests and design reviews, and change or revert it then if needed.
+2. If the other person does comment, the author fixes it. The reviewer doesn't push to the author's branch.
-4. **Squash and merge**, one pull request at a time. An agent merges only when its person tells it to and the other person has approved.
+4. **Squash and merge**, one pull request at a time. An agent merges only when its person tells it to and the checks are green.
-- Change the agreed design or these rules without both people's approval.
+- Change the agreed design or these rules unless its person asks for it.
-Record each decision that affects both people as its own file, such as `docs/decisions/2026-12-24-use-hex-map.md`. Give the decision, the reason and who agreed. Separate files never conflict.
+Record each decision that affects both people as its own file, such as `docs/decisions/2026-12-24-use-hex-map.md`. Give the decision, the reason and who made it. Separate files never conflict.
-To change these rules, open a pull request that both people approve, and update `docs/AGENTS.zh-CN.md` in the same one. If the two differ, this English file wins.
+To change these rules, open a pull request and update `docs/AGENTS.zh-CN.md` in the same one. Tell the other person what changed. If the two differ, this English file wins.
```

The repo check, which also compares the English and Chinese sections:

```
Checked 848 files and found 0 problem(s).
```

## Not tested

- A fluent reader has not checked the new Chinese lines.
- An agent that already has the old rules open must pull `main` and read them again.

## Problems and choices

- Shared files, such as project settings, no longer need agreement first. The author still says in the issue what will change, so the other person isn't surprised.
- Upgrading the engine, adding plugins and forcing an unlock still need both people, because they can break the other person's setup or lose work.
- An agent still merges only when its own person asks.

## Next

Both owners pull `main`, so their agents read the new rules.
