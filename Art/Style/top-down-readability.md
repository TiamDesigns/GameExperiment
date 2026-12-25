# Top-down readability rules

Version 3, 2026-12-24. For every model, texture and concept in the game. Numbers marked * are our own starting values, not published by any studio. The value, color, size and outline numbers were tried in a small Blender scene (see the end). They have not been tried in Unreal.

Changed from version 2: Tiam chose a camera that follows the heroes, so models are now designed for 25 m. After checking the finished train, the deck may be slightly lighter, lanes are about 3 m, and cloth and dummies have their own rule. Detail may be twice as fine, and the tops of the cars must work as one walkway.

## The camera decides everything

Tiam chose on 2026-12-24 that the camera follows the heroes, about 25 m away. The angle (50 degrees down) and field of view (60 degrees) stay as they are in `TrainCameraSettings.csv`. The game itself still uses 55 m until both owners agree on the change. At 1920 x 1080, near the middle of the screen:

| Camera distance | Pixels per meter | 1.8 m hero on screen | Smallest shape that reads (4 px) | Smallest important shape (8 px) |
|---|---|---|---|---|
| **25 m (design for this)** | 67 | about 103 px | 6 cm | 12 cm |
| 55 m (zoomed out) | 30 | about 47 px | 13 cm | 27 cm |
| 20 m | 83 | about 128 px | 5 cm | 10 cm |

- The camera sees tops first. A flat top shows at 77% of its depth, a vertical wall at 64% of its height.
- At 25 m the picture is about 29 m wide, so players see roughly two 16 m cars at once, never the whole train.
- **Design for 25 m, then check at 55 m.** Main shapes, facing and what kind of thing it is must still read when zoomed out. Fine detail may disappear.
- Unreal's camera looks down 50 degrees below the horizon. In Blender, set the camera's X rotation to 40 degrees, horizontal FOV to 60, 25 m from the subject, 1920 x 1080.

## Rules for every model

1. **Top first.** Put the identity of the object on its top and upper third: roof, hat, shoulders, deck, canopy. Undersides and lower walls get the least work.
2. **One big idea per silhouette.** Each object needs one feature that nothing else has, visible in solid black from the game camera.
3. **Exaggerate.** Make important parts 1.3 to 2 times real size*: weapons, heads, hands, chimneys, door frames, roof edges, railings. Thicken anything thin, or remove it.
4. **No detail under 6 cm in the mesh, and nothing important under 12 cm.** Rivets, planks and seams become fewer and larger, or paint. Railing posts at least 10 cm thick*, planks at least 30 cm wide*, large bolts at least 12 cm*. Parts already built to the larger sizes of version 2 are fine.
5. **Big, medium, small at about 70 / 25 / 5 percent of the area***. Leave large calm areas and gather detail in one or two spots.
6. **Chamfer edges widely**, 5 to 15 cm on large props*, so the lit edge is at least 2 px. Paint that edge lighter.
7. **Show which way it faces** from above, on characters, vehicles, turrets and buildings with doors.

## Value and color layers

The order of attention is ground, then structures and props, then characters, then effects, then interface. Value is L*, 0 black to 100 white. All ranges here are ours*.

| Layer | Value | Saturation | Contrast inside the object |
|---|---|---|---|
| Train deck | 35 to 52 in sunlight | up to 15% | very low |
| Ground | 35 to 62 | up to 35% | very low |
| Walls, rocks, trees | 25 to 65 | up to 40% | low, highest at the top |
| Roofs, trim | 35 to 65 | up to 55% | low |
| Cloth, canvas, banners | 40 to 75 | up to 40%, small banners may be brighter | low |
| Heroes, enemies | 15 to 90 | 45 to 80% | high, on the upper body |
| Things to use (fuel hatch, stations) | accent at 70 or more | 60% or more | one accent each |

- Keep at least 25 points of value between a character's brightest upper-body areas and the floor it stands on.
- **Hue alone isn't enough.** In the test a red cape stood out in color but vanished in gray against the deck. Large areas such as capes need a value lighter or darker than the floor too.
- Heroes carry one strong color at 60% saturation or more, next to calm light or dark areas.
- Paint a **vertical gradient** on everything: lightest at the top, darkest and calmest at the base.
- Keep pure black and pure white for outlines and effects.
- Never use a hero, enemy or effect color as a large area in the environment.
- Never rely on red against green alone.
- **Glow means "you can use this".** Bright glow belongs to usable things. Glow on decoration stays small and dim.
- Nothing that isn't a character may look like one: training dummies and armor stands need to be duller, darker and clearly not standing like a person.

## Outlines

- Target on screen*: heroes and enemies 3 px. Structures and props the same or thinner, never thicker (2 px worked in the test). Inner creases about 1.5 px. Ground none.
- In Blender previews use an inverted hull with smooth normals. At 25 m, 3 px is 4.5 cm and 2 px is 3 cm.
- Keep the outline out of the exported mesh. In Unreal it should be drawn at a fixed screen width, because a hull has a fixed world size and thins out with distance.
- Use the shared plum ink `#1a1220` that the train and environment models agreed on, not pure black.
- Closed, clean meshes only: holes and stray inner faces break outlines.
- Join outlined parts that touch or cross, such as deck trim corners. As separate meshes they left black squares in the test.

## Arcane-style texture, seen from above

- Paint the light into the color map: broad visible strokes that follow the form, warm light, cool shadow, brighter worked edges.
- Strokes at least 6 cm wide*, most of them 15 cm or more. Finer strokes turn into flicker.
- No photo textures, noise or fine grunge. Normal maps are low priority.
- Roughness stays mostly high and even, so highlights are the painted ones.

## By subject

- **Train:** the deck is the arena, so it is ground: calm, mid value, large plates. Mark its edge with a clear light or dark trim. Put identity on the prow, chimneys and hatch rims. Make the fuel hatch the brightest warm spot on car 1. Give each station a different top shape and one accent color. Railings on the camera side must not hide heroes: keep them under 1 m* and open.
- **Walking along the train:** heroes must be able to move across the tops of all the cars. Give every car the same deck height, no railing across its ends, and a gangway over each gap about 3 m wide* with a clear edge color. Leave a lane about 3 m wide* past every station and hatch.
- **Tall things on the deck** hide the floor behind them for about 0.84 times their height. A 3 m station hides 2.5 m, which is a whole hero, so keep stations low, put them at the far edge, or let them fade when a hero is behind.
- **Mark the car you are on:** the whole train is never in view, so each car needs a different deck marking or station color visible at any point along it.
- **Buildings:** roofs carry the culture and the purpose. Oversized ridge, eaves and chimney, one roof color per building type, few large tiles. The train station and shops need roofs nobody else has. Sacred train symbols such as wheels, spikes and smokestacks go on the roof or ridge, one large one per building, not many small ones on the walls. Doors face the camera or have an awning that shows from above.
- **Roofs over walkable space** hide heroes from this camera. In the game they need to fade when a hero is underneath, so keep each roof a separate part from its walls and floor.
- **Paving and loose bits:** keep cracks close in value to the stones, and scatter few small objects, because they look like things to pick up.
- **Trees and shrubs:** a few large leaf clumps, lighter on top, with a shape that differs from above. No single leaves. Tall crowns must not hide the play area.
- **Rocks:** large flat planes with a light top and dark sides. Things that block movement are taller and higher in contrast than decoration.
- **Characters:** identity in head, shoulders, back and weapon. Lightest and most detailed on the upper body, dark calm legs.

## Check before calling a model done

1. Render from the game camera at 1920 x 1080 and look at it at full size, without zooming in.
2. Fill it solid black: can you name it and its direction?
3. Turn it gray: does the top stand out from the ground, and would a hero stand out from it?
4. Blur by 4 px: does the main shape survive?
5. Put it beside its neighbors: can you tell each one apart in half a second?

## Idea, not decided

Local co-op might switch to split screen when the heroes get far apart. Side by side, each half would show only about 14 m of width at 25 m, so nothing vital should depend on a wide view.

## What was tested

The same small scene was rendered twice at 1920 x 1080 from the game camera, once plain and once with these rules. Three heroes were measured in each, at 55 m. With the rules, at 25 m the same heroes were 104 to 177 px tall with a value gap of 29 to 47.

| | Plain | With the rules |
|---|---|---|
| Hero size on screen | 21 to 36 px wide, 40 to 45 px tall | 51 to 79 px wide, 51 to 87 px tall |
| Value gap, bright upper body to floor | 16 to 23 | 29 to 47 |
| Deck busyness (spread of value) | 4.9 | 0.3 |

Script and measuring tool: `readability_test.py` and `measure.py`. Picture: `readability-before-after.jpg`. The scene uses simple stand-in shapes, and hand-painted strokes weren't tested.

## Where the rules come from

- **Silhouette first, one defining feature, facing readable from the shape:** Riot, [Clarity in League](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/) (2021).
- **Layers in the order background, characters, effects, interface; map as a canvas; simple shapes and values; no crunchy realistic textures:** Riot, [Defining the Rift's Visual Style](http://wiki.polycount.com/w/images/8/8d/LOLDefiningtheRiftsVisualStyle.pdf). Riot's limits are only in graphs we couldn't read, so our numbers are not Riot's.
- **Draw attention to heads and weapons:** Riot's texture update, reported by [PC Gamer](https://www.pcgamer.com/league-of-legends-mass-texture-update-brings-new-hotness-to-old-champions/).
- **Lighter, higher contrast upper body and darker feet:** a [student's analysis](https://twizzfizz.wordpress.com/2016/08/26/research-blog-3-hand-painted-textures/) of that update.
- **League outlines come from depth edges on characters, and scenery shadows are painted into textures:** Riot, [A Trip Down the LoL Graphics Pipeline](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline).
- **Effects in proportion to importance:** a [summary of the League VFX guide](https://gdad.wiki/wiki/sources/source-lol-vfx-style-guide).
- **Value gradients, value patterns and areas of rest:** topics of Valve's Dota 2 character guide, named by [Game Developer](https://gamedeveloper.com/design/take-a-gander-at-how-valve-designs-the-look-and-feel-of-i-dota-2-i-heroes). The guide itself wouldn't load.
- **Top-down modeling (thicker seams, most geometry at the head):** a [student thesis](http://www.diva-portal.org/smash/get/diva2:1112907/FULLTEXT02) based on Valve's guide.
- **Exaggerated proportions, bold saturated units:** Blizzard on [StarCraft II](https://www.gamespot.com/articles/blizzard-talks-starcraft-ii-art-design/1100-6171176/).
- **Arcane-style painting with strokes that follow the form and worked edges:** [80 Level cannon breakdown](https://80.lv/articles/creating-a-game-ready-cannon-in-an-arcane-inspired-style).
- **Shell outlines thin with distance, screen outlines don't:** [Kodeco outline tutorial](https://www.kodeco.com/92-unreal-engine-4-toon-outlines-tutorial).
