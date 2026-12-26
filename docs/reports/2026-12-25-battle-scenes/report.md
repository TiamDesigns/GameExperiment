# Battle scenes: a playable turn-based fight with a low camera behind the hero

| | |
|---|---|
| Date | 2026-12-25 |
| Task | No task number yet |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-as0khc` at `fd2344f` |
| Result | Works, with stand-in fighters |

## What was done

- **Before:** the Godot project had the train and town, but no battle and only the high walking camera.
- **After:** a fight starts from the high camera, drops down behind the acting hero, and changes shot for each moment: choosing, aiming, striking, casting, defending and winning. The model is the battle view of Clair Obscur: Expedition 33.
- On your turn you choose an action and a target. On an enemy's turn you dodge or parry in real time. Parrying every hit of an attack strikes back.
- It runs in three places: on the train's deck by day, on the deck in the night town, and on the sand beside the train. It works with one to four heroes and three groups of enemies.
- Fighters are plain game pieces. A real character replaces one by putting its path in a data file.

Main files are in `Art/GodotLook/battle/`: `battle.gd` (turns and input), `battle_camera.gd` and `data/BattleCamera.json` (shots), `battle_rules.gd` and `data/BattleRules.json` (rules and numbers). Its README lists the keys.

## Evidence

**A whole fight.** Frames from the film, in order. The victory shot was recorded in a second run, after a fallen enemy blocked it in the first. Top left is the high camera that the fight starts from.

![A whole fight](fight.jpg)

**The other two places.** Left, choosing an action. Right, an enemy attacks and the ring closes.

![Night town and desert](places.jpg)

These pictures use the thin outlines from pull request 11, which was not merged yet when they were made. Without it the battle runs the same, with the old thicker lines.

**What the camera shows.** A script played 36 fights by pressing keys: three places, one to four heroes, three enemy groups. All 36 ended in a win with no script errors. Share of frames where at least half of the fighter shows, or a third for "all enemies", lowest of the deck and the sand:

| Moment | Acting or attacked hero | Its target or attacker | All enemies |
|---|---|---|---|
| Choosing an action | 92% | - | 92% |
| Aiming at one enemy | Off screen on purpose | 100% | 70% |
| Aiming at all enemies | 92% | - | 100% |
| An enemy attacks one hero | 99% | 98% | 82% |
| An enemy attacks everyone | - | 100% | 100% |
| Hero strikes up close | 67% | 94% | 68% |

The strike number includes the hero running back out of the picture afterwards. The first version of the camera passed through fighters. It now keeps out of them, stays inside the train's railings except in 2% of strike frames, and the menu never covered an enemy's chest.

**Tests**

```
godot --headless -s battle/tests/test_rules.gd                          178 checks, 0 failed
godot --headless --fixed-fps 30 -s battle/tests/test_controls.gd        18 checks, 0 failed
```

A fresh download of the commit before the last fix (`7bae4ca`) imported in Godot 4.8 on Linux and passed the same tests.

## Not tested

- Frame rate, and playing by hand on a real graphics card. Everything here ran on Linux without one.
- Whether the parry and dodge timing feels right. The windows, 0.22 and 0.42 seconds, are guesses.
- How the sounds sound. They are made by a script and nobody has listened to them.
- A real gamepad (its buttons were simulated), an exported game, and a finished character with animations.
- The Chinese text. A fluent reader should check it.

## Problems and choices

- The low camera is used only in battles. The high camera stays for walking around. TiamDesigns hasn't confirmed this.
- Heroes and actions use the numbers in `docs/design/hero-classes`. The enemies' attacks, the timing and the strike back after a perfect parry are new guesses. The 12 paths are not in yet.
- One player controls every hero. Two players would share this camera, so battles need no split screen.
- A still camera and no-shake option are in the test options, because moving battle cameras make some people sick.
- Expedition 33 also has timed button presses on your own attacks, jumping and free aim. They are left out.
- The train stands still during the fight.

## Next

Open `Art/GodotLook` in Godot 4.8, open `battle/scenes/battle_deck_day.tscn` and press F6. Tab shows the test options. The next step is to put in the first real hero and enemy.

Sources for the camera and rules: [developer interview, Unreal Engine](https://www.unrealengine.com/en-US/developer-interviews/inside-the-development-journey-of-clair-obscur-expedition-33), [combat breakdown, Xbox Wire](https://news.xbox.com/en-us/2024/08/28/clair-obscur-expedition-33-combat-breakdown-preview/), [dodge and parry guide, Automaton](https://automaton-media.com/en/tips/clair-obscur-expedition-33-how-to-get-the-hang-of-dodges-parries-jumps-and-gradient-counters/), [accessibility review, Can I Play That?](https://caniplaythat.com/2025/12/04/clair-obscur-expedition-33-accessibility-review/).
