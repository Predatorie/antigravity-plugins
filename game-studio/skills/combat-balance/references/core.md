# Core rules: every genre

These hold in every genre. A genre module adds its own pipeline, pace and ranges, and never overrides the algebra here.

## The anchor

Pick one kit entry and one enemy as the fixed point:

- The **anchor kit** is what the player has at the start: the starter weapon, the level-1 class's main attack, or the default deck.
- The **reference enemy** is the most common basic enemy of the first area.

Every other entry's power is a share of the anchor's. Tune the anchor first and move it last: moving it moves everything.

## The budget identities

`T` is the time unit: seconds in real time, turns or actions in a turn-based game.

| Quantity | Identity |
|---|---|
| Expected hit | `damage × (1 + min(crit, 1) × (crit_mult − 1))` |
| DPS (per T) | `expected hit × hits per cycle ÷ cycle` |
| Effective DPS | `DPS × expected targets` (area, pierce, chain) |
| Enemy HP from its budget | `HP = anchor DPS × TTK budget` |
| Player effective HP | `max HP ÷ (1 − mitigation)`, and each layer multiplies |
| TTD | `max HP ÷ (incoming × (1 − mitigation) − healing)` |
| Threat DPS from its budget | `(max HP ÷ TTD budget + healing) ÷ (1 − mitigation)` |
| Cost rate | `cost per hit × hits per cycle ÷ cycle` |
| Uptime of a costed action | `min(1, resource regen ÷ cost rate)` |

- **TTK convention.** Count whole cycles: `cycles = ceil(ceil(HP ÷ hit) ÷ hits per cycle)`. Then pick one rule and use it everywhere:
  - "hits times cycle": `TTK = cycles × cycle`;
  - "first hit free": `TTK = (cycles − 1) × cycle`.
  A burst that kills inside its first cycle reads one cycle under the first rule and 0 under the second, because neither counts the spacing inside a burst. Where that spacing matters (a slow burst against a tier budget under 0.3 s), model the burst as single hits with a shorter cycle. The checker takes either rule.
- **The TTK uses the hit without crits**, because that is the kill time the player can count on. DPS uses the expected hit.
- **Healing that equals or beats the damage taken makes TTD infinite.** The player can't die to that threat. Accept that only where it's the design, such as a trash pack meant to be farmed safely, and write it down.
- **Mitigation of 1.0 is immunity.** A player stat that can reach it needs a cap below 1.0.

## Chance stats

- A roll `Random() < p` with `p ≥ 1` succeeds every time, clamped or not. Clamping the roll changes nothing. The harm of a chance stat over 100% is that it removes the roll: crit becomes a flat multiplier, and dodge becomes immunity.
- **The fix:** a cap below 1.0 (crit, dodge and block are often 75–85% [H]), or an **overflow job** that turns the excess into something else (Grim Dawn turns spare hit chance into crit damage tiers [O]).
- **Clamp in expected values.** `min(p, 1)` matters where the chance feeds arithmetic: the expected hit, an audit, or a tooltip's DPS.
- **Shown chance against real chance.** A game can bend its rolls, as Fire Emblem's true hit averages two rolls, so a shown 70% hits about 82% [C]. If it does, the audit uses the real chance, and the design says why the shown number differs.

## Caps and diminishing returns

Any stat that multiplies with others, or nears 1.0 as a share, needs one of these:

- a **hard cap** (resists at 75% [O, several ARPGs]);
- a **ratio curve**, `x ÷ (x + K)`, which never reaches 1.0 (`K` grows with the level or the hit size);
- a **subtractive** form, `max(floor, damage − defense)`, which needs the floor, or a high defense makes a hit do zero.

A full multiplier "bucket" of its own (crit × vulnerable × overpower) multiplies with every other bucket. Keep a small base multiplier and make further bonuses add inside it, as Diablo IV did in Season 2 [O].

## Growth curves

Name the shape of each side:

- player power `P(level)`: linear, polynomial, exponential or stepped;
- enemy HP `H(level)` and enemy damage `D(level)`.

TTK at level L is `H(L) ÷ P(L)`, and TTD is `player EHP(L) ÷ D(L)`.

- **The shapes must match.** Exponential enemy HP against linear player power ends in a wall. Halving the exponent past a level only moves the wall: `k^(20 + (L − 20) ÷ 2)` is still exponential. To fix the wall, change the shape (a polynomial or a piecewise curve), or grow player power the same way.
- **Check the ratio at three points** (the first level, a middle one and the deepest) with the checker's `curve`.
- **To repair a deep game, leave the playtested early levels as they are.** Change the curve past the last level that playtests covered.

## Archetype frames

Every weapon, skill or class sits in a **frame**: a role, a share of the anchor's DPS, an expected target count, and a cost-rate band. Entries in a frame differ in feel (range, mode, timing), not in power: within ±10% of the frame's share [H]. This is Destiny 2's archetype pattern [O: Bungie tunes whole archetypes, and set frames within an archetype to equal fire rates].

- **Price area damage by its expected targets.** Set the target count from the genre's typical pack and the attack's radius, not from the best case.
- **Cost buys power.** A frame with a higher effective share costs more per unit of time, or it carries a drawback (travel time, a charge, self-damage, a cooldown).
- **Proc-on-hit items need a proc coefficient per attack** (Risk of Rain 2 [C]), or fast multi-hit attacks win every on-hit effect.

## Sustain

Damage taken against healing is the fight. TTK is the clock it runs on.

- Each heal source gets a **gate**: a cooldown, charges, a kill or pickup economy, a per-second cap, or a decay.
- **Rate heals** (leech, regen, lifesteal) need a cap per second. Without one, the health bar swings full to empty and back, and only one-shots threaten the player [O: Wyatt Cheng, Diablo III].
- **Kill-fed heals** (globes, glory kills, flasks) make faster kills more healing. A long fight with no adds starves them, so give bosses a time gate or a drop.
- **The largest untelegraphed hit stays under a set share of max HP** (0.65 is a common start [H]). A telegraphed hit can go above it.
- **Under committed damage, a player should have time to see the danger and act.** Diablo III's team aimed for 3–5 s from full health to death [O]. That is the real-time anchor for TTD. A turn-based game counts it in turns.

## Escalation

When later content must get harder, use these levers in this order [H, from ARPG and shooter practice]:

1. new enemy behaviours and pack makeup;
2. modifiers on enemies (affixes, elites, armour types);
3. layout, hazards and spawn pressure;
4. enemy level, inside the curve;
5. raw HP and damage last.

Raw HP alone makes enemies into sponges. Every genre module lists the failures that come from it.

## Keep it true

- **An audit tool** reads the shipped configs, derives every number in the sheet, and prints one line per entry.
- **A drift test** fails when an entry leaves its frame or a tier's TTK leaves its budget. It reads the same configs, so a config edit can't slip past it.
- **The combat log** is one line per event (time, encounter, actor, target, action, amount, result) and can answer three questions:
  - TTK per tier;
  - damage taken against healing, per encounter;
  - what killed the player (source, damage type, raw against mitigated).
  If the project has a logging doc, that doc owns the format.
- **After a playtest**, move a budget only with the log's numbers next to it, and record why it moved.
