# Hero classes and the 12 playstyles

**Status: concepts, ready to prototype and playtest.** Nobody has played them. Every number is a first guess, and both owners can change anything after a playtest or design review. The class and enemy sheets for the build (task 4.1, `docs/design/classes-and-enemies.md`) should be written from these once paths are picked.

![Twelve different ways to play](pictures/playstyles.jpg)

## How it works

1. A player starts as one of four classes, with one main resource and four actions.
2. The player picks one of three paths. The first upgrade adds a **second resource** that plays differently from the other eleven.
3. The second upgrade and the signature move come after later towns. A player can hop between paths, but gives up a signature move to do it.
4. Every class has a job on the train. Its perk there is small, because every hero can do every train job.

| Class | Main resource | How it fills | Paths and their second resources |
|---|---|---|---|
| [Warrior](warrior.md), The Stoker | Grit | Fills as you fight | Steel Driver (Spikes), Oath Smith (Steam), Door Warden (Ghosts) |
| [Rogue](rogue.md), The Stowaway | Energy | Comes back every turn | Fox Engineer (Lamps), Threadpuller (Threads), Boxcar Rider (Momentum) |
| [Mage](mage.md), The Inspector | Mana | Runs down, then needs a refill | Soul Conductor (Tickets), Signal Caller (Signals), Star Timekeeper (Departures) |
| [Priest](priest.md), The Night Steward | Mana | Trickles back every turn | Marigold Keeper (Candles), Toll Keeper (Coins), Stove Keeper (Warmth) |

## What is decided

TiamDesigns decided on 2026-12-24:

- Main resources are the traditional kind from MMOs. The Warrior uses **Grit**, not Rage, because Rage suggests a berserker.
- The 12 paths stay. Each has its own stylized second resource, so there are 12 playstyles.
- Boxcar Rider uses Momentum and Oath Smith uses Steam.
- The class is called **Mage**, not Wizard.
- The Mage whose face papers are train tickets, and the spell **Last Ticket**, are TiamDesigns's own idea.

Everything else is a proposal, including all names of moves, all numbers, and the Priest sharing Mana with the Mage.

## Suggested first test

One path per class is enough for the 15-minute desert test:

| Class | Path | Why |
|---|---|---|
| Warrior | Steel Driver | Stay on one enemy, so it is easy to learn |
| Rogue | Fox Engineer | Decoys keep the Rogue safe without perfect timing |
| Mage | Soul Conductor | The most memorable move in the set |
| Priest | Marigold Keeper | Gets stronger as the fight goes on |

## What each pair can do together

Every class works alone. With two players, each keeps their own resources.

| Pair | Together |
|---|---|
| Warrior and Rogue | The Warrior wants to be hit and the Rogue doesn’t, so the Warrior takes the front and fills up on Grit. |
| Warrior and Mage | The Mage opens at full power while the Warrior’s Grit is still filling. Then they swap. |
| Warrior and Priest | Mend keeps the Warrior standing while every hit turns into Grit. |
| Rogue and Mage | With the Soul Conductor, the Rogue can lift a ticket off one enemy and plant it on another. |
| Rogue and Priest | With the Marigold Keeper, a Fuse lit from a burning candle hits twice as hard. |
| Mage and Priest | When the Mage stops to take on water, the Priest’s healing covers the quiet turn. |

The Rogue moving a Ticket and the Fuse lit from a candle are ideas for two players. They are not in the number test.

## Shapes to read from above

![One big shape for each class](pictures/shapes.jpg)

The front of the hero is at the bottom of each picture. Size and brightness rules are in `Art/Style/top-down-readability.md`.

## Number test

![Health left for all twelve paths](pictures/paths-test.jpg)

`fight_sim.py` finds the best moves for every class and path. Run `python fight_sim.py`; it takes about 15 seconds and needs nothing installed. It plays perfectly, so real players will do worse. It shows the kits are workable, not that they are balanced or fun.

- Heroes have 100 health and take one action each turn. In the test, attacks that hit one enemy hit the front one.
- **Bruiser:** 90 health, hits for 36 every third turn. **Pack:** three enemies with 32 health that hit for 5. **Shell:** 80 health, hits for 10 and halves the first 3 hits. **Big Pack:** three enemies with 70 health that hit for 5.
- Every path is tested with all its upgrades. Where a page says "Exact rules used in the number test", those rules come from this script.
- The weakest class without a path is the Priest, with 41 health left against the Shell. Rogue and Priest without a path lose to the Big Pack.

## Culture notes to check together

- **Living beliefs:** Ogun is worshipped today, and Zhong Kui and Día de Muertos are part of living tradition. The heroes are workers and keepers, never the holy figure. Ask someone from each culture to look before final art.
- **Real people's suffering:** John Henry stands for Black tunnel workers. Chinese crews dug 15 tunnels for the Central Pacific, and bones of the dead were sent home by train. The Soul Conductor could be the one who gets them home.
- **Thinner than the legend:** the "hobo code" of secret signs has little evidence, so the Boxcar Rider uses chalk names, which are well recorded. Coins appear in only 5 to 10 percent of known Greek burials.
- **Jiangshi** face talismans are best known from films such as Mr. Vampire (1985). The train ticket is our own twist.
- **Left out on purpose:** Mumbai's dabbawalas deliver lunches by train and are known for being reliable. Making them the thief would be wrong.

Bound Ghosts and the stove spirit are effects that trigger by themselves. They are not AI teammates.

## For agents building this

- `actions.csv` and `paths.csv` hold the same names and effects in table form. They are design text, not game data. When you build a class, put its numbers in `Content/NightTrain/Data/`.
- Put every player-facing name in the text table in English and Chinese (`AGENTS.md` section 9). No Chinese names exist yet, and a fluent reader should check them.
- If you change a rule here, change it in `fight_sim.py` too and run it again.

## Sources

Read on 2026-12-24. Several are Wikipedia articles, so check a detail before building on it.

- [Rage, energy and mana by class, Warcraft Wiki](https://warcraft.wiki.gg/wiki/Resource)
- [Jiangshi and the paper talisman](https://www.wikiwand.com/en/articles/Jiangshi)
- [Jiangshi films and the Taoist priest](https://en.wikipedia.org/wiki/Jiangshi_fiction)
- [Chinese railroad workers, Stanford](https://web.stanford.edu/group/chineserailroad/cgi-bin/website/faqs)
- [John Henry, US National Park Service](https://www.nps.gov/neri/planyourvisit/the-legend-of-john-henry-talcott-wv.htm)
- [Ogun](https://en.wikipedia.org/wiki/Ogun)
- [Zhong Kui](https://en.wikipedia.org/wiki/Zhong_Kui)
- [Nise-kisha, the phantom train](https://yokai.jp/en/yokai/nise-kisha)
- [Anansi](https://en.wikipedia.org/wiki/Anansi)
- [The “hobo code”, Atlas Obscura](https://www.atlasobscura.com/articles/hobo-code)
- [Freighthopping](https://en.wikipedia.org/wiki/Freighthopping)
- [Pointing and calling](https://en.wikipedia.org/wiki/Pointing_and_calling)
- [Aleppo’s astrolabe maker, Medievalists.net](https://www.medievalists.net/2026/12/medieval-astrolabe-maker-whose-name-history-forgot/)
- [Day of the Dead, Smithsonian](https://www.smithsonianmag.com/travel/meaning-behind-day-of-dead-180973442/)
- [Charon’s obol](https://en.wikipedia.org/wiki/Charon%27s_obol)
- [Domovoy, Gateway to Russia](https://www.gw2ru.com/arts/1618-meet-domovoy-russian-home-spirit)
- [Dabbawala](https://en.wikipedia.org/wiki/Dabbawala)
