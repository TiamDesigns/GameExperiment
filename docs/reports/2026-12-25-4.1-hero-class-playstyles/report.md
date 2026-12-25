# 4.1: Both owners' agents can read the hero classes and their 12 playstyles

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 4.1 (class and enemy sheets), the class ideas only. No issue exists for it yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-o85av3` at `56f23a3`. Only this report came after it |
| Result | Works as a guide. The classes themselves have not been played |

## What was done

- **Before:** the classes were only in a private presentation. The repo had nothing about them.
- **After:** `docs/design/hero-classes/` has one page for each class: Warrior, Rogue, Mage and Priest. Each covers the main resource, four actions and three paths, with upgrades, signature moves and looks.
- For each path, the page lists the exact rules used in the number test, so an agent can build it without guessing. Those rules were only in the test's code before.
- The same names and effects are in `actions.csv` and `paths.csv`. The number test, `fight_sim.py`, is included.
- The main `README.md` tells agents to read the guide before class work.

## Evidence

**The guide matches the current presentation.** Every name, cost and effect in the tables was compared with the presentation's text and the class pages. The included number test was run again and compared with the presentation's results.

```
names and effects compared with the deck and the pages: 144 different: 0
number test same as the deck: True
```

![The twelve playstyles and the question each one asks](playstyles.jpg)

![The Rogue's paths, from class to signature move](rogue-tree.jpg)

![Health left for each path against three test enemies, with no parries](paths-test.jpg)
Longer bars mean more health left. A computer picked the best moves, so real players will do worse.

**Repo rules.**

```
Checked 846 files and found 0 problem(s).
```

## Not tested

- Nobody has played any class. The numbers are first guesses.
- Fox Engineer's Wrong Platform is not in the number test.
- yoyoxu07's agent has not used the guide yet.

## Problems and choices

- **Signal Caller has a gap.** The idea says a call out of order breaks the chain, but it isn't decided which spell calls which color. The number test never breaks the chain. It is marked as open on the Mage page.
- **Possibly too strong:** Last Ticket and the Threadpuller. **Possibly too weak:** Marigold Keeper and Stove Keeper lose to three tough enemies if they never parry.
- The guide is a concept, not the build sheet. `docs/design/classes-and-enemies.md` should follow once paths are picked.
- No Chinese names exist yet.
- TiamDesigns asked not to wait for both owners to agree first. They review work together at playtests and design reviews, and can change or revert it.

## Next

Read `docs/design/hero-classes/README.md`. The suggested first set is Steel Driver, Fox Engineer, Soul Conductor and Marigold Keeper. Play their actions on paper, then build one.
