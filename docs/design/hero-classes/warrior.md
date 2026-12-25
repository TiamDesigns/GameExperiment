# Warrior: The Stoker

> I am the one who keeps the fire hotter than I can stand.

Works the boiler on the train. Train perk: shovels a little more coal per trip.

- **What you get:** Trouble makes you stronger. Being attacked fills your Grit, so even a bad turn pays you back.
- **What you struggle with:** You start every fight with nothing. The first two turns are weak, and healing spends the Grit you need to finish.
- **The question on most turns:** Do I spend now or save for the big hit?
- **Shape from above:** Wide block: a boiler pack on the back that glows hotter as Grit rises.

## Main resource: Grit, 0 to 100

Starts at 0. Shovel Swing gives 20. Being attacked gives 10, and so does a clean parry. Only one of the two counts each round, however many enemies attack.

## Actions every Warrior starts with

| Action | Grit | What it does |
|---|---|---|
| Shovel Swing | Gains 20 Grit | 10 damage |
| Hammer Down | 40 Grit | 36 damage |
| Wide Swing | 30 Grit | 15 damage to every enemy |
| Bank the Fire | 20 Grit | Heal 14 and halve the next attack |

## Paths

A Warrior picks one path. Each adds a second resource, then one upgrade after each town.

![Warrior path tree](pictures/warrior-tree.jpg)

### Steel Driver

Stay on one enemy and drive the Spikes deeper. Inspired by: John Henry and the Black tunnel crews of West Virginia, 1870s.

- **Spikes, up to 3 in one enemy** (keep a streak). One goes in with each hit in a row. Lost if you switch or rest.
- **Question:** Can I stay on this enemy?
- **Benefit:** The hardest hits of any Warrior.
- **Challenge:** Switch targets and you lose the streak.
- **Look:** A long-handled hammer, bigger than life.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Same Hole | Each hit in a row on one enemy drives in a Spike. Each Spike adds 4 to Shovel Swing. |
| Second upgrade | Shaker’s Turn | Hammer Down on a spiked enemy gives back 20 Grit. |
| Signature move | Race the Machine | 80 Grit, 3 Spikes: strike three times for 36. Each blow costs you 6 health. |

Exact rules used in the number test:

- Shovel Swing and Hammer Down each add 1 Spike to the enemy they hit, up to 3. A new Spike counts from the next hit.
- Shaker’s Turn only pays back if the enemy already had a Spike.
- Spikes go back to 0 when the enemy dies, or after Wide Swing, Bank the Fire or Race the Machine.
- Race the Machine costs 18 health in all.

### Oath Smith

Let the pressure climb, then let it all go. Inspired by: Yoruba smiths and drivers, for whom iron is sacred to Ogun.

- **Steam, 0 to 6** (push your luck). Rises every turn and when attacked. Vent it before it bursts.
- **Question:** One more turn, or vent now?
- **Benefit:** You hit harder every turn you wait.
- **Challenge:** Wait too long and it bursts on you.
- **Look:** Iron shoulder plates with a valve that whistles.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Cold Iron | Gain 1 Steam a turn, and 1 when attacked. Each adds 2 damage. Past 6, it bursts for 25. |
| Second upgrade | Iron Remembers | Bank the Fire also vents up to 3 Steam and heals 3 for each. |
| Signature move | Clear the Road | 30 Grit: vent all your Steam. Each point deals 8 to every enemy. |

Exact rules used in the number test:

- Steam rises by 1 at the end of each of your turns, and by 1 in a round where you are attacked.
- Each Steam adds 2 damage to Shovel Swing and Hammer Down, and 1 to Wide Swing.
- If Steam is already 6 when your turn ends, it bursts: you lose 25 health and Steam goes to 0. Being attacked fills it to 6 but never bursts it.
- Clear the Road needs at least 1 Steam.

**Open:** In short fights the best play never lets Steam burst, so the danger may be too small.

### Door Warden

Hold the carriage door and bind weak enemies. Inspired by: Zhong Kui, the Chinese ghost queller painted on household gates.

- **Ghosts, up to 3, kept between fights** (collect and hold). Bound from weakened enemies. Hold them for power or release them.
- **Question:** Do I hold them or let them go?
- **Benefit:** Beaten enemies become your weapons.
- **Challenge:** You must weaken an enemy without killing it.
- **Look:** Wide sleeves, big beard, a carriage-door shield.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Name the Ghost | 20 Grit: bind an enemy below a third of its health. Each Ghost held adds 4 to Shovel Swing. |
| Second upgrade | Hold the Door | After Bank the Fire, only the front enemy can reach you. |
| Signature move | Open the Gate | 30 Grit: release every Ghost. Each one hits for 25 and is gone. |

Exact rules used in the number test:

- Name the Ghost works on an enemy at a third of its full health or less. It removes the enemy and adds a Ghost, up to 3.
- Open the Gate sends the Ghosts one after another at the front enemy.
- Ghosts are kept between fights. The test starts with 1 Ghost.

**Open:** How many Ghosts does a new Door Warden start with?

## Number test

Fewest turns to win and health left out of 100, with no parries. A computer looked for the best moves.

| | Bruiser | Pack | Shell | Big Pack |
|---|---|---|---|---|
| Warrior, no path | 6 turns, 64 health | 6 turns, 50 health | 5 turns, 60 health | 10 turns, 10 health |
| Steel Driver | 5 turns, 64 health | 5 turns, 55 health | 4 turns, 52 health | 9 turns, 20 health |
| Oath Smith | 5 turns, 64 health | 3 turns, 70 health | 4 turns, 70 health | 6 turns, 40 health |
| Door Warden | 5 turns, 64 health | 5 turns, 55 health | 5 turns, 60 health | 8 turns, 15 health |
