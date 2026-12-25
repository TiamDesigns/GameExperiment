# Mage: The Inspector

> I am the one who decides where everyone gets off.

Runs the ticket office on the train. Train perk: sees a little farther down the track.

- **What you get:** Full power from the first turn. You start with a full tank and the strongest opening.
- **What you struggle with:** Your Mana doesn’t come back by itself. Run dry and you have to stop and take on water.
- **The question on most turns:** Can I finish this before I run dry?
- **Shape from above:** Ribbon: a round cap with a long ticket trailing in front.

## Main resource: Mana, 0 to 100

Starts at 100. Nothing comes back by itself. Take On Water gives 45, Spark gives 10, and a clean dodge or parry gives 10.

## Actions every Mage starts with

| Action | Mana | What it does |
|---|---|---|
| Spark | Gains 10 Mana | 6 damage |
| Firebox | 40 Mana | 28 damage |
| Cinder Wave | 45 Mana | 12 damage to every enemy |
| Take On Water | Gains 45 Mana | Heal 8 and halve the next attack |

## Paths

A Mage picks one path. Each adds a second resource, then one upgrade after each town.

![Mage path tree](pictures/mage-tree.jpg)

### Soul Conductor

Paper their faces with tickets, then call the train. Inspired by: the jiangshi of Chinese lore, stilled by a paper talisman on the face.

- **Tickets, 3 on each enemy** (mark your targets). Left by every spell that hits. Spend them all on Last Ticket.
- **Question:** Who gets the third ticket?
- **Benefit:** Freezes enemies and hits all of them.
- **Challenge:** The big spell takes most of your Mana and every ticket.
- **Look:** One long yellow ticket hanging from the cap.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Paper Seal | Every hit leaves a ticket. The third goes on the face and freezes it for a turn, once a fight. |
| Second upgrade | Night Procession | When a ticketed enemy dies, its tickets hop to the next one. |
| Signature move | Last Ticket | 60 Mana and every ticket, with 3 on one enemy: a train hits all for 60. |

Exact rules used in the number test:

- Every damaging spell leaves 1 Ticket on each enemy it hits, up to 3 on each.
- The third Ticket makes that enemy miss its next turn. In the test this works once per enemy in each fight.
- When an enemy dies, its Tickets go to the next living enemy, still up to 3.
- Last Ticket needs 3 Tickets on one enemy. It hits everyone and removes every Ticket.

**Open:** Last Ticket beats three 70-health enemies in 4 turns. A Mage without a path needs 10, so it may be too strong.

### Signal Caller

Call red, amber and green in the right order. Inspired by: Pointing and calling, a Japanese railway safety practice.

- **Signals, up to 3** (follow a sequence). Each spell calls one color. Red, amber, green for a free spell.
- **Question:** What does the next color need?
- **Benefit:** You control the enemy’s tempo.
- **Challenge:** One call out of order breaks the chain.
- **Look:** One raised arm and three signal lamps.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Point and Call | Each spell calls a color. Red: it hits for half. Amber: 10 more next spell. Green: 15 Mana. |
| Second upgrade | All Clear | Red, amber, green in order: spend all 3 on a free spell. |
| Signature move | Hold All Trains | 60 Mana and 3 Signals: every enemy misses 2 turns. |

Exact rules used in the number test:

- In the test the colors always come in order. The first spell calls red, the second amber, the third green.
- Red halves the next enemy attack. Amber adds 10 to the next spell, or 5 if it hits everyone. Green gives 15 Mana.
- With all 3 lit, the next spell is free and the Signals start over.
- Hold All Trains spends the 3 Signals. Take On Water doesn’t call a color.

**Open:** The idea says a call out of order breaks the chain. It isn’t decided which spell calls which color, and the test never breaks the chain.

### Star Timekeeper

Print a departure time and plan the pile-up. Inspired by: the astrolabe makers of tenth-century Aleppo.

- **Departures, up to 3** (plan ahead). Spells set to land later. They hit harder the longer they wait.
- **Question:** When should it all land?
- **Benefit:** Several hits land on the same turn.
- **Challenge:** You must predict the fight three turns ahead.
- **Look:** A great brass disc carried on the back.

| Step | Name | Effect |
|---|---|---|
| First upgrade | Timed Departure | Set a spell to land in 1 to 3 turns. It gains 5 damage a turn, or 3 if it hits everyone. |
| Second upgrade | Connection | Spells that land on the same turn give back 15 Mana each. |
| Signature move | Grand Timetable | 80 Mana: every waiting spell lands now, and again at its printed time. |

Exact rules used in the number test:

- Spark, Firebox and Cinder Wave can each be set to land 1, 2 or 3 turns later. You pay, or gain Spark’s Mana, when you set it.
- Up to 3 spells can wait. They land at the end of your turn.
- Connection needs at least two spells landing together. Each one gives 15 Mana.
- Grand Timetable needs at least one waiting spell, and those spells stay in the timetable.

### Example: Last Ticket, turn by turn

![Last Ticket in four turns](pictures/last-ticket.jpg)

## Number test

Fewest turns to win and health left out of 100, with no parries. A computer looked for the best moves.

| | Bruiser | Pack | Shell | Big Pack |
|---|---|---|---|---|
| Mage, no path | 5 turns, 82 health | 4 turns, 71 health | 6 turns, 50 health | 10 turns, 29 health |
| Soul Conductor | 4 turns, 100 health | 4 turns, 83 health | 4 turns, 80 health | 4 turns, 60 health |
| Signal Caller | 4 turns, 82 health | 4 turns, 79 health | 5 turns, 65 health | 8 turns, 27 health |
| Star Timekeeper | 4 turns, 82 health | 3 turns, 86 health | 4 turns, 83 health | 6 turns, 57 health |
