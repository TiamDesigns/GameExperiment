# Look and style for models

This is TiamDesigns's art direction from 2026-12-24, plus the rules worked out from it. It is a starting point for the shared art style guide (task 6.1, `docs/design/art-style.md`), not that guide. Both owners review it at playtests, and anything here can change.

![The look](../Environment/pictures/wide.jpg)

## What TiamDesigns asked for

- Clear silhouettes, with strong outlines around characters, objects, creatures and buildings.
- Cel shading, or painted textures like the series Arcane.
- Clean, quality meshes, using retopology tools.
- The game is seen from above in third person, so every model must read from that camera, as in League of Legends.
- The camera follows the heroes from about 25 m. The game itself still uses 55 m. Compare both at a playtest.
- The world mixes high fantasy from eastern, western and European traditions.
- Tracks, tickets, train wheels, track spikes and smokestacks are sacred to the people of this world, so buildings carry them. Nature can hint at the same thing, as if warped by the railway.
- The train is very wide, with a flat deck on top where heroes walk and fight, a hole that drops fuel into the first car, and stations for upgrades.

## How it is done

| Part | Value | Where |
|---|---|---|
| Outline color | `#1a1220`, a very dark plum, never pure black | `LINE_RGB` in `nt_look.py` |
| Outline width at 1080p | 2 px for scenery, 3 px for heroes and enemies | `SILHOUETTE_PX` |
| Light | Three hard bands, warm light, violet-blue shadow | `BANDS`, `SUN_RGB`, `SHADOW_SKY` |
| Color | Each material has a dark, middle and light color | `PAINTS` |
| Scenery saturation | Held back to 74%, so heroes stand out | `SATURATION` |
| Glow | Bright cyan means a player can use it. Decoration is dim | `GLOWS` |
| Sacred signs | Wheel, spike, ticket, track, smokestack, lantern, flame | `assets_faith.py` |

`nt_look.py` and `assets_faith.py` are in [`../Environment/source/`](../Environment/source/).

The paint is inside each model's `_D` texture. **The outline and light bands are not in the models.** Blender adds them to the pictures, so Unreal needs its own material for them, and nobody has made it yet.

## Read before making a model

[top-down-readability.md](top-down-readability.md) has the size, brightness, color and outline rules, with a five-step check at the end.

![The same scene without and with the rules](readability-before-after.jpg)
