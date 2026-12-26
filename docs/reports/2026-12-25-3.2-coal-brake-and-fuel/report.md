# 3.2: Players fetch fuel by hand, stop the train, and need enough coal to climb hills

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 3.2 |
| Agent and person | Claude for yoyoxu07 |
| Branch and tested commit | Not committed yet. The Godot project isn't in git, so this ran from the `Game` folder on the PC |
| Result | Works, on TiamDesigns's train and two sets of tracks |

## What was done

- **New train:** coal now goes in the hole in the first car's deck, from any side of it. The brake lever and the oil funnel stand behind the hole.
- **Hills:** more coal climbs steeper slopes, and a blue fire climbs steepest. Without enough push the train slows down, stops and rolls back.
- **Brake on a hill:** it slows the slide, and the train still slides a bit before it stops. Then the brake holds it, so players can add coal there.
- **Stopping:** the lever also stops the train on level track. A stopped train takes coal, and one coal then lasts 80 seconds instead of 10.
- **Fuel by hand:** coal comes from boxes and mining carts, and oil pods from a plant. One pod turns the fire blue for 20 seconds.
- **Slower pacing:** speeding up, rolling to a stop and burning coal all take about three times as long as in the first version.

Everything is in `Game/coal`. The levels are `test_coal.tscn` and `test_hill.tscn` in `Game/coal/levels`, and the numbers are in `Game/coal/coal_settings.tres`.

| | First version | Now |
|---|---|---|
| Standing still to top speed | 5 s | 15 s |
| Rolling to a stop without coal | 8 s | 25 s |
| One coal, normal fire | 3 s | 10 s |
| One coal, blue fire | 6 s | 25 s |
| One coal, stopped | 3 s | 80 s |
| Brake to a stop on level track | not possible | 6 s |

| Fire | Steepest slope it climbs |
|---|---|
| 1 coal | 6.5% |
| 4 coals | 10% |
| 8 coals | 15% |
| 8 coals, blue fire | 25% |

## Evidence

**The train rolls back when it runs out of coal on a hill, and gets over with more.** This is the recorded run on a 10% slope. It ran out of coal at 47 seconds and began to roll back at 53 seconds. After the brake was pulled it slid for 4 more seconds. With 8 coals it then climbed the same hill at top speed.

![Speed, coal and height during the hill run](hill-run.png)

![The train rolling back on the hill](rolling-back.jpg)

The same hill from the side, with the brake holding the train:

![The train standing on the hill, seen from the side](on-the-hill.jpg)

**The brake saves coal on level track.** Coal lies in the hole, and the fire only glows.

![The stopped train with the brake on](stopped.jpg)

![Speed and coal during the level run](played-run.png)

**Oil turns the fire blue.**

![Blue fire in the hole in the deck](blue-fire.jpg)

**Fuel is fetched by hand.** Orange discs mark coal and blue discs mark oil.

![A hero picking an oil pod beside a mining cart](collecting-fuel.jpg)

**The pace is slower.** Both lines come from the game's own rules, with 8 coals added at once on level track. This graph was made before the hills were added, and the automatic test still measures the same 173 seconds.

![Speed and coal over time, before and now](pacing.png)

**Automatic tests.** Run on an RX 6700 XT with Godot 4.8:

```
python Tools/test_game.py
RESULT 47 tests, 0 failed
```

Fourteen of these are for coal, fuel and hills, and two of them play a whole level by themselves. They also measured:

- 2 coals climb 49 m of a 10% slope in 20 seconds, and 7 coals climb 80 m.
- Without coal, the train climbs 12 m on its momentum alone. With momentum saved from a blue fire it climbs 48 m.
- Braking while rolling back at 2.7 m/s on a 10% slope takes 8 seconds and 11 m.

The pictures come from separate runs that used real key presses, and both levels were finished that way.

## Not tested

- No person has played this version, so nobody has judged how the hill or the pace feels.
- A controller. Only the keyboard was tried.
- Two players.
- Hills steeper than 10%, or hills in a bend.
- Speed on a slower PC.
- The Chinese text. It shows correctly, but no Chinese reader has checked it.

## Problems and choices

These were chosen without asking, and are easy to change:

- More coal climbs steeper slopes. On level track, any amount of coal still reaches top speed.
- The brake always stops the slide in the end. It has half its strength on steep slopes.
- The train rolls at most 1.5 times its top speed downhill or backwards.
- Rolling back or stopping throws away the momentum saved from the blue fire.
- On slopes up to about 3%, a train without coal stands still.
- Oil needs a lit fire. A hero carries 2 pods at most.

Two things to know:

- A hill is hard to see from the high camera, so for now the panel shows the slope and what the fire can climb.
- The train model has burning coal painted in the hole and behind the windows at the front. A dark tray now covers the painted coal in the hole. The windows still glow without a fire.

The fire, lever, funnel and fuel places are plain shapes until there are models for them.

## Next

Play both levels and tune the numbers. Double-click `PlayCoalTest.bat` or `PlayHillTest.bat` in the project folder.
