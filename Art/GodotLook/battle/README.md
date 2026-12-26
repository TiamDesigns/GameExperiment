# Battle scenes

A playable turn-based battle with a low camera behind the hero, in the style of Clair Obscur: Expedition 33. The fighters are plain stand-ins until the real heroes and enemies are ready. Made for Godot 4.8, inside the look test project.

**Play it:** open `Art/GodotLook` in Godot, open one of the levels in `battle/scenes/` and press F6.

| Level | Where |
|---|---|
| `battle_deck_day` | On the train's deck, in the desert |
| `battle_deck_night` | On the train's deck, in the night town |
| `battle_sand_day` | On the sand beside the train |

| Key | Gamepad | What it does |
|---|---|---|
| W S or arrows, F or click | D-pad, A | Choose an action or target, confirm |
| Esc | B | Back to the menu |
| E | RB | Parry: hard to time, and parrying every hit strikes back |
| Q | B | Dodge: easier |
| Tab | | Test options: party size, enemies, arena, still camera, shake, timing ring, language |

The ring closes on the hero as the hit arrives. Press parry when it turns gold.

## Put in a real hero or enemy

In `data/BattleRules.json`, set `figure` to the path of the character's scene, and `height` and `width` in metres. The feet are at 0 and the character faces -Z. If the scene has an AnimationPlayer, these clips are used when they exist: `idle`, `run`, `windup`, `strike`, `cast`, `hurt`, `dodge`, `parry`, `down`, `cheer`. `windup` is sped up or slowed down so that it ends exactly when the hit lands.

## Change it

- **Camera:** every shot is one line in `data/BattleCamera.json`: distance, side, height, zoom and how fast it gets there.
- **Rules:** health, damage, costs, attack timing and the parry window are in `data/BattleRules.json`.
- **Text:** `text/BattleText.csv`, in English and Chinese.
- **New arena:** add a Node3D with `battle.gd` to any level, on the floor, with -Z pointing from the heroes to the enemies. Leave about 10 m by 10 m free. Scenery needs collision shapes, so that the camera can keep clear of it.
- **Outlines:** the battle uses the level's own `InkLines`, so it always matches the rest of the game.
- **Move to the game project:** copy `battle` together with `train_look`, and keep both names.

## Test it

```
godot --headless -s battle/tests/test_rules.gd
godot --headless --fixed-fps 30 -s battle/tests/test_controls.gd
godot --headless --fixed-fps 15 -s battle/tools/play_battle.gd -- test
```

The last one plays 36 fights by pressing keys and measures what the camera shows. The same tool takes pictures and records films. Its first lines say how.
