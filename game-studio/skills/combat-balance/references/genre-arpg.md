# Genre: ARPG (Diablo-like, hack-and-slash, isometric loot)

Titles: Diablo II, III and IV, Grim Dawn, Path of Exile, Last Epoch. The research and its 400-odd links are in [../research/arpg/](../research/arpg/report.md).

## Family

ARPGs split into three families. Pick one, plus a secondary one when the campaign and the endgame disagree. A white pack that dies in 1 s is right for screen-clear and wrong for a build-puzzle.

| Family | Winning | Density | Power | Titles |
|---|---|---|---|---|
| Screen-clear | Trash pops, and bosses are a longer rare | XP per walkable space, or per hour | Sets, aspects, paragon, timed ladders | D3 Reaper of Souls, Greater Rifts; D4 after 1.1.1 |
| Kite | Space, immunities and recovery frames matter | Authored camps | Gear resists, immunities, synergies | D2 and D2R outdoors; Grim Dawn campaign camps |
| Build-puzzle | The kit is the encounter: a wrong damage type or a missing defence layer loses | Medium, or "juiced" maps | Conversion and resist reduction (GD); gems, tree and flasks (PoE); five skill trees (LE) | Grim Dawn, Path of Exile, Last Epoch |

An open-ended ladder (Greater Rifts, the Pit, juiced maps, monolith corruption) has no single "a rare dies in X s" until you name the ladder step.

## Pace

Pace comes from the attack's animation length plus a short command buffer. Defensive skills stay outside that lock. The test of a character belongs in its own playlist (a timed rift, a pinnacle boss), not in the outdoor trash loop [O: Mosqueira GDC 2015, Cheng 2020].

## Pipeline

Copy one row. A mix of D2's single percent pool, PoE's "more" multipliers and D4's buckets is a game none of these studios shipped.

| Game | Outgoing | Crit | Armour | Resist |
|---|---|---|---|---|
| D2, D2R | base, then ethereal, weapon ED, flat, one % pool, ×2 physical crit, then conversion [C] | One 2× on physical | Defence is chance to be hit, not reduction | Linear %; 75% cap, 95% max; players 50% physical cap |
| D3 | weapon DPS × (1 + main stat ÷ 100) × (1 + crit chance × crit damage) × attack speed [C] | Expected value on the sheet | `A ÷ (A + 50 × monster level)` [C] | `R ÷ (R + 5 × monster level)` [C] |
| D4, Season 2 on | Additive +damage; the base status multipliers stay multiplicative [O] | ×1.5 base; extra crit damage adds | Rating against level | Additive, capped |
| Grim Dawn | Flat against %; conversion once, before % [O] | Hit-chance tiers 1.1× to 1.5× [O] | Subtracted up to a location roll, × 70% absorb [O] | % before armour; three resist-reduction families |
| Path of Exile 1 | (base + added) × (1 + sum of increased) × each more [C] | 150% base | Hit-relative, 90% cap [C]; check PoE 1 against PoE 2 before you copy the constant | Linear |
| Last Epoch | (base + added) × increased × each more [O] | 200% base | Against area level, 85% cap [O] | 75% cap; penetration after the cap |

**Item budget:** a hard prefix and suffix ceiling (3 + 3 in D2 and PoE, 2 + 2 in Last Epoch [C]), plus one named special layer (a legendary power, an aspect, a unique). If the special layer dwarfs the affixes, cut the layer.

## Starting budgets [H]

No studio has published TTK seconds per rarity for any of these games. The only designer clock is Cheng's 3–5 s to die under committed damage [O]. Copy only your family's column.

| Clock | Screen-clear | Kite | Build-puzzle |
|---|---|---|---|
| TTD, glass build caught | 3–5 s | 3–5 s if trapped | 3–8 s |
| TTD, tank build standing | 6–12 s | longer if kiting is the fantasy | 6–12 s |
| Chaff TTK | 0.3–1.5 s | 2–6 s | 2–8 s |
| Champion or magic pack | 2–6 s | 6–15 s | 8–20 s |
| Rare, with its minions | 8–20 s | 12–30 s | 15–35 s |
| Act or pinnacle boss | 30–90 s, set apart from trash | 45–180 s | 45–120 s |

A damage-over-time kit uses time to apply plus time to expire, not the chaff column.

## Sustain

| Gate | Example numbers | Failure if it's missing |
|---|---|---|
| Cooldown potion | D3: 60% life, 30 s [O]; Grim Dawn tonic: 12 s [O] | D2 belt spam: TTD never runs out |
| Kill-fed charges | PoE flasks refill from kills by rarity [C]; D3 elite and minion globes 15% after 2.1.0 [O] | A long boss with no adds starves the heal |
| Capped leech | PoE: 20% of max life a second in total, 2% a second per instance, each instance capped at 10% of max life [C] | Instant leech lets a player stand still against a lone boss |
| Decaying shield | Last Epoch ward decays toward 0 within seconds [C] | A second health bar with no gate |

The skill resource is a short buffer, refilled by the attack that deals damage. A generator and a spender beat eight buttons [O: Wilson, D4 1.1.1 notes].

## Encounters

| Role | Job |
|---|---|
| Chaff | Dies fast, fills space, feeds globes, flasks and XP |
| Pressure | High damage; makes the player move |
| Tank | Eats time, or a damage type |
| Pack support | Makes the chaff dangerous (D3 Horde, Avenger, Health Link) |
| Disruptor | Stops, pulls, blocks or reflects |
| Spice | One large or fast body in a soup of whites |
| Boss | Telegraphs and unique loot; a longer rare |

- **The mix (Joe Shely, D3 [O]):** some things to avoid, a healthy chunk of basic attackers, and a little spice. Too many monsters that change the player's behaviour at once is a mess.
- **One rule on combinations:** D2 skips a resist bonus that would make a third immunity [O]; D3 allows one strong CC and one defensive affix [C]; Grim Dawn and Last Epoch author their champion kits by hand [O].
- **Affixes that only add stats** (extra health, vampiric) are the ones studios later remove. Affixes that change behaviour stay.

## Failures that shipped

| Failure | Fix |
|---|---|
| Crit or dodge chance past 100% turns into a flat multiplier or immunity | Cap below 1.0, or give the overflow a job (core.md, "Chance stats") |
| Exponential enemy HP against gear-only player life walls the deep game (D3 Inferno, D4's Pit until 1.4.3) | Change the curve's shape past the playtested levels, or move the test into a timed ladder |
| Every defence layer at full strength (PoE's dodge stack before 3.16) | One main layer and a partial second one |
| Raid-hard trash in the outdoor loop (D3 Inferno) | Farm efficiency outdoors; test the character in its own playlist |
| HP as the only elite lever (D4 at launch) | Density, affixes, ability bounds |
| Density until only area damage survives (D3 1.0.8) | A middle band, with high density kept in a rift |
| Rare spam the player can't read (PoE Ultimatum, per Chris Wilson of GGG) | Named kits and affix category caps |

## Sources

[Mosqueira, GDC 2015](https://www.purediablo.com/josh-mosqueira-diablo-3-presentation-gdc-2015) · [Cheng, GDC 2013 transcript](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript) · [Cheng Q&A, 2020](https://www.wowhead.com/news/wyatt-cheng-q-a-about-diablo-iii-development-inferno-difficulty-talismans-rmah-327085) · [D4 Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood) · [Grim Dawn combat guide](https://www.grimdawn.com/guide/gameplay/combat/) · [Last Epoch: Increased, Added and More](https://support.lastepoch.com/hc/en-us/articles/46361876714907-Increased-Added-and-More) · [GGG leech manifesto](https://www.pathofexile.com/forum/view-thread/1274806) · [PoE 3.16 defences](https://www.pathofexile.com/forum/view-thread/3185101) · [Engaging Monsters (Shely)](https://news.blizzard.com/en-gb/article/20324404/developer-chronicles-engaging-monsters) · [D3 patch 2.1.0](https://news.blizzard.com/en-us/article/15487814/patch-2-1-0-now-live). The rest are in the research folder. The D4 rows date from 2023–2025 seasons: check the current season before you rely on one.
