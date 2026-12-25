# Rogue: The Stowaway

> I am the one who never paid for a seat and always knows the way out.

Rides without a ticket on the train. Train perk: a little faster on dashes outside.

- **What you get:** You are never empty for long. Energy comes back every turn, so you always have a move.
- **What you struggle with:** Two big hits leave you tired. Dodging and healing use the same Energy as your attacks.
- **The question on most turns:** Do I strike hard now or pace myself?
- **Shape from above:** Comma: a small body and one long tail, such as a scarf or a coat.

## Main resource: Energy, 0 to 100

Starts at 100. 25 comes back every round. A clean dodge or parry gives 10 more.

## Actions every Rogue starts with

| Action | Energy | What it does |
|---|---|---|
| Quick Cut | 20 Energy | 10 damage |
| Backstab | 60 Energy | 30 damage |
| Toss Fuse | 45 Energy | 11 damage to every enemy |
| Smoke Slip | 35 Energy | Heal 10 and avoid the next attack |

## Paths

A Rogue picks one path. Each adds a second resource, then one upgrade after each town.

![Rogue path tree](pictures/rogue-tree.jpg)

### Fox Engineer

Spend Lamps on decoys and let enemies hit nothing. Inspired by: Nise-kisha, the phantom trains blamed on foxes and tanuki in Japan.

- **Lamps, up to 3** (save up, then trick). Lit by Quick Cut. Spend them on decoys.
- **Question:** Which attack is worth a decoy?
- **Benefit:** Enemies waste their turns.
- **Challenge:** You must land small hits first to light the Lamps.
- **Look:** A fox mask with one bright headlamp.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Painted Headlight | Quick Cut lights a Lamp. Spend 2: a decoy takes the next attack and bursts for 12. |
| Second upgrade | Wrong Platform | Once a fight, an enemy that hits a decoy also loses its next turn. |
| Signature move | The Train That Wasn’t | 50 Energy, 3 Lamps: a phantom engine hits all for 30, and they miss a turn. |

Exact rules used in the number test:

- A decoy takes your turn. It costs 2 Lamps and no Energy, deals 12 to the front enemy, and the next enemy turn misses you.
- The Train That Wasn’t spends all 3 Lamps.
- Wrong Platform was not in the test.

**Open:** Wrong Platform has no number test.

### Threadpuller

Tie enemies together, then pull one thread. Inspired by: Anansi, the Akan spider who outwits the powerful.

- **Threads, always 3** (place them on the field). You always have 3 to tie. Tied enemies share the damage.
- **Question:** Who do I tie together?
- **Benefit:** One hit lands on the whole group.
- **Challenge:** Tying enemies costs you a turn.
- **Look:** Long scarf ends that spread like threads.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Tie-Down | 20 Energy: tie your 3 Threads to enemies. Each one takes 3 off that enemy’s hits. |
| Second upgrade | Pull One, Pull All | Half the damage of a cut or stab also hits every other tied enemy. |
| Signature move | Every Story Is Mine | 70 Energy: snap 3 Threads for 15 each. Tied enemies then hit themselves. |

Exact rules used in the number test:

- Tie-Down can put all 3 Threads on one enemy, one on each of three, or split them 2 and 1. Using it again moves them.
- Pull One, Pull All works with Quick Cut and Backstab. Half is rounded down.
- A Thread is lost when its enemy dies, until you tie again.
- Every Story Is Mine needs all 3 Threads tied and uses them up. Tied enemies hit themselves on their next turn.

**Open:** It ends the test fights with 90 to 100 health, the most of the Rogues, so it may be too strong.

### Boxcar Rider

Keep moving and never do the same thing twice. Inspired by: North American freight riders, who left chalk names on the cars.

- **Momentum, 0 to 5** (never repeat yourself). Built by a new move each turn. Repeat a move and it’s gone.
- **Question:** What should I do instead?
- **Benefit:** Every new move makes the next one stronger.
- **Challenge:** You can’t lean on your best move.
- **Look:** A huge bedroll, with chalk marks on the coat.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Chalk It | Chalk up each new move for 1 Momentum. Each adds 3 damage, or 1 if it hits everyone. |
| Second upgrade | Pull the Pin | Once a fight, repeat a move and keep your Momentum. |
| Signature move | End of the Line | 40 Energy, 3 Momentum or more: spend it all. Each point deals 15. |

Exact rules used in the number test:

- A move different from your last one adds 1 Momentum, up to 5. The bonus uses the Momentum you had before the move.
- Repeating a move sets Momentum to 0, after that move still gets its bonus.
- Quick Cut and Backstab gain 3 damage for each Momentum. Toss Fuse gains 1.
- End of the Line hits one enemy and spends all Momentum.

## Number test

Fewest turns to win and health left out of 100, with no parries. A computer looked for the best moves.

| | Bruiser | Pack | Shell | Big Pack |
|---|---|---|---|---|
| Rogue, no path | 5 turns, 64 health | 3 turns, 70 health | 6 turns, 50 health | Loses |
| Fox Engineer | 5 turns, 100 health | 3 turns, 70 health | 6 turns, 60 health | 9 turns, 30 health |
| Threadpuller | 3 turns, 100 health | 3 turns, 90 health | 5 turns, 96 health | 7 turns, 74 health |
| Boxcar Rider | 4 turns, 64 health | 3 turns, 70 health | 5 turns, 80 health | 7 turns, 30 health |
