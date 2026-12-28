# 6.1: Six animated monsters and 12 night palettes are ready to use

| | |
|---|---|
| Date | 2026-12-27 |
| Task | 6.1, no issue for this part |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-cbv5mf`, the commit that adds this report |
| Result | Works in a test project. Nothing in the game uses them yet |

## What was done

- Six monsters with skeletons and looping idle animations: dire wolf, ghostly abomination, sand-wyrm, shell-behemoth, bramble strider and sky wyvern.
- Colors and light for 12 night zones, as one data file.
- A guide for each. Start at `Art/Creatures/README.md` and `Art/Palettes/README.md`.

Before this, the repo had no creature models and no zone colors. Only new folders were added, plus two rows in `Art/README.md`. `Game/` did not change.

## Evidence

**The monsters open, animate and loop.** The files were imported into an empty Godot 4.8 project with no errors or warnings, and a script checked each one:

```
OK  DireWolf        4542 triangles, 53 bones, Idle 6.0 s, looping true, texture true
OK  Abomination     6438 triangles, 86 bones, Idle 6.0 s, looping true, texture true
OK  SandWyrm        4814 triangles, 52 bones, Idle 8.0 s, looping true, texture true
OK  ShellBehemoth   5082 triangles, 36 bones, Idle 6.0 s, looping true, texture true
OK  BrambleStrider  6327 triangles, 50 bones, Idle 6.0 s, IdleStalk 6.0 s, looping true, texture true
OK  SkyWyvern       5142 triangles, 46 bones, Idle 8.0 s, looping true, texture true
bad 0
```

![All six in Godot, playing their idle beside a 1.8 m hero stand-in](creatures-in-godot.jpg)

Look at the size of each one next to the blue stand-in, and the smoke around the second.

**The palette data is complete.** All 12 zones have the same 14 colors and the same light settings.

![The same town in all twelve zones](twelve-night-zones.jpg)

This picture was drawn in Godot 4.8 from the same data on 2026-12-26.

## Not tested

- Frame rate on a real graphics card.
- The monsters inside the game, in a battle or in the painted look.
- Reading the palette file from the game, because nothing does that yet.

## Problems and choices

- The AI reference sheets, and pictures that show them, stayed out of the repo (`AGENTS.md` section 6). The rebuild scripts need them, and the guide says so.
- The idle videos stayed out, because each is over 1 MB.
- The monsters have no walk, attack or death animation and no collision.
- The dire wolf is a wild enemy. Where the other five belong is not decided.

## Next

Choose which zone each monster lives in, then make the walk and attack animations.
