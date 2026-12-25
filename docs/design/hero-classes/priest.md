# Priest: The Night Steward

> I am the one who stays awake so that everyone else can arrive.

Keeps the night watch on the train. Train perk: citizens near the Priest are slightly safer.

- **What you get:** You last. Mana trickles back every turn, and your basic attack heals you a little.
- **What you struggle with:** You are the slowest to finish. Every big heal is Mana you can’t use to end the fight.
- **The question on most turns:** Do I heal now or end it sooner?
- **Shape from above:** Ring of lights: lanterns that hang away from the body, and dim as Mana runs low.

## Main resource: Mana, 0 to 100

Starts at 100. 10 comes back every round. A clean dodge or parry gives 10 more.

## Actions every Priest starts with

| Action | Mana | What it does |
|---|---|---|
| Smite | 15 Mana | 9 damage and heal 3 |
| Searchlight | 45 Mana | 27 damage |
| Vigil | 40 Mana | 10 damage to every enemy and heal 6 |
| Mend | 30 Mana | Heal 24 |

## Paths

A Priest picks one path. Each adds a second resource, then one upgrade after each town.

![Priest path tree](pictures/priest-tree.jpg)

### Marigold Keeper

Let candles burn down and remember who they were for. Inspired by: Día de Muertos, when marigolds guide the dead home to visit.

- **Candles, up to 3** (keep them burning). Lit by Smite, burn for 3 turns. Spend them on They All Came.
- **Question:** Burn on or use them?
- **Benefit:** Hurts and heals every turn while candles burn.
- **Challenge:** Slow to start, and candles burn out.
- **Look:** A wide marigold collar and trailing petals.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Petal Path | Smite lights a candle. For 3 turns it deals 3 and heals you 2 each turn. |
| Second upgrade | A Place at the Table | Each candle that burns out gives back 5 Mana. |
| Signature move | They All Came | 50 Mana and every candle: 18 damage and 6 health for each one. |

Exact rules used in the number test:

- Up to 3 candles burn at once. Each burns at the end of your turn, 3 times, and hits the front enemy.
- A fourth candle replaces the one closest to burning out.
- They All Came needs at least one candle and hits one enemy.

**Open:** It loses to three 70-health enemies if it never parries.

### Toll Keeper

Buy Coins with your own health and spend them fast. Inspired by: Charon’s obol, the coin for the ferryman in Greek myth.

- **Coins, up to 3** (trade your health). Bought with 10 health each. Each pays for 30 Mana.
- **Question:** How much health can I spend?
- **Benefit:** The biggest single hit of any Priest.
- **Challenge:** The closest any Priest comes to dying.
- **Look:** A hooked lantern pole, like a ferry oar.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Pay the Fare | Once a turn, pay 10 health for a Coin. A Coin pays for 30 Mana. |
| Second upgrade | Coin for the Crossing | When an enemy dies, gain a Coin and heal 10. |
| Signature move | Far Shore | 40 Mana, 3 Coins: deal twice the health you have paid this fight, up to 120. |

Exact rules used in the number test:

- Buying a Coin doesn’t use your turn. You can hold 3, and you need more than 10 health to buy.
- You can use one Coin on a spell that costs 30 Mana or more. When an enemy dies you gain a Coin and heal 10.
- Far Shore spends all 3 Coins. It counts at most 60 health paid, which gives the limit of 120.

### Stove Keeper

Feed a small spirit in your stove. Inspired by: the domovoy, a Slavic house spirit that lives by the stove.

- **Warmth, 0 to 5, starts at 2** (feed a companion). Fed by Mend. The spirit burns 1 a turn to attack.
- **Question:** Does the spirit need feeding?
- **Benefit:** A steady second attack every turn.
- **Challenge:** Let it go cold for 2 turns and it eats 10 of your Mana.
- **Look:** A little iron stove on the back, eyes glowing inside.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Bread and Salt | Mend adds 3 Warmth. Each turn the spirit burns 1 to deal 8. |
| Second upgrade | House Rules | Healing you don’t need adds 1 Warmth too. |
| Signature move | Carry the Coals | 40 Mana, 3 Warmth: for 2 turns it takes every hit and burns all for 12. |

Exact rules used in the number test:

- Warmth starts at 2 and goes up to 5.
- The spirit burns 1 Warmth at the end of each of your turns and hits the front enemy for 8.
- If Warmth is 0 for two turns in a row, you lose 10 Mana.
- House Rules counts healing over full health from Smite, Vigil or Mend, once a turn.
- Carry the Coals spends 3 Warmth. For 2 turns no attack hurts you.

**Open:** It loses to three 70-health enemies if it never parries.

## Number test

Fewest turns to win and health left out of 100, with no parries. A computer looked for the best moves.

| | Bruiser | Pack | Shell | Big Pack |
|---|---|---|---|---|
| Priest, no path | 6 turns, 73 health | 8 turns, 52 health | 9 turns, 41 health | Loses |
| Marigold Keeper | 4 turns, 76 health | 5 turns, 93 health | 5 turns, 97 health | Loses |
| Toll Keeper | 3 turns, 73 health | 4 turns, 100 health | 4 turns, 48 health | 7 turns, 42 health |
| Stove Keeper | 4 turns, 100 health | 3 turns, 91 health | 4 turns, 73 health | Loses |
