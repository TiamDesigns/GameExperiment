# Night palettes for the zones

Twelve color palettes, one for each zone. TiamDesigns said on 2026-12-26 that all of them may be used, and that the game is always at night. The zone names and which palette goes where are proposals, and nobody has approved the night versions yet.

**Nothing in the game reads this file yet.** It is data for whoever builds the zones.

![The same town in all twelve zones](pictures/twelve-night-zones.jpg)

| Zone | `id` | Where | Night |
|---|---|---|---|
| Amber Dunes | `amber_dunes` | Desert, the first region | Warm night, low amber moon |
| Moonlit Dunes | `moonlit_dunes` | High desert, pale sand | Clear night, high silver moon |
| Storybook Meadow | `storybook_meadow` | Farmland and old western towns | Clear night, full moon |
| Blossom Night | `blossom_dawn` | Spring valley, shrine villages | Soft night, rose haze |
| Jade Terraces | `jade_terraces` | River country, limestone peaks, bamboo | Misty night |
| Maple Pilgrimage | `maple_pilgrimage` | Autumn mountains, monasteries | Lantern festival night |
| Pale Salt Coast | `pale_salt_coast` | Salt flats and white fishing towns | Hazy night, white moon |
| Frostline | `frostline` | Snow passes | Freezing night, green-blue sky |
| Heather Moor | `heather_moor` | Windy uplands, ruined viaducts | Overcast night |
| Lantern Marsh | `lantern_marsh` | Swamp and giant mushrooms | Foggy night |
| Ember Works | `ember_works` | Volcanic foundries, coal country | Smoky night, fires on the horizon |
| City of Light | `city_of_light` | The destination | Brightest night, golden glow |

[The same buildings, trees and rocks in every palette](pictures/twelve-night-lineups.jpg)

## The data

[zone-palettes.json](zone-palettes.json) is a list with one entry per zone. Colors are hex without the `#`, so `Color("e8c486")` works in Godot.

| Field | Meaning |
|---|---|
| `colors` | Paint for the ground, path, paving, rock, timber, walls, two roof colors, accent, trees, shrubs and flowers |
| `light.sun`, `sun_energy`, `dir` | The moon: its color, strength and the direction it shines |
| `light.ambient`, `ambient_energy` | Color and strength of the shadows |
| `light.zenith`, `horizon`, `cloud`, `stars` | The sky. `stars` goes from 0 to 1 |
| `light.fog`, `fog_begin`, `fog_density` | Haze. `fog_begin` is in meters from the camera |
| `light.hills` | Color of the far hills |
| `light.lamps`, `glow` | Strength of the lamps and of the glow around bright things |
| `bare` | `true` for zones drawn without grass |

The pictures use `sun_energy` times 0.62 and `ambient_energy` times 0.68 in the `Art/GodotLook` scenes. Start there to get the same brightness.

## Keep the same in every zone

Train steel and brass, the blue spirit light, the gold station roof, yellow lamps, and bright cyan for things a player can use.

## Known limits

- White heroes were hard to see in 9 of the 12 zones. Red and blue ones never were. This was measured with plain stand-ins.
- City of Light has paving lighter than the readability rule allows (68, and the limit is 62).
- Some zones look alike, so don't put these next to each other: Jade Terraces and Lantern Marsh, Moonlit Dunes and Pale Salt Coast, Maple Pilgrimage and Ember Works.
- The pictures repaint the existing models by color. Each zone still needs a proper pass on its models.
