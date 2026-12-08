# Genre: shooter (FPS, TPS, looter shooter, PvP)

Titles: Destiny 2, Halo, Doom (2016) and Eternal, Borderlands, Call of Duty, Battlefield. Aim is the player's skill, so balance has to assume the player misses.

## Pace

- Real time, in seconds. The weapon's cycle is its rate of fire. Reload and swap times are part of the cycle when a magazine runs dry in a fight.
- **Halo's "30 seconds of fun"** [O, Jaime Griesemer] is a loop to vary across spaces, weapons, vehicles and enemy mixes. It is not one encounter repeated: the designer says the second half of the quote gets cut.

## Pipeline

```
hit = base damage × falloff(range) × zone multiplier (head, limb) × buffs and debuffs
TTK = shots to kill × cycle, plus a reload if the magazine runs out first
```

- **Theoretical TTK** assumes every shot hits. **Effective TTK** divides by the expected accuracy. Tune on the theoretical number, and check the effective one against a playtest [C].
- **The zone multiplier** rewards skill. Keep it at one value per frame, so a frame's precision TTK is a stated number.
- **Falloff** sets each frame's range, which is a large part of what keeps frames apart. Bungie raised auto rifle damage in part because their effective range was too punishing next to other weapons [O].

## Archetype frames

Use core.md's frames, with the TTK on the reference enemy as the frame's budget. Destiny 2 tunes whole archetypes, so weapons with the same damage per shot and fire rate share a TTK [O, C]. Bungie also equalised two hand-cannon frames' fire rates when one kept a faster TTK and pulled usage toward it [O].

| What keeps frames apart | Lever |
|---|---|
| Range | Falloff start and end |
| Precision | Zone multiplier, aim assist, recoil |
| Commitment | Charge, spin-up, reload length |
| Sustain | Magazine size and reserve ammo |

## Starting budgets [H]

| Clock | PvE | PvP |
|---|---|---|
| Basic enemy, anchor weapon, all body shots | 0.5–1.5 s | |
| Elite or shielded enemy | 3–8 s | |
| Boss damage phase | 10–30 s each | |
| Player against player, optimal TTK | | 0.3–1.0 s, set by the game's identity (fast arena or slow team game) |
| Player TTD under committed fire | 2–4 s | the opponent's optimal TTK |

## Sustain

- **Recharging shields** (Halo) let the player retreat and come back: TTD sets the danger, and the recharge delay sets the pace of each fight.
- **Health from aggression** (Doom Eternal) [O]: glory kills give health, the chainsaw gives ammo, and the flame belch gives armour. Every resource comes from attacking, which pushes the player forward. The game also places fewer pickups.
- **Ammo is a resource:** reserve ammo against a fight's HP total decides whether the player has to switch weapons. That's a lever on weapon variety.

## Encounters

- **Attack tokens:** only N enemies may attack the player at once (Doom 2016 [C]), so the fight stays readable from any angle.
- **Telegraph shots from off screen,** and give hitscan enemies a wind-up or a laser line.
- **Mix enemies by role:** fodder (feeds resources), heavies (priority targets), and specials (deny an area or flush the player out of cover).

## Failures

| Failure | Fix |
|---|---|
| One frame has the best TTK at every range | Falloff, so each frame owns a range |
| Precision TTK so short that body shots don't matter | A cap on the zone multiplier per frame |
| Bullet-sponge elites (Destiny's and The Division's complaint) | Weak points, shields with a counter, phases; HP last |
| Reload in the middle of a TTK (the magazine is too small for the reference enemy) | A magazine that holds at least one TTK's worth against its target tier |
| PvP numbers broken by a PvE buff | Separate PvE and PvP multipliers, as Bungie does [O] |

## Sources

[Bungie, Update 2.1.4 notes](https://www.bungie.net/en/News/Article/47579) · [TWAB 2020-10-22](https://devtrackers.gg/destiny2/p/f2966459-this-week-at-bungie-10-22-2020) · [Destiny 2 TTK chart](https://www.blueberries.gg/weapons/destiny-2-ttk/) · [Griesemer interview](https://www.engadget.com/2011-07-14-half-minute-halo-an-interview-with-jaime-griesemer.html) · [Doom Eternal resource management](https://gamedeveloper.com/design/the-aggressive-resource-management-of-i-doom-eternal-i-) · [Doom 2016 AI](https://www.gamedeveloper.com/design/cyber-demons-the-ai-of-doom-2016-) · [Battlefield 1 weapon balance](https://www.ea.com/games/battlefield/news/improving-battlefield-1-weapon-balance)
