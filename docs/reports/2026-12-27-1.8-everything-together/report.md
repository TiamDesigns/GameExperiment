# 1.8: One level plays a whole trip with everything made so far, and battles use the hero and monster models

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 1.8 |
| Agent and person | Claude for yoyo |
| Branch and tested commit | `1.8-everything-together` at `4342af6` |
| Result | Works |

## What was done

- A new level joins every feature. You lay track on the map, feed the fire, break ice, stop at places, fight on the third car and walk into the town at the end.
- Battles use the painted heroes and the six monsters instead of block figures.
- The newest work is in the game: the clean town, detailed track, random ice, monsters and 12 zone palettes, plus the track that builds itself, the iron wheel and houses with rooms.
- `Tools/copy_look.py` brings an update of `Art/GodotLook` and `Art/Creatures` into the game in one step.

Main files: `Game/levels/trip/`, `Game/battle/`, `Tools/copy_look.py`. Start with `PlayWholeTrip.bat` or `PlayBattleTest.bat`.

## Evidence

**The trip works from start to town.** Pictures from the game on the test PC: track being built with spikes waiting above it, ice breaking, a climb beside a pond, and survivors at their yurts.

![Track building, ice, a climb and a camp](trip.jpg)

**The hero can walk through the town and into houses.** The roof goes out of sight while the hero is inside. Top left is the whole town, then a street, the inn and the station.

![The town, a street, the inn and the station](town.jpg)

**Battles show the hero and monster models.** Groups with the Dire Wolf, Ghostly Abomination, Sky Wyvern, Sand-Wyrm and Shell-Behemoth.

![Six moments of battles](battle.jpg)

**The zone palettes change land, light and sky.** Three of the 12, on the same land.

![Three zone palettes](zones.jpg)

**Automatic rides.** `ride_whole_trip.gd -- test 7 12 23` lays track and fights with real key presses. All three arrived, and the train stopped exactly at the platform.

| Land | Ride | Fights won | Ice blocks | Places | Steepest climb | Closest fog |
|---|---|---|---|---|---|---|
| 7 | 5:13 | 2 of 2 | 5 | 5 | 1.6% | 228 m |
| 12 | 5:00 | 1 of 1 | 5 | 4 | 2.7% | 228 m |
| 23 | 5:39 | 4 of 4 | 5 | 5 | 1.5% | 141 m |

In this table the fights are won at once to save time. The same lands were also ridden with fights played to the end. The tool drops coal into the fire, because it can't carry coal and play the rest.

In 120 other automatic trips the train reached the exact stop 119 times. In one the fog caught it.

**Tests.** `python Tools/test_game.py`: 80 tests, 0 failed, on the test PC with the tested commit. The battle has its own checks: 216 rules and 18 controls, 0 failed. `python Tools/ci/check_repo.py`: 0 problems.

**Speed**, RX 6700 XT, 1920x1080 full screen, one run without a frame limit, before the last small fixes:

| Part | Average frames a second | Lowest second |
|---|---|---|
| Riding | 258 | 157 |
| Battle | 228 | 181 |
| Arrival at the town | 188 | 135 |
| Standing in the town | 171 | 152 |

## What didn't fit together, and what was done

| Found | Now |
|---|---|
| The game still had the December 25 train look | It uses the newest look, copied by a tool |
| Solid shapes inside the hero models pushed the battle camera away | The battle takes them out |
| The ice only worked for a train going in one direction | It turns with the train |
| 31 of 120 trips reached the platform at an angle | The last stretch is laid straight, 119 of 120 arrive exactly |
| Ponds had square shores, and the town ended in a hard line | Shores are rounder, and the town fades into the land |
| The night sky had a seam behind the camera | The clouds join up |
| The town gate and roofs blocked the view of the hero | They go out of sight while they are in the way |

## Not tested

- Nobody has played it by hand yet, and there was no controller test.
- Frame rate at 1440p.
- Speed after the last changes to the fog and the town's edge.
- The Chinese arrival message was shortened after the tested commit; only the 8 trip tests ran again.
- The pictures come from several builds made the same day. The arrival message that is cut off in the inn picture fits now, checked on the test PC.

## Problems and choices

- The hero models have no skeleton, so they lean and bounce instead of walking or swinging. The monsters only have an idle animation.
- White heroes are hard to see in 9 of the 12 zones.
- The pop-up time on arrival leaves out the fights.
- The names of the zones are only in English when the game is in Chinese.
- From the player's normal view the track being built and the fog are mostly out of the picture. Zooming out shows more.
- The painted hero models are not in the public repo. Without them, block figures stand in.
- The ice was made for a train at 16 m/s and the trip runs at 6 m/s, so a block costs only 2 to 4 percent of the speed.

## Next

Play it with `PlayWholeTrip.bat`, then decide whether this branch becomes a pull request.
