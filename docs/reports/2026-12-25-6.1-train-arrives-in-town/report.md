# 6.1: The train pulls into a planned railway town and drops its ramps at the platform

| | |
|---|---|
| Date | 2026-12-25 |
| Task | 6.1, art style. There is no separate issue for this pass |
| Agent and person | Claude for TiamDesigns |
| Branch and tested commit | `claude/project-thread-8aq4hk` at `b2a4cb9` |
| Result | Works in Godot 4.8 |

## What was done

- The town is laid out again as a real railway town: a station at the head of a main street, a market square, a sacred tower at the far end, homes by the gate and a working side across the tracks.
- The train drives in from outside the gate, brakes to a stop at the platform, slides its doors open and drops its ramps. Wheels turn with the distance covered.
- A 36-second film with seven shots was recorded with Godot's own movie recorder.
- The blue light under the train is now thin threads, ribbons and drifting sparks. They sweep back at speed and rise when the train stands still. Both night scenes use it.

Files: `Art/GodotLook/train_look/scenes/town_arrival.tscn`, `arrival.gd`, `tools/build_town.gd`, `shaders/nt_wisp.gdshader` and `shaders/nt_aura.gdshader`.

## Why things stand where they do

![Plan of the town from above, with numbers](plan.jpg)

The train travels from left to right. Numbers match the table.

| No. | Place | Why it is there | Based on |
|---|---|---|---|
| All | Town on one side of the line | The "T-town" plan: the railway is the top bar and the main street is the stem. It suits this game because a 92 m train standing in the station would cut any street that crossed the line. | [1], [2] |
| 1 | Station | It closes the head of the main street, beside the hero camp carriage. Its platform is as high as the train's deck, so heroes can walk across. | [2] |
| 2 | Rail torii | Marks where the station yard ends and the sacred street begins. | [3] |
| 3 | Main street | Shops and inns line both sides of the way from the station to the tower, like a Japanese temple town. Buildings stand narrow end to the street, like medieval plots. | [2], [3], [4] |
| 4 | Market square | The street opens where traders and worshipers meet. It is about 24 m across with buildings 9 to 12 m tall, close to the advice that walls stand about half as high as a square is wide. | [4], [5] |
| 5 | Sacred tower | The tallest building ends the view down the street. It can be seen from the train, so it guides players through town. | [3], [4], [6] |
| 6 | Inn | The first door after the station yard, because travelers need it first. | [3] |
| 7, 8 | Homes and well | On a side lane away from the engine and the forge. The well is shared and in the middle of them. The last carriages open towards this lane, so residents board there. | My reasoning |
| 9 | Traders' yurts | Just inside the gate, where people arrive with goods and need no fixed plot. | My reasoning, with [4] on gates |
| 10 | Gate, wall and watchtower | Gates gather all traffic at one point. They face the way the train came from, because the fog takes the last carriage first, so danger comes from behind. | [4], the fog rule in `AGENTS.md` |
| 11 | Coal hopper | Its chute lines up with the engine's fuel hole when the train stops. | [1], train model |
| 12 | Water tower | Near the end of the platform, where steam trains filled up during a stop, and beside the boiler carriage. | [7] |
| 13 | Forge and pipeworks | Across the line from homes, since towns pushed smoky, fire-prone trades out. They also need coal straight from the hopper and the seam beside them. | [1], [4], [8] |
| 14 | Boiler-hearth house | Lodging for the engine crew, next to their work. | My reasoning |
| 15 | Windmill | In open ground at the edge, where buildings don't block the wind. | My reasoning |
| 16, 17 | Wheel arch, old line and first engine | The shrine ground from the concept art, kept ahead of the engine. The old track runs through the arch to the first engine, so it reads as older than the town. | Concept art, world lore |
| 18 | Crossing | In front of the engine's stopping point, so carts can cross while the train stands. | My reasoning |
| 19, 20 | Fountain and stalls | At the sides, so the middle and the view to the tower stay open. | [9] |

The plan also uses Kevin Lynch's five parts of a readable city [6]: paths (paved street, dirt lanes), edges (railway, wall), districts (market, homes, works, shrine ground), nodes (station yard, square) and landmarks (tower, gate, station roof).

Sources: [1] [The Iron Horse: town shapes](https://www.let.rug.nl/usa/essays/1801-1900/the-iron-horse/towns-shapes.php). [2] [Encyclopedia of the Great Plains](https://plainshumanities.unl.edu/encyclopedia/doc/egp.ct.050.html). [3] [JAANUS: monzenmachi](https://projects.mcah.columbia.edu/jaanus/node/2337). [4] [Medieval towns](https://www.thehistoryofart.org/architecture/urban-planning/medieval-towns/). [5] [Livable Cities: square proportions](https://livablecities.org/2017/08/16/blog-designing-successful-neighborhood-squares-part-6-surrounding-building-heightsproportions/). [6] [The Image of the City](https://en.wikipedia.org/wiki/The_Image_of_the_City) and [its use in game worlds](https://gamedeveloper.com/design/realism-and-legibility-in-open-world-level-design). [7] [Water crane](https://en.wikipedia.org/wiki/Water_crane). [8] [Inside a medieval city](https://popular-archaeology.com/article/inside-a-medieval-city-public-health-housing-and-everyday-regulations/). [9] [Camillo Sitte on plazas](https://www.theamericanconservative.com/urbs/meet-the-austrian-who-invented-placemaking/).

## Evidence

**The town went from a backdrop to a place.** Left: the first night town, where buildings were placed to match one picture. Right: the new town at the end of the film.

![Town before and after](town-before-after.jpg)

**The train arrives and stops.** Seven shots from the film, recorded in Godot on an RX 9070 XT at 1920x1080 and 30 FPS.

![Frames from the film](film.jpg)

**The blue light is thinner and more ghostly.** Same scene and camera, before (left) and after (right). Look along the bottom edge of the hull.

![Blue light before and after](aura-before-after.jpg)

**Nothing overlaps or blocks the train.** `build_town.gd` measures every footprint and compares the train's outline with everything beside the line, height by height:

```
Beside the train: Rail_TownGate, smallest gap 3.72 m, at a height of 1.0 m
Beside the train: Rail_CoalHopper, smallest gap 0.44 m, at a height of 4.0 m
Checked 309 lots, 0 problems.
```

**It runs fast on a strong card.** Commit `0febf98`, RX 9070 XT, 1920x1061 window, vsync off, over the 36 seconds: 226 FPS on average, 176 in the slowest second. Only the ground shape and plant positions changed after that.

**The film plays through cleanly.** 1,081 frames, no black or frozen stretches found, and stills from every shot looked right. The recording logged no errors. The first import after an update logged `Condition "f.is_null()" is true` 8 times and the second import none, so import twice.

## Not tested

- Speed on an RX 6700 XT.
- Walking through the town. There is no collision, and there are no people in it yet.
- Sound. The film is silent.
- The train on a curve. The line through town is straight.

## Problems and choices

- The gate model was made for an older, lower train. The new chimney would have hit the arch, so the gate stands at 1.35 times its size.
- Both ramps now tip down further, because they used to end 60 cm above the ground.
- The ramp beside the platform stays up, because the platform is in its way. There is no gate in the deck's fence there yet, so heroes can't really step across.
- The coal chute ends over the deck's edge, about 6 m from the fuel hole, so heroes would carry the coal the rest of the way.
- Buildings are at full size here. The first night town had them at about 65% to match the picture.
- The first recording showed trees hanging past the edge of the ground. That is fixed, and the town builder now checks for it.
- The older `FX_Spirit*` effects are no longer used, but their files are still there.

## Next

Open `Art/GodotLook` in Godot 4.8, press F5 and then 3. Space plays the arrival again, and the right mouse button lets you fly around.
