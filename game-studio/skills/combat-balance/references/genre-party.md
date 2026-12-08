# Genre: party and MMO combat (tab-target, threat, trinity, real-time with pause)

Titles: World of Warcraft, Final Fantasy XIV, Guild Wars 2, Baldur's Gate, Pillars of Eternity, Dragon Age. Roles share out the fight: one draws damage, one restores it, the rest deal it. Fights are long, and they're planned.

## Pace

- Real time, gated by a **global cooldown**: WoW's base is 1.5 s, reduced by haste [C, [Wowpedia](https://wowpedia.fandom.com/wiki/Global_cooldown)]. Rotations of abilities inside that rhythm are the skill.
- In real time with pause, the unit is the round or the action. Count TTK in rounds.
- The ARPG warning against GCDs and threat is about ARPGs. Here they are the genre.

## Pipeline

- **Damage per ability** = a coefficient × the attack power or spell power, plus a base value. The coefficient is the frame lever.
- **Threat:** each point of damage or healing makes threat on a table per enemy, and the tank's threat multiplier keeps the enemy on the tank.
  - Budget the tank's threat per second above the top damage dealer's, with a margin, so damage dealers can play at full output.
- **Mitigation** has two parts: armour against physical damage, and the tank's active cooldowns. The healer's mana per second sets how much damage a fight can deal.

## Budgets: count throughput, not TTK [H]

| Budget | Meaning |
|---|---|
| Party DPS × fight length = boss HP | For a group at the expected gear level, with a margin for a learning group |
| Incoming DPS ≤ healer throughput, sustained by mana for the fight | A fight the healers can carry to the end |
| Spike damage ≤ tank EHP with one cooldown up | No death from a single hit when the tank plays right |
| A soft enrage or hard enrage at 110–130% of the expected fight length | The group's DPS check |

Each role's share of the party's throughput is a frame: the damage dealers share it, and each spec's share of the group's DPS stays in a band (within 5–10% of each other [H]).

## Sustain

- Healing is a role, not a pickup. Mana is the gate. The healer's mana for the fight is the fight's sustain budget.
- Between fights, drinking and resting is normal in this genre (it isn't in an ARPG).

## Encounters

- **A boss fight has a script:** phases, and mechanics each role must answer (a tank swap, a dispel, a move away).
- **Trash packs** are short and come before the boss. Pull size is controlled by aggro range and leashing.
- **Raid tiers** scale HP and damage with gear tiers. The ratio of party DPS to boss HP is the curve to check.

## Failures

| Failure | Fix |
|---|---|
| One spec out-damages the rest by a lot | Per-spec share bands, tuned against logs (WarcraftLogs-style data) |
| A healer who runs out of mana before the enrage | Budget the incoming damage against mana per second |
| Threat that a damage dealer overtakes | The tank's threat multiplier, or threat drops on damage dealers |
| A fight balanced only for the best groups | An easier difficulty with the same script and lower numbers |

## Sources

[Wowpedia: Global cooldown](https://wowpedia.fandom.com/wiki/Global_cooldown) · [Warcraft Logs](https://www.warcraftlogs.com/), the community's per-spec log data. Tag the numbers above `[H]` unless your project's own logs confirm them.
