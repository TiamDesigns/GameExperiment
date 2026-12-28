# Creatures

Six monsters with a skeleton and a looping idle animation, ready for Godot 4.8. Nothing in `Game/` uses them yet. How strong each one is and where it lives is not decided, except that the dire wolf is a wild enemy, stronger than a wolf and weaker than the average creature in the black fog.

![All six beside a blue 1.8 m hero stand-in](lineup.jpg)

| Creature | File in its `Godot/` folder | Height | Triangles | Bones | Animations |
|---|---|---|---|---|---|
| [Humanoid dire wolf](DireWolf/README.md) | `SK_DireWolf.glb` | 2.0 m | 4,542 | 53 | `Idle`, 6 s |
| [Ghostly abomination](Abomination/README.md) | `SK_Abomination.glb` | 1.9 m | 6,438 | 86 | `Idle`, 6 s |
| [Serpentine sand-wyrm](SandWyrm/README.md) | `SK_SandWyrm.glb` | 2.4 m | 4,814 | 52 | `Idle`, 8 s |
| [Crustacean shell-behemoth](ShellBehemoth/README.md) | `SK_ShellBehemoth.glb` | 2.4 m | 5,082 | 36 | `Idle`, 6 s |
| [Bramble strider](BrambleStrider/README.md) | `SK_BrambleStrider.glb` | 3.0 m | 6,327 | 50 | `Idle` and `IdleStalk`, 6 s |
| [Sky-crested wyvern](SkyWyvern/README.md) | `SK_SkyWyvern.glb` | 3.0 m | 5,142 | 46 | `Idle`, 8 s |

## Use one

1. Get the files: `git lfs pull --include="Art/Creatures/**"`.
2. Copy the creature's `Godot/` folder into the game project. The textures are inside the `.glb`.
3. Play the animation: `$AnimationPlayer.play("Idle")`. Looping is already on.

For the ghostly abomination, use `SK_Abomination_Haze.tscn`. It adds the smoke and plays the idle by itself. Keep its three files in one folder.

All of them face +Z, with the ground at 0. 1 unit is 1 m. Each creature's README lists its poses, bones and textures.

## Known limits

- They only have an idle. There is no walk, attack, hit or death animation. The attack poses in the `.blend` files are single poses.
- They have no collision shapes and no levels of detail of their own.
- Sizes of the sand-wyrm, shell-behemoth, bramble strider and sky wyvern are guesses.
- Frame rate on a real graphics card is not measured.

## Rebuild a model

You can edit the `.blend` directly in Blender 5.2. The scripts in each `build/` folder rebuild it from measurements instead. They need Python 3.13 with `bpy` 5.2, `pillow`, `numpy` and `scipy`.

The scripts also need the reference picture as `ref/sheet.jpg`. It is not in the repo, because raw AI images stay out (`AGENTS.md` section 6). TiamDesigns has it. Before you start, make the folders `rev/`, `out/Godot`, `out/Textures`, `out/renders` and `out/pictures` inside the creature's folder, and don't commit them.
