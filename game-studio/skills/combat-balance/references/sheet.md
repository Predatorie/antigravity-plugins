# The balance sheet

A JSON file that `scripts/budget_check.py` reads. Keep it in the project (for example `doc/design/combat-balance.json`), so the checker can run again after each retune. Times are in the sheet's `unit`.

```json
{
  "unit": "s",
  "ttk_rule": "hits_times_cycle",
  "anchor": "auto_rifle",
  "kit": [
    {"name": "auto_rifle", "damage": 10, "cycle": 0.08, "cost": 0.5, "frame": "generalist"},
    {"name": "plasma", "damage": 54, "cycle": 0.9, "targets": 3, "cost": 7, "frame": "crowd",
     "crit_chance": 0, "crit_multiplier": 1, "hits_per_cycle": 1}
  ],
  "frames": {
    "generalist": {"share": 1.0, "cost": [6, 7]},
    "crowd": {"share": 0.5, "effective": 1.5, "tolerance": 0.1, "cost": [7, 9]}
  },
  "tiers": {"chaff": {"ttk": [0.3, 1.5]}, "heavy": {"ttk": [1, 3]}},
  "enemies": [{"name": "gunner", "hp": 40, "tier": "chaff"}],
  "player": {"max_hp": 100, "mitigation": 0.25, "heal_rate": 2},
  "threats": [{"name": "gunner pack", "dps": 30, "ttd": [3, 8], "largest_hit": 40, "hit_cap": 0.65}],
  "curve": {"tier": "chaff", "levels": [1, 10, 20], "player_dps": [125, 200, 320], "enemy_hp": [40, 80, 150]}
}
```

| Field | Meaning |
|---|---|
| `unit` | `s`, `turn` or `action`: the label on every time |
| `ttk_rule` | `hits_times_cycle` or `first_hit_free` (core.md, "The budget identities") |
| `anchor` | the kit entry every share is measured against |
| `kit[].cycle` | the time from one cycle to the next: fire interval, plus the charge or the burst spacing; 1 for one action a turn |
| `kit[].hits_per_cycle` | a whole number of hits in one cycle (a burst's rounds, a multi-hit skill); the TTK counts whole cycles (core.md, "The budget identities") |
| `kit[].targets` | the expected enemies each hit reaches; leave it out for 1 |
| `kit[].cost` | the resource spent per hit; the checker reports it per unit of time |
| `frames.*.share` | single-target DPS as a share of the anchor's |
| `frames.*.effective` | optional: share at the entry's `targets` |
| `frames.*.tolerance` | optional, 0.1 by default: a share of the target, or an absolute share for a frame whose `share` is 0 (support) |
| `frames.*.cost` | optional: the band for the cost rate |
| `tiers.*.ttk` | the anchor's TTK band for an enemy of that tier |
| `player.mitigation` | the share of damage removed, in [0, 1) |
| `player.heal_rate` | sustained healing per unit of time in this fight |
| `threats[].dps` | raw damage per unit of time before mitigation |
| `threats[].largest_hit` | optional: the biggest untelegraphed hit, raw; `hit_cap` sets the share of max HP it may take (0.65 by default) |
| `curve` | optional: the player's DPS and an enemy's HP at 2 or more levels; each level's TTK must stay in `tier`'s band. The checker scales the anchor's hit to each level's DPS and keeps its cycle, so `ttk_rule` applies here too. |

A support entry that deals no damage has a `damage` of 0 and a frame with a `share` of 0. The anchor's `damage` is above 0.

For a turn-based game, set `unit` to `turn`, `cycle` to 1 (or the action's cost in a game with an action economy), and use the game's damage formula for `damage`.

Run it with `python3 <skill dir>/scripts/budget_check.py <sheet.json>`; SKILL.md step 4 says which interpreter to use on Windows. It exits 0 when every budget holds, 1 with a FAIL line for each contradiction, and 2 when the sheet breaks this format. A kit entry with no frame (other than the anchor) and an enemy with no tier are FAIL lines too, because nothing checks them.
