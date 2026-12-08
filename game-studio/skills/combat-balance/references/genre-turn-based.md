# Genre: turn-based (JRPG, tactics, deckbuilder)

Titles: Final Fantasy, Pokémon, Persona, Fire Emblem, XCOM, Slay the Spire. Time is counted in turns or actions, and the player has time to think, so the numbers are read precisely.

## Pace

- The unit is the **turn**, or the **action** in a game with action points or speed-based turn order.
- `cycle` in the sheet is 1 for one action a turn. With speed-based order, it's the time between this unit's turns, measured in the fastest unit's turns.
- A fight's length is **turns to kill** (TTK) against **turns to die** (TTD), both counted in turns.

## Pipeline

Pick one damage formula and say which:

| Form | Example | Behaviour |
|---|---|---|
| Subtractive | `attack − defence` (Fire Emblem) | Readable, but a high defence makes a hit do 0, so it needs a floor |
| Ratio | `attack × (attack ÷ defence)` or `attack² ÷ (attack + defence)` | Never 0; defence has diminishing returns |
| Percentage | `damage × (1 − defence ÷ (defence + K))` | Defence works the same at every level, when `K` grows with level |
| Pokémon-style | level, power and attack ÷ defence, then a random factor, weakness and STAB [C, [Bulbapedia](https://bulbapedia.bulbagarden.net/wiki/Damage)] | Every term is a lever the player can see |

**Elemental or type weakness** is a frame lever: hitting a weakness should change the TTK by one turn or more, or the player won't notice it.

## Hit chance

- In a turn-based game, players feel a miss much more than in real time. Decide whether the game bends its rolls:
  - Fire Emblem's true hit averages two rolls, so shown chances above 50% hit more often than shown [C];
  - XCOM's lead designer later regretted making repeat rolls give the same result [C].
- Write the shown chance and the real chance into the audit, and say why they differ.
- A 95% shot that misses feels like a bug. Cap shown chances at 100% only when the roll really is certain.

## Starting budgets [H]

| Clock | JRPG | Tactics | Deckbuilder |
|---|---|---|---|
| Basic enemy, killed by | 1–2 actions | 1–2 actions | 1–2 turns |
| Basic fight (a group) | 2–4 turns | 3–6 turns | 3–5 turns |
| Boss | 8–20 turns, by phases | an objective or 8–15 turns | 6–12 turns |
| A unit's TTD against a full enemy turn | 3–5 enemy turns | 1–3 hits from units it's weak to | |

**Resources between fights** decide the difficulty more than any single fight does: MP, items, the deck's health, permanent unit death. Budget a dungeon's attrition as the sum of its fights, against the recovery points on the way.

## Data-led balance

Slay the Spire's team balanced from play data from Early Access on: pick rates, win rates per card, and floor reached [O, GDC 2019]. Every card should have a place. A game with a long tail of combinations needs that telemetry, because a sheet can't list every deck.

## Encounters

- **Action economy:** the side with more actions per turn wins, all else equal. A boss alone against a party needs extra actions, an action that hits all of them, or summons, or it gets stunned to death.
- **Status effects** that remove turns (stun, sleep, freeze) need diminishing returns, or immunity after one use, on bosses.
- **Mix enemy roles:** a bruiser, a caster, a healer and a buffer change which target to kill first. Decisions come from that order, not from HP.

## Failures

| Failure | Fix |
|---|---|
| A defence stat that zeroes damage (subtractive with no floor) | A floor, or the ratio form |
| A boss locked down by stuns | Diminishing returns or immunity after a stun |
| One element or type that's always best | Spread the weaknesses; cover several types in each area |
| Grinding as the only answer to a wall | Check the TTK and TTD ratio at the level the game expects |
| Misses that feel unfair | Bend the rolls, or show the real chance |

## Sources

[Slay the Spire GDC 2019](https://www.gamedeveloper.com/design/learn-i-slay-the-spire-i-s-metrics-driven-approach-to-game-balancing-at-gdc-2019) · [Fire Emblem wiki: True hit](https://fireemblemwiki.org/wiki/True_hit) · [Solomon on XCOM rolls](https://games.softpedia.com/blog/Lead-XCOM-Designer-Regrets-Fixed-Hit-Chance-Results-319573.shtml) · [Bulbapedia: Damage](https://bulbapedia.bulbagarden.net/wiki/Damage)
