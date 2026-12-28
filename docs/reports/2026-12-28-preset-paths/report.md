# Preset paths: the player picks the train's path on a map in patchy mist

| | |
|---|---|
| Date | 2026-12-28 |
| Task | No task number yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-nylsey` at `9210c5f` |
| Result | Works, but nobody has played it by hand yet |

## What was done

- The map shows preset paths to the next town. At each junction the player picks one of up to three. Nobody lays track any more.
- What waits beside a path decides the trip: monsters, coal, food, parts, treasure, a lookout, or one of nine mystery events with choices.
- The mist is patchy. In clear patches the map shows what is there. Under mist it shows a question mark, and some places stay a mystery until the train gets there.
- Coal, food, parts and gold have to last. A hero carries coal from the bunker to the fire. Without food, or with damage and no parts, the train drops to 70% speed.
- The black fog follows at 4.7 m/s. A well-fed train does 6 m/s, but every battle lets the fog gain 40 m.

Main files: `Game/levels/routes/`. Numbers are in `route_settings.tres`, events in `RouteEvents.json`. Start with `PlayRouteTest.bat`. The only change to existing code is `_make_run()` in `nt_whole_trip.gd`, so a level can bring its own rules.

## Evidence

**Before and after.** Left: the whole trip as it was, where the player lays track from rail on board. Right: the new test, where the player picks a path. Both on land 7.

![Laying track before, picking a path now](before-after.jpg)

**The map shows some places and hides others.** Clear patches show monsters, treasure and supplies. The cards say what is known about each path.

![The map with three paths to pick from](map.jpg)

**A trip works from the first pick to the town.** Riding with the coal bunker beside the map table, a mystery event, the fight it leads to, the battle, a coal pickup, and the town.

![Six moments of one trip](ride.jpg)

**The Chinese screen works, and the black fog covers the map from the left.**

![The map in Chinese](map-zh.jpg)

**Automatic rides in the real level.** `ride_routes.gd` picks paths, answers events and lets the crew feed the fire. It wins fights at once. All seven lands below arrived.

| Land | 3 | 5 | 7 | 9 | 14 | 18 | 25 |
|---|---|---|---|---|---|---|---|
| Arrived | yes | yes | yes | yes | yes | yes | yes |

They took 4:16 to 5:01, and the closest the fog came was 39 m to 300 m. Lands 7 and 9 also ran in a window for the pictures. After the last three fixes to how things are drawn, only land 7 was ridden again.

**Balance, from 40 simulated lands for each way of playing.** `balance_routes.gd`, without the 3D level.

| Way of playing | Arrived |
|---|---|
| Picks at random | 40 of 40 |
| Always picks the shortest path | 38 of 40 |
| Weighs supplies and danger | 38 of 40 |

So the test is easy now, and careful picking doesn't pay off yet. With a faster fog (5.1 m/s, 30 lands) it was 23, 29 and 30 of 30.

**Speed.** 1920x1080 on an RX 9070 XT with no frame limit: 249 fps riding and 92 fps with the map open.

**Tests.** 91 tests, 0 failed: the 80 that existed and 11 new ones. They ran in four groups side by side (8, 21, 50 and 12) with `tests/run_tests.gd`. `python Tools/ci/check_repo.py`: 0 problems.

## Not tested

- Nobody has played it by hand from start to end, so whether it is fun, clear or too easy is open.
- A battle played to its end inside this level. The battle starts, but the rides win at once.
- A controller, and the target PC with an RX 6700 XT.
- The Chinese text hasn't been checked by a native speaker.

## Problems and choices

- The branch starts from `1.8-everything-together`, which isn't merged yet, because this builds on its level. The rules say to branch from `main`. Merge that pull request first.
- The painted heroes aren't in the repo, so block figures stand in during battles.
- Fixed on the way: the map didn't open again after an event close to a junction, and one ride was lost to the fog because of it.
- Chosen without asking: the four supplies, the nine events, all numbers, that finds are picked up without stopping, and that time slows down while the map is open.
- To decide: how hard the fog should push. `fog_speed` in `route_settings.tres` is the first number to change.

## Next

Run `PlayRouteTest.bat` and play two or three lands. Tab opens the map, 1 to 3 and Space pick a path, E carries coal, K lets the crew do it, T rides faster, N makes a new land. Then tune the fog and supplies from what that shows.
