# 7.1: You can start a run from an intro screen and choose heroes in a hangar inside the great wall

| | |
|---|---|
| Date | 2026-12-28 |
| Task | 7.1 |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-jh7y9k` at `c6edba6` |
| Result | Works, with stand-in heroes |

## What was done

- Before, there was no intro: a level started at once, with no choices. Now a title shows the great wall holding back the black fog, with the train's hangar glowing at its foot.
- The player picks one of three difficulties, solo or co-op, and English or Chinese.
- **Begin** flies over the top of the wall, down its face and in through the opening, without a cut.
- The four heroes stand around a fire in the hangar, with the train behind them. Calling one forward shows their strength, weakness and resource. In co-op, player 2 can't take the hero of player 1.
- **Depart** sends the chosen heroes towards the train, and it rolls out through the opening. Then the next level loads. Back undoes one step at a time, and from the heroes it flies out and up to the title.

The first version put the heroes in a shed in front of the wall. The owner asked for the hangar inside the wall, so the shed is gone.

Main files: `Game/intro/intro.tscn`, `nt_intro.gd` (the flow), `nt_hero_pick.gd` (the rules), `nt_intro_place.gd` (the wall and hangar), `intro_settings.json` and `text/intro_text.csv`. Nothing outside `Game/intro/` changed, apart from the new `PlayIntro.bat`.

## Evidence

Pictures come from the running game in a 1920x1080 window, taken by `Game/intro/tools/film_intro.gd`.

**The title and its choices.** The small light at the foot of the wall is the train in its hangar.

![Title with difficulty and players](title.jpg)

**One flight from the title to the heroes.** Over the beacons, down to the opening, in through it, and to the fire on the left.

![Four moments of the flight](flight.jpg)

**The heroes wait inside the wall.** The opening and the night are on the right, the train on the left.

![Four heroes around the fire](heroes.jpg)

**The change from the shed to the hangar.** Left: the first version, in front of the wall. Right: now.

![Shed on the left, hangar on the right](shed-to-hangar.jpg)

**One hero called forward, the second player's turn, and Chinese.**

![Warrior called forward](warrior.jpg)

![Player 1 has the Priest and player 2 is choosing](second-player.jpg)

![The Rogue in Chinese](chinese.jpg)

**Departure.** Ready, then 4.5 and 6.1 seconds after Depart. Chosen heroes turn away, and the engine reaches the opening.

![Train leaving in three pictures](departure.jpg)

**Rules and flow.** `python Tools/test_game.py` runs these tests. I ran each test file as its own process, five at a time:

```
RESULT 9 tests, 0 failed    (test_intro)
whole suite: 73 tests, 0 failed
```

The intro tests cover solo and co-op picks, Back, settings, both languages for every key, the whole flow, and simulated controller buttons.

**The next scene really loads.** A separate run of the real scene, without a window:

```
NOW IN: res://track_laying/track_laying_test.tscn with ["warrior"] long
```

**Speed.** `Game/intro/tools/measure_intro.gd`, 5 seconds at each place, no frame limit, RX 9070 XT. The title bar made the picture 1920x1061. Loading the scene took 492 ms. This was measured just before the three difficulty lines got their final wording; nothing else changed after it.

| Place | Frames per second | Slowest 1% of frames |
|---|---|---|
| Title | 440 | 3.6 ms |
| Top of the wall | 493 | 3.4 ms |
| At the opening | 425 | 4.1 ms |
| Heroes | 425 | 3.6 ms |

## Not tested

- The RX 6700 XT that the game must run well on. All numbers are from a faster card.
- A real controller. The tests only simulate its buttons.
- The painted heroes. They aren't on this PC, so all four heroes in the pictures are stand-ins. I checked the swap with a crate named like a hero model, and it was picked up.
- The Chinese text needs a check by a fluent reader.
- Sound. There is none yet.

## Problems and choices

- **Difficulty changes nothing yet.** The choice and its numbers are kept in `NTRunChoice` and `intro_settings.json`, but no level reads them. The screen therefore doesn't promise any effect.
- **The next level** is `levels/trip/whole_trip.tscn` once it exists. Until then it is the track laying test, which doesn't use the chosen heroes either.
- **Co-op takes turns** on one screen, with the same mouse, keyboard or controller.
- **I chose** the names Mild, Long and Endless Night, the tagline, and the heading "Someone has to go".
- The intro isn't the main scene, so the game still starts as before.
- The two buttresses beside the opening were left out, because they hid the night from inside.

## Next

Double-click `PlayIntro.bat`. Then let the levels read `NTRunChoice.current`, and put the painted heroes in `Game/testing_area/heroes/`.
