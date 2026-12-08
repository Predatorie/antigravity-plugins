# Genre lock

The genre decides the time unit, the damage pipeline, what the player is meant to feel, and the ranges for each budget. Lock it before you write any number.

## Infer it from the project

Read these, in this order, and stop once two of them agree:

1. **The project's plan:** `SPEC.md` or `doc/spec.md`, `README.md`, a GDD, `doc/PLAN.md`, `CLAUDE.md`. The genre is usually in the first paragraph ("top-down twin-stick roguelite shooter").
2. **The configs:** weapon, skill, enemy and item definitions. Their field names show the pipeline (`fire_interval`, `poise`, `initiative`, `threat`).
3. **The code:** the input layer, the turn or tick loop, the AI.

| Signals | Module |
|---|---|
| isometric, loot, affixes, rarity, rifts, maps, packs, "Diablo-like", screen-clear | [genre-arpg.md](genre-arpg.md) |
| stamina, poise, parry, dodge roll, i-frames, lock-on, combo, hit-stop, frame data, "soulslike", character action, action-adventure RPG | [genre-action.md](genre-action.md) |
| first or third person, hitscan, recoil, ADS, headshot, ammo, reload, falloff, PvP, looter shooter | [genre-shooter.md](genre-shooter.md) |
| twin-stick, top-down shooter, bullet heaven, survivors-like, horde, waves, roguelite runs, proc, on-hit items | [genre-horde.md](genre-horde.md) |
| turns, initiative, ATB, action points, grid, hex, tactics, JRPG, party, cards, deck, energy per turn | [genre-turn-based.md](genre-turn-based.md) |
| tab-target, GCD, threat, aggro table, tank/healer/DPS, raid, dungeon finder, MMO, real-time with pause, CRPG party | [genre-party.md](genre-party.md) |

**A hybrid** takes a primary and a secondary module. The primary sets the time unit, the pace and the TTK ranges. The secondary adds only its own topic, for example ARPG itemization in a horde game, or tactics hit chance in a JRPG.

**Write the lock like this:**

```
Genre: horde (primary), ARPG (secondary: item pool and enemy tiers)
Evidence: CLAUDE.md:3 "top-down twin-stick roguelite shooter"; config/weapons/auto_rifle.tres fire_interval
Unit: seconds
Ladder: fixed (4 zones, 3 difficulties)
```

## Ask when it's unclear

Ask, with the six modules as options, when:

- no file names a genre, and the code has no loop yet;
- two signals point at different modules and neither is clearly the main loop;
- the user's request names a genre that the project's files contradict.

Ask once. Put the answer in the lock as `Evidence: user`.

## A genre with no module

For example a fighting game, a racing game with combat, or a rhythm game:

- use core.md alone;
- take the pace from the closest module;
- tag every budget `[H]`;
- say in the write-up which module you borrowed from, and why.
