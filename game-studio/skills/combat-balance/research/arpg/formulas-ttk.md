# ARPG combat damage formulas and TTK budgets

Scope: Diablo II / D2R, Diablo III, Diablo IV, Grim Dawn (Titan Quest only as ancestry), Path of Exile, Last Epoch. WoW is contrast only.

Epistemic rules used here: formulas are marked **verified** when they come from official blogs/support, game tables, or reconstructed engine source. Community-spaded but widely consistent formulas are marked **community-spaded**. Designer or theorycrafter times are **starting budgets, not truth**. No per-rarity TTK table in this file is a published designer target unless a citation says so.

---

## What is the exact or best-documented damage formula for each game (order of operations: base, +%, conversion, crit, resist, armor, DR)?

### Takeaway

These six games do not share one damage pipeline. D2 and Grim Dawn are engine-order games with conversion after or before % bonuses depending on source; D3/D4 use character-sheet buckets that Blizzard has rewritten in live patches; PoE and Last Epoch document additive "increased" vs multiplicative "more," with conversion restricted to specific steps. Incoming mitigation is a separate pipeline in every title.

### Cited Findings

**Diablo II / D2R (verified from 1.10 engine reconstruction + D2R tables, build 3.3.93847 / Reign of the Warlock)**

- Outgoing physical hit order, as executed in `SUnitDmg.cpp` and restated from Amazon Basin attacker lists: (1) weapon base roll; (2) ethereal +50%; (3) on-weapon Enhanced Damage, floored; (4) +min/+max and "Adds X–Y"; (5) flat "+X to Damage"; (6) one off-weapon % pool (Str/Dex weapon bonus, auras, skill +% Damage, mastery, vs-demon/undead, off-weapon ED), floored per stat share, pool clamped at −90% before off-weapon ED; (7) Deadly Strike / Critical Strike / mastery crit doubles **physical only**, first success wins; (8) added elemental; (9) physical-to-element conversion **after** the crit roll; (10) skill +% is **not** a later multiplier — it is already in step 6; (11) monster `monstats.txt Crit` (5 on most rows) can then double **all** damage types; (12) `SrcDam/128` then `difficultylevels.txt` PvP/merc cuts. Compact form: `hit = (⌊base × eth × (1 + weapon ED)⌋ + flat) × (1 + max(−0.9, skill% + aura% + stat + mastery + vs-type) + off-weapon ED) × SrcDam/128 × (2 if critical)`. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage) (updated 2026; cites D2MOO 1.10 and D2R tables 3.3.93847)
- Skill +% and aura +% are additive with Strength/Dexterity and off-weapon ED. A Grief Phase Blade example on that page: 400 flat × (1 + 2.0 Str + 0.6 off-weapon ED) = 1,440, not a later separate skill multiplier. Zeal 20's +96% joins the same pool. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage)
- Crushing Blow and Open Wounds sit **beside** the hit chain, not inside it. CB removes a fraction of current life before the hit (melee 1/4, ranged 1/8; half that vs act bosses/super uniques; 1/10 and 1/20 vs players/mercs; monster CB further × (players+1)/2). Open Wounds is an 8-second (200-frame) bleed that ignores resistance. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage)
- After the hit, target physical resistance (`ResDm` / player PDR) applies as a percent; immunes at 100%+ take nothing until broken. PvP multiplies the whole chain by 17%. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage); [d2r.org, Physical Damage Reduction](https://d2r.org/mechanics/physical-damage-reduction)
- Elemental incoming: `damage × (1 − resist/100)`; 100%+ is immunity; −100% resist doubles damage. Immunity-breaking curses/Conviction/Lower Resist apply at 1/5 while the target started immune. Sunder charms (D2R ladder) set the immune resist to 95%, after which most pierce is 1/5. — [DiabloBytes resistance calculator](https://diablobytes.com/tools/resistance-calculator/)

**Diablo III (community-spaded 2012–2013; consistent across contemporaneous forums)**

- Character-sheet damage for a 100% weapon-damage attack was published as: weapon DPS (avg weapon damage × weapon APS, including on-weapon IAS) × (1 + primary/100) × (1 + crit chance × crit damage) × off-weapon IAS, times passive skill boosts. Stack Exchange restated an expanded form including min/max bonuses and weapon-damage multipliers. — [MMO-Champion, Diablo 3 Stat Mechanics](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics) (2012); [Gaming Stack Exchange, D3 rule system](https://gaming.stackexchange.com/questions/69996/what-rule-system-does-diablo-iii-use/)
- Incoming mitigation is multiplicative across layers: `remaining = (1 − armor DR) × (1 − resist DR) × (1 − other DR)`. Dodge is a miss; block subtracts block amount after mitigation. Official forum explanation used the same multiplicative identity. — [MMO-Champion, Diablo 3 Stat Mechanics](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics); [US D3 forums, Damage Calculation](https://us.forums.blizzard.com/en/d3/t/damage-calculation/9166)
- Armor DR (all damage types): `Armor / (Armor + 50 × monster level)`. Elemental DR: `Resistance / (Resistance + 5 × monster level)`. — [MMO-Champion, Diablo 3 Stat Mechanics](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics); [Gaming Stack Exchange](https://gaming.stackexchange.com/questions/69996/what-rule-system-does-diablo-iii-use/)
- APS: `base weapon APS × (1 + dual-wield bonus + other IAS)`. Weapon tooltip DPS is average damage × attack speed. — [US D3 forums, Primer on Attack Speed](https://us.forums.blizzard.com/en/d3/t/primer-on-attack-speed/1675); [MMO-Champion](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics)

**Diablo IV (official; the live formula has been rewritten at least twice)**

- Launch / Season of the Malignant: elemental resists were **inverse multiplicative** (20% then another 20% → 36%), **no hard cap**. Armor reduced physical **and** all elemental damage, which official design said made armor outperform resists. Crit / Vulnerable / Overpower sat in **separate multiplicative buckets**, so critting a Vulnerable target multiplied the full bonuses together. Overpower chance was stated as a fixed 3%. — [Blizzard, Master your Power in Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood) (2023, Season 2 / patch 1.2)
- Season of Blood (2023-10-17): resists became **additive**, base cap **70%**, raisable to hard cap **85%**. Armor **physical only**. Damage-bucket rewrite: only the **base** status multipliers stay multiplicative — Vulnerable **×20%**, Critical Strike Damage **×50%**, Overpower **×50%** — and further +% in those categories is additive with other +damage. Official example: (1 + 0.18 additive Vulnerable) × (1 + 0.20 base Vulnerable) − 1 = **41.6%** displayed Vulnerable bonus. Blizzard stated monster HP/damage were retuned so kill times should stay "about just as quickly." — [Blizzard, Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood)
- Season 11 / patch 2.5.0 (announced for 2025–2026 PTR; permanent systems): Armor and Resistances become **rating systems with diminishing returns**. Armor again reduces **all** damage (physical and non-physical). A new **Physical Resistance** is added. Torment armor/resist **penalties removed**. Many DR skills/Paragon nodes convert to multiplicative armor or all-resist. New **Toughness** stat = raw damage of each type you can absorb after all mitigation. — [Blizzard, Sanctuary Ignites with Itemization & Systems Changes](https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes) (Season 11 / 2.5.0)
- The Season 11 blog does **not** publish the rating-to-% equation. Do not treat D3's `Armor/(Armor+50×mlvl)` as confirmed for D4 S11.

**Grim Dawn (official combat guide; grimdawn.info cites Game.dll 1.3.0.6)**

- Outgoing: flat damage on gear applies only to weapon attacks and to skills that have a **% Weapon Damage** component. Percent damage of a type scales all damage of that type. Elemental flat splits 1/3 fire/ice/lightning; % Elemental is **full value to all three**. — [Crate, Official Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- Conversion order (official): Base Skill → Skill Modifiers → Skill/Transmuter conversion → Global conversion on gear/buffs → % damage on gear/auras/passives. Conversion applies **once**; no double-convert. Skill conversion happens **before** % bonuses, so the new type gets the % of the new type. Global conversion also happens **before** % bonuses. — [Crate, Official Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- Incoming order of defense (official): Fumble / Dodge / Projectile Deflection → OA vs DA hit roll → Shield block → % Reduced Damage from Monster Types → **Resistances** → **Armor** → flat Reduced Damage from Monster Types → % Damage Absorption → flat Damage Absorption. — [Crate, Official Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- Armor (physical only; location-rolled): Head 15%, Shoulders 15%, Torso 26%, Arms 12%, Legs 20%, Feet 12%. Default armor absorption **70%**. Remainder after physical resist: `prevented = min(D, A) × S/100`, `S = min(100, 70 + 70 × m/100)` in grimdawn.info's 1.3.0.6 restatement; official examples: 100 dmg vs 50 armor → 65 taken; 100 vs 124 armor → 30 taken; 100 vs 124 with +20% absorption (70×1.2=84%) → 16 taken. Damage above armor value is **unmitigated**. This location-armor model is Titan Quest ancestry. — [Crate, Official Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/); [grimdawn.info armor formulas](https://grimdawn.info/mechanics/armor?lang=en) (cites Game.dll 1.3.0.6, official guide)

**Path of Exile (wiki / PoEDB; GGG-forum-backed armor formula)**

- Outgoing (wiki compact form): `(Base + Added) × Increased × More × Hit_Rate × crit expectation`. All "increased/reduced" are one additive pool; each "more/less" is its own multiplier. Converted damage benefits from both old and new types. — [poewiki.net, Damage](http://poewiki.net/wiki/Damage)
- Incoming order (PoEDB): initial flat → conversion / "added as" → global increased then more → crit roll (default ×150%) → evasion/dodge → damage **shift** (taken as another type; not conversion) → mitigation (resists for ele/chaos; armour + additional phys DR, 90% cap) → damage-taken mods (flat, then increased/reduced, then more/less) → block → aegis/guard/ward/ES/MoM/life. — [PoEDB, Receiving damage](https://poedb.tw/Receiving_damage)
- Armour relative DR: `DR = A / (A + 5 × D_raw)`, applied only to physical hits, folded into "% additional Physical Damage Reduction when Hit," **capped at 90%**. Rule of thumb: armour = 5× hit for 50% DR; never prevents more than A/5 absolute. Cited to official forum posts (Malice 2011; later wiki math). — [PoE Wiki, Armour](https://pathofexile.fandom.com/wiki/Armour)

**Last Epoch (official support 2026 + wiki offensive math; wiki defense section is stale)**

- Modifier categories (official): added sources sum; increased/reduced sum then multiply; each more/less multiplies separately. Official numeric example: added 5+2+3=10; increased 5%+30%+10% → 1.45; 10×1.45=14.5; then ×1.05×1.30×1.10 = **21.77** (not 21.03 if mores were added first). — [EHG Support, Increased, Added, and More](https://support.lastepoch.com/hc/en-us/articles/46361876714907-Increased-Added-and-More) (updated 2026-02-12)
- Official outgoing shape: base (skill-tree only) + (added × added-damage effectiveness), then increased, then more. Untyped added inherits the skill's current base type after conversion. Conversion does **not** retarget already-typed added (e.g. "+5 Melee Fire"). — [EHG Support, Base Damage](https://support.lastepoch.com/hc/en-us/articles/46361875625115-Base-Damage); [EHG Support, Damage Conversion](https://support.lastepoch.com/hc/en-us/articles/46361870709787-Damage-Conversion)
- Wiki offensive formula (aligns with the support pages): `Total Base = (Base × base multipliers × Crit Mult) + (Added × Ade)`; then `(1+local inc) × (1+global inc) × TotalBase × each more/less`; then randomize **±25%**. Crit multiplies **base**, not added. — [Last Epoch Wiki, Combat Calculations](https://lastepoch.fandom.com/wiki/Combat_Calculations)
- Incoming (current official, 2026): Armor mitigates **hits only**, not DoT; resist applies to all damage including DoT; resist is 1:1 percent; armor % depends on armor `x` and area level `a`, hard-capped 85%, and is **70% as effective vs non-physical**. The algebraic armor equation is an **image** on the official page and was **not extractable as text** in this research pass. — [EHG Support, Armor](https://support.lastepoch.com/hc/en-us/articles/46361891210651-Armor) (updated 2026-07-13); [EHG Support, Resistances](https://support.lastepoch.com/hc/en-us/articles/46361885661851-Resistances) (updated 2026-07-14)
- Community consensus (2023 forum, including Llama8): distinct DR sources (armor, resist, endurance, glancing, etc.) are **multiplicative**; order among pure % DR does not matter. Example: 10%, 25%, 30% → `0.9×0.75×0.7 = 0.4725` remaining. — [Last Epoch forums, How damage mitigation works](https://forum.lastepoch.com/t/how-damage-mitigation-works/59952) (2023)
- **Conflict / stale page:** the Last Epoch Wiki "Defensive Calculations" section still publishes a **Protection vs Max Health + Ward** formula. That matches the **pre-overhaul** system EHG replaced (protections → 75% resists + area-scaled armor). Treat wiki defense math as historical unless re-verified against 1.x live. — [Last Epoch Wiki, Combat Calculations](https://lastepoch.fandom.com/wiki/Combat_Calculations); [EHG, Overhauling Defenses](https://forum.lastepoch.com/t/overhauling-defenses-in-last-epoch/25081)

### Inferences

- "Armor" is not a portable word. In D2 it is mostly **to-hit defense**, not DR. In D3/D4/LE it is a **rating → % DR**. In Grim Dawn it is **subtractive up to a location value × absorption**. In PoE it is **hit-size-relative** (`A/(A+5D)`).
- The highest-leverage order-of-operations mistakes when porting formulas are: treating D2 skill +% as a later more-multiplier; converting after % in Grim Dawn (officially before); letting PoE/LE "increased" stack as more; treating D4 Season 2 and Season 11 as the same game.

### Gaps

- No single official closed-form D4 S11 rating equation was published in the Season 11 systems blog.
- Last Epoch's official armor **equation** exists as an image on the support article; this pass could not transcribe `f(x, a)`.
- Grim Dawn official guide does not publish a compact outgoing DPS equation comparable to D2's `SUnitDmg` chain.
- D3 formulas above are **community-spaded** from 2012–2013; later RoS/set-era skill multipliers and "damage vs elites" layers are not fully specified in those threads.

---

## How do armor and resistance work (subtractive, % reduction, diminishing returns, caps, penetration / resist reduction)?

### Takeaway

Four distinct models are in live use: (1) D2-style linear % resist with hard caps and a separate immunity break rule; (2) D3/D4/LE rating-vs-level diminishing % DR; (3) PoE hit-relative armour plus linear resists; (4) Grim Dawn subtractive location armour after linear resists. Caps, pierce, and "overcap meaning" are not interchangeable.

### Cited Findings

**Diablo II**

- Player **Defense Rating** feeds **chance to hit**, not damage taken. Hit chance: `⌊100 × AR/(AR+Def)⌋` then `⌊2 × alvl × that / (alvl+dlvl)⌋`, clamped **5–95%**. — [d2r.org, Attack Rating](https://d2r.org/mechanics/attack-rating) (cites D2MOO `SUNITDMG_IsHitSuccessful`)
- Incoming physical: flat "Damage Reduced by X" first, then "% Physical Damage Received Reduced" (PDR). Player/merc PDR **capped at 50%**. Points above 50% exist to soak Amplify (−100%), Decrepify (−50%), and Bone Break sunder penalties. Monsters have **no PDR cap**; 100%+ is physical immune. Amp/Decrep vs an already-immune monster apply at **1/5** (−20 / −10) until sunder. — [d2r.org, Physical Damage Reduction](https://d2r.org/mechanics/physical-damage-reduction); [D2Runewizard, How Is Damage Reduction Calculated](https://d2runewizard.com/articles/mechanics/damage-reduction); [PureDiablo, Absorb](https://www.purediablo.com/diablo-2/diablo-2-absorb)
- Elemental/poison resists: linear %, **75% cap**, +max resist items/auras up to **95%**. Magic resist same 75% idea, almost no +max. Absorb (% then flat) heals as it reduces; % absorb **capped 40%** (community/guide restatement). — [D2Runewizard](https://d2runewizard.com/articles/mechanics/damage-reduction); [DiabloBytes](https://diablobytes.com/tools/resistance-calculator/)
- −enemy resist / Cold Mastery / facets do **nothing** while the target is still immune; after a break they apply at full (Cold Mastery 1/5 if the break was via curse/Conviction/sunder, per DiabloBytes). — [DiabloBytes](https://diablobytes.com/tools/resistance-calculator/)

**Diablo III**

- Armor and resist are **asymptotic ratings vs monster level**, never a hard 75% style cap in the 2012 writeups. Armor applies to **all** damage. Layers multiply. Dexterity dodge itself has **bracketed diminishing returns** (0.1% / 0.025% / 0.02% / 0.01% per point in successive Dex bands). — [MMO-Champion, Diablo 3 Stat Mechanics](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics)

**Diablo IV**

- Launch–S1: inverse-multiplicative uncapped resists; armor ate physical **and** elemental. Official post-mortem: armor "outperformed individual elemental resistance." — [Blizzard, Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood) (2023)
- S2–S10 era: additive resists, **70% / 85%** caps; armor physical-only. Each extra resist % is worth **more** effective life as you approach the cap (explicit official example: 60→65 fire is worth more than 20→25). Design intent: a solvable puzzle that is done around **level 80** at the 70% base cap. — [Blizzard, Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood)
- S11 announced return to **rating + diminishing returns**, armor vs **all** damage, new Physical Resistance, Torment penalties removed, Toughness as the player-facing effective-HP readout. No published `f(armor, difficulty)` in that blog. — [Blizzard, Season 11 systems](https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes)

**Grim Dawn**

- Resists are a **percentage layer before armor**. Armor then subtracts up to `absorption × min(hit, location armor)` from **physical only**. Absorption default 70%; % absorption bonuses scale the 70% (official: 70% × 1.2 = 84%), they do not add 20 points onto 70. — [Crate Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- Resist reduction has **three non-equivalent families** (wiki compilation from official wording): (1) "−X% [type] Resistance" — stacks additively, can go below 0; (2) "X% Reduced target's [type] Resistance" — highest only, multiplicative, cannot go below 0 (Viper / Ultos historically); (3) "X Reduced target's Resistances" — flat, highest only, can go below 0. — [Grim Dawn Wiki, Game Mechanics](https://grimdawn.miraheze.org/wiki/Game_Mechanics)

**Path of Exile**

- Resists: `taken = (1 − Resistance) × dmg`. Negative resist increases taken 1:1. Official-wiki example: −60% vs 75% is a **6.4×** taken ratio. — [PoE Wiki, Resistance](https://pathofexile.fandom.com/wiki/Resistance)
- Armour: diminishing vs **hit size**, 90% phys-DR cap, no effect on DoT (bleed snapshots the **post-armour** hit). Additional phys DR (endurance charges, Basalt, etc.) sums with armour's contribution into that 90% cap. — [PoE Wiki, Armour](https://pathofexile.fandom.com/wiki/Armour); [PoEDB, Receiving damage](https://poedb.tw/Receiving_damage)
- Penetration / exposure reduce enemy resist **after** their resist is calculated; they are not armour.

**Last Epoch**

- Current official resist: 10% resist = 10% less of that type; **cap 75%**; can go negative (each −1% = +1% taken); overcap exists **only** to absorb shred/Shock/Marked for Death. Shock is −2% lightning per stack. **Penetration applies after the 75% cap.** — [EHG Support, Resistances](https://support.lastepoch.com/hc/en-us/articles/46361885661851-Resistances) (2026)
- Developer/community statement on enemy pierce (beta 0.8.3 era, still the cited design): enemies gain **1% penetration per level up to 75**. Extra player resist above 75% does **not** beat that pierce. Purpose stated: being 25% under cap costs 25% more damage taken, not 100% more. — [Last Epoch forums, Trasochi on 0.8.3c](https://forum.lastepoch.com/t/beta-0-8-3c-patch-notes/43946?page=2) (2021)
- Armor: hits only, area-level diluted, **85% cap**, 70% effectiveness vs non-physical. — [EHG Support, Armor](https://support.lastepoch.com/hc/en-us/articles/46361891210651-Armor)
- Historical (do not use for current builds): EHG's defense overhaul blog described armor as replacing Glancing Blow's role, plus a **+25% armor effectiveness below a health threshold** of `30 + 3 × area level` to reduce one-shots. Confirm whether that threshold still exists before treating it as live. — [EHG, Overhauling Defenses](https://forum.lastepoch.com/t/overhauling-defenses-in-last-epoch/25081)
- Community planner observation (not an official equation): a 2024 thread reported **~55,820–55,965 armor** reaching the displayed 85% cap in Last Epoch Tools (area level not stated in the post). Treat as **community/planner estimate**. — [Last Epoch forums, armor DR cap](https://forum.lastepoch.com/t/so-i-wondered-if-you-can-reach-the-armor-dr-cap/74270) (2024)

### Inferences

- Hard caps (D2 75/50, D4 S2 70/85, LE 75/85, PoE 90 phys DR) create a **solved-then-ignore** resist puzzle. Rating systems (D3, D4 launch, D4 S11, PoE armour, LE armor) never finish; they are always "more rating vs this content's level or hit size."
- Pierce-after-cap (LE) is a different design from D2's immunity wall. LE deliberately makes being slightly under cap cheap; D2 makes 99 vs 100 a binary.

### Gaps

- Official numeric **player resistance cap** for Grim Dawn is **not** stated in the fetched combat guide. Community/wiki discussion assumes an 80% display cap (Titan Quest lineage) but that number is **not verified here**.
- D4 launch and S11 rating constants (`k` in `armor/(armor+k·level)`) were not found in official posts.
- Last Epoch live armor algebra `f(x,a)` was not recovered as text.
- Whether LE's "armor +25% below threshold" from the overhaul blog is still in 1.x live is unconfirmed in the 2026 support articles (those articles do not mention it).

---

## How does crit work (chance cap, multiplier, over-cap behavior)?

### Takeaway

Crit is five different systems: D2 exclusive 2× physical; D3 expected-value sheet stat; D4 status with a fixed ×1.5 after S2 plus additive extras; Grim Dawn OA/DA **tiered** 1.1–1.5×; PoE 1.5× base with an accuracy confirmation; Last Epoch 2.0× base that multiplies base but not added, with no technical chance cap.

### Cited Findings

**Diablo II**

- Deadly Strike, Critical Strike, and mastery crit **do not stack**. Engine order: mastery crit → Critical Strike → Deadly Strike; first success doubles **physical** only. Combined chance with two sources: `1 − (1−DS)(1−CS)`. Converted physical (Berserk, Fire Arrow, etc.) is converted **after** the roll, so it **is** doubled. Added elemental on the weapon is **not**. Crushing Blow is never doubled. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage)
- Most monsters have `monstats Crit = 5`; that roll is **independent** and doubles **all** damage types, so a player crit + monster crit can **quadruple** physical. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage)
- No "crit damage +" multiplier exists as a player stat in this chain; the multiplier is **exactly 2×**.

**Diablo III**

- Sheet uses expected value `1 + critChance × critDamage` as a single multiplier on weapon DPS (community-spaded). — [MMO-Champion](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics); [Gaming Stack Exchange](https://gaming.stackexchange.com/questions/69996/what-rule-system-does-diablo-iii-use/)
- No official hard cap was found in those 2012 writeups. Treat 100% as the practical cap unless a later RoS/set note is cited.

**Diablo IV**

- Pre-S2: Crit Damage was a **full multiplicative bucket** with Vulnerable (and others). Official reason the meta collapsed onto crit+vuln. — [Blizzard, Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood) (2023)
- S2 onward: a crit **always** applies a **×50%** (i.e. 1.5×) baseline; further +Critical Strike Damage is **additive** with other +damage. Vulnerable baseline ×20%; Overpower baseline up to ×50%. Overpower also gained +2% per 1% of Base Life in Fortify and per 1% bonus life above Base Life (Mobalytics restatement of the developer note). — [Blizzard, Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood); [Mobalytics, Damage Buckets S2](https://mobalytics.gg/diablo-4/guides/damage-buckets-deep-dive)
- Official chance cap / over-cap conversion was **not** stated in the Season of Blood article.

**Grim Dawn**

- Crit is **not** a separate % stat. Official PTH:

  `PTH = ((((OA / ((DA/3.5) + OA)) × 300) × 0.3) + (((((OA × 3.25) + 10000) − (DA × 3.25)) / 100) × 0.7)) − 50`

  Floor **55** PTH (never below 55% hit). Below 70 PTH, landed hits deal `PTH/70` damage. Crit tiers: **90 → 1.1×**, **105 → 1.2×**, **120 → 1.3×**, **130 → 1.4×**, **135 → 1.5×** (official max). At PTH 100+ you cannot miss; over-135 does not raise the multiplier, it only makes high tiers more reliable. Gear/skill +% crit damage adds on top of these tier multipliers (wiki; confirm vs live). — [Crate Combat Guide, OA vs DA](https://www.grimdawn.com/guide/gameplay/combat/)
- **Wiki conflict:** some wiki mirrors still say max crit **×3.5** or use a different PTH algebra / thresholds (75 floor, 60 min). Prefer the **official guide** (max **×1.5**, floor 55, thresholds 70/90/105/120/130/135). — [Grim Dawn Fandom, Game Mechanics](https://grimdawn.fandom.com/wiki/Game_Mechanics) vs [Crate Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)

**Path of Exile**

- Default player crit multiplier **150%**. `CritDamage = Damage × (1.50 + additional crit multi)`. Applies to **all** damage types on the hit. Ailments use a separate 150% ailment crit multi unless Perfect Agony. — [PoE Wiki, Critical strike](https://pathofexile.fandom.com/wiki/Critical_strike)
- Crit is rolled **once per action**, not per target. Attacks also need a **second accuracy check** to confirm the crit; failure → normal hit. — [PoE Wiki, Critical strike](https://pathofexile.fandom.com/wiki/Critical_strike)
- Receiving-damage order places the crit roll after increased/more and before mitigation. — [PoEDB, Receiving damage](https://poedb.tw/Receiving_damage)

**Last Epoch**

- Default crit multiplier **200%**. Crit multi is multiplicative with other modifiers. Official: `+1%` crit chance on a 5% base → 6%; `1% increased` → 5.05%; both → 6.06%. — [EHG Support, Understanding Critical Damage](https://support.lastepoch.com/hc/en-us/articles/46363283610523-Understanding-Critical-Damage) (updated 2026-02-12)
- **No technical chance cap**; "most builds gain no benefit from going above 100%, so that is commonly referred to as the Crit cap." Crit Avoidance **is** capped at 100%. — [EHG Support, Understanding Critical Damage](https://support.lastepoch.com/hc/en-us/articles/46363283610523-Understanding-Critical-Damage)
- DoT from a critting hit does **not** inherit crit. DoTs cannot crit. — [EHG Support, Understanding Critical Damage](https://support.lastepoch.com/hc/en-us/articles/46363283610523-Understanding-Critical-Damage)
- Wiki: crit multi applies to **base**, then added is attached. — [Last Epoch Wiki, Combat Calculations](https://lastepoch.fandom.com/wiki/Combat_Calculations)

### Inferences

- Over-cap is only "designed" in Grim Dawn (PTH>135 buys reliability, not a bigger max multi) and Last Epoch (explicitly unused unless a unique spends excess chance). D2 over-cap of DS+CS is **not** waste — sources roll independently until one hits.
- Importing a WoW-style 2.0× + rating crit table into an ARPG that already has Vulnerable/Overpower/PTH tiers will double-count spike.

### Gaps

- D3 and D4 official **crit chance caps** and over-cap behavior were not found in the official posts fetched.
- Whether Grim Dawn +% crit damage adds to 1.5 or multiplies the tier is not specified in the official guide paragraph.
- PoE extra-crit / "lucky crits" / impale-on-crit side systems are out of scope of the pages fetched.

---

## What TTK/TTD numbers have designers or reliable theorycrafters published per enemy tier? How did D3 and D4 launch vs later patches change TTK?

### Takeaway

The only designer time budget located in this pass is Wyatt Cheng's **3–5 second player time-to-die under heavy damage** for Diablo III (GDC 2013). It is a **starting TTD budget, not a TTK table**, and it is not broken out by white / magic / rare / unique / boss. No official per-rarity TTK bands were found for any of the six games. D3 launch TTK was "too long / brick wall" in Inferno; D4's documented combat-feel changes are qualitative (tanky launch, bucket compression at S2 with explicit "same kill speed," later density and boss-HP experiments).

### Cited Findings

**Designer TTD (starting budget, not truth)**

- Wyatt Cheng, GDC talk "Through the Grinder: Refining Diablo III's Game Systems" (talk 2013; PureDiablo transcript 2013): playtests converged on "**about 3–5 seconds to go from full health to death**" under heavy damage. Purpose: recognize danger → assess → react. Spiky two-shot deaths were called out as the failure mode (D2 potion-spam equilibrium). Healing and monster damage are "two sides of the same coin." — [PureDiablo transcript of Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript) (2013); [GDC Vault listing](https://www.gdcvault.com/play/1019008/Through-the-Grinder-Refining-Diablo)
- Same talk: they tried **WoW out-of-combat regen** and **FPS-style 3s-without-damage regen**. Both failed because Diablo combat is continuous and because "running in circles until you heal" is not the fantasy. Health globes shipped because they **limit healing so you can limit monster damage** and keep that 3–5s window. — [PureDiablo / Cheng](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- Wyatt Cheng, 2013 live-blog (community archive): argued that full→empty→full health swings destroy tactical combat, turn Monster Power into a binary one-shot gear check, and erase slow-drain affixes (e.g. Plagued). This is a **pacing essay**, not a new numeric budget. — [r/Diablo archive of Cheng's "Let's talk about combat"](https://www.reddit.com/r/Diablo/comments/1n3shk/wyatt_cheng_lets_talk_about_combat_cutting_down/) (2013)

**Diablo III launch vs later (qualitative; no official seconds-per-tier)**

- Josh Mosqueira, GDC 2015: launch Inferno was a **brick wall**; players "hitting a brick wall of difficulty," farming terracotta pots, repeating the same quest step. Team had "misunderstood player psychology": they built a hard, stingy D2-like curve; players wanted **efficient slaying + loot**. RoS / Adventure Mode / later patches were the correction. — [PureDiablo transcript, Mosqueira GDC 2015](https://www.purediablo.com/josh-mosqueira-diablo-3-presentation-gdc-2015)
- Cheng's own Flux note on the 2013 transcript: by live endgame, health globes/potions recede and survival becomes leech / LoH / skills — i.e. the 3–5s TTD budget was a **leveling/tactical** target that endgame power then ate. **Community commentary, not a Blizzard number.** — [PureDiablo / Cheng transcript commentary](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- Post-RoS Greater Rifts are a **player-chosen** difficulty slider. No official "white pack should die in X seconds at GR90" was found.

**Diablo IV launch vs later (qualitative; no official seconds-per-tier)**

- Season of Blood official: pre-S2 crit+vuln buckets made "the most effective way" to scale a single combo; S2 compressed that. Explicit TTK statement: "You can still kill the monsters you were killing before **about just as quickly**" because monsters were rebalanced down with player damage. That is a **hold-TTK-constant** patch, not a published band. — [Blizzard, Season of Blood](https://news.blizzard.com/en-us/article/24014289/master-your-power-in-season-of-blood) (2023)
- Season of the Malignant campfire / 1.1.1: Blizzard promised higher Nightmare Dungeon and Helltide **density**, faster 50–100, more surgical balance after the 1.1.0 backlash. Planned **boss health increases** for bosses over level 60 appeared in 1.1.1 notes; streamer Wudijo later claimed dungeon-boss HP **did not change in practice** (community measurement). — [Blizzard, Season of the Malignant Campfire](https://news.blizzard.com/en-us/article/23985148/catch-up-on-the-season-of-the-malignant-campfire-chat) (2023); [Gfinity report on Wudijo 1.1.1 testing](https://www.gfinityesports.com/article/diablo-4-streamer-claim-boss-health-buffs-no-change)
- Forum player claim (not a measurement): WW Barb boss TTK "5 min to 10+ min" if 1.1.1 boss HP landed. **Unverified player estimate.** — [US D4 forums, 1.1.1 boss life](https://us.forums.blizzard.com/en/d4/t/111-patch-increase-boss-life-nerf-barb-again/108710)
- Season 11 systems blog: monsters "more regularly dealt damage," packs group less, elites gain 20+ new affixes and inheriting minions, potions become 35% max-life instant heals with 4-charge base. This is a **TTD/heal** rewrite, not a TTK table. — [Blizzard, Season 11 systems](https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes)

**Other games**

- Grim Dawn official guide describes Hero/Boss **high resistance to % current life** damage, and location-armor one-shots if a slot is under-itemized. No TTK seconds. — [Crate Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- D2 Crushing Blow **is** a TTK mechanic (fraction of current life, halved vs bosses/SUs) but it is not a designer "boss should live 40s" budget. — [d2r.org, Dealing Physical Damage](https://d2r.org/mechanics/dealing-physical-damage)
- Last Epoch overhaul blog's one-shot threshold (`30 + 3 × area level`) is a **TTD spike** control, not a pack TTK. — [EHG, Overhauling Defenses](https://forum.lastepoch.com/t/overhauling-defenses-in-last-epoch/25081)

### Inferences

- If a new ARPG needs a number tomorrow, the only **designer-authored** time in this corpus is **3–5 s TTD under committed damage** (Cheng 2013). Use it as a **starting TTD budget**, then choose TTK by content role (trash vs rare vs boss) — those role splits were **not published**.
- D3 launch and D4 launch both show the same failure mode in opposite directions on the **fantasy vs efficiency** axis (Mosqueira: too hard/stingy; D4 S2 post: too much multiplicative player damage, compensated by holding TTK flat). Neither published a rarity table.
- Infinite-scaling endgames (D3 GRs, D4 Pit/Tower, PoE maps/Maven, LE empowered monos) make a single "rare TTK = Xs" **non-designable** without naming the difficulty slider.

### Gaps

- **No designer or reliable theorycrafter table was found** that assigns TTK/TTD seconds to white / magic / rare / unique / boss for D2, D3, D4, Grim Dawn, PoE, or Last Epoch.
- No official D4 launch "trash is too tanky" seconds; that narrative is widespread but was not pinned to a Blizzard number in this pass.
- No official D3 Inferno or GR TTK targets.
- No GGG / Crate / EHG combat-budget talks with numeric TTK were found in this pass.
- Academic essays on TTK as a balance metric were not located in the search window.

---

## What is the GCD / attack-rate / breakpoint system, and how does it pace combat?

### Takeaway

None of these ARPGs use a WoW global cooldown as the combat clock. D2 is a **25 Hz frame-breakpoint** game (FCR/IAS/FHR/FBR). D3 is continuous **APS**. PoE separates **attack/cast speed** (rate stats) from **action speed** (animation timescale) and uses **per-skill cooldowns**. Last Epoch uses cast/melee/throwing speed against a base animation duration. Grim Dawn uses attack/cast/move speed (slow is the named CC). D3's real "GCD equivalent" is **animation lock + command queue**, which Cheng designed explicitly.

### Cited Findings

**Diablo II — breakpoints (verified community tables, 25 fps)**

- The sim runs at **25 frames/second**. Attack, cast, hit recovery, and block can only shed **whole frames**. IAS/FCR/FHR/FBR do nothing until the next frame threshold ("breakpoint"). — [Diablo Wiki, Breakpoints](https://diablo2.diablowiki.net/Breakpoints)
- FCR examples (must **meet or exceed**; frames = cast animation length): Sorceress non-lightning 13/12/11/10/9/8/7 frames at **0 / 9 / 20 / 37 / 63 / 105 / 200** FCR; Sorc Lightning/Chain Lightning is a **slower table** (19 frames at 0, 9 frames at 194). Paladin/Necro human: 0/9/18/30/48/75/125. Amazon: 0/7/14/22/32/48/68/99/152. Skills with a 1.00s delay still pay **25 frames of delay** after the cast animation. — [Diablo Wiki, Breakpoints](https://diablo2.diablowiki.net/Breakpoints)
- FHR triggers when a hit deals **>1/12 of max life**; the character is locked in hit-stun until the recovery animation finishes (stun-lock). Sorceress FHR: 0/5/9/14/20/30/42/60/86/142/280 for 15→5 frames. — [Diablo Wiki, Breakpoints](https://diablo2.diablowiki.net/Breakpoints)
- IAS has **no universal table**; it depends on class, weapon class, WSM, and skill. Use a calculator. Fanaticism is a global rate buff on top. — [Diablo Wiki, Breakpoints](https://diablo2.diablowiki.net/Breakpoints)

**Diablo III — APS + command queue**

- Weapon DPS = average damage × weapon attack speed; off-weapon IAS multiplies APS. — [US D3 forums, Primer on Attack Speed](https://us.forums.blizzard.com/en/d3/t/primer-on-attack-speed/1675)
- Cheng GDC (command-input section, TOC): D3 spent a full system on **lost clicks, animation structure, interrupting powers, then a command queue** so the next skill fires when the current animation allows. That queue is the pacing device, not a 1.5s GCD. — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)

**Path of Exile — attack/cast speed vs action speed vs per-skill CD**

- Attack speed = attacks per second from the weapon, increased by attack-speed mods. Spells use cast speed. Dual wield: **10% more** attack speed. Frenzy charges: **4% increased** attack speed each. — [PoE Wiki, Attack speed](https://pathofexile.fandom.com/wiki/Attack_speed)
- **Action speed** scales animation playback (move, attack, cast, stun recovery) and is **multiplicative with** attack/cast/move speed, but it does **not** change the underlying attack/cast **stat** (brands that key off cast speed ignore action speed). — [PoE Wiki, Action speed](https://pathofexile.fandom.com/wiki/Action_speed)
- Cooldowns are **per skill**, reduced by Cooldown Recovery Rate as `CD / (1 + CDR%)` (wiki example: 6s with 50% CDR → 4s). No global cooldown. Stored uses recover sequentially. — [PoE Wiki, Cooldown](https://pathofexile.fandom.com/wiki/Cooldown)
- Community contrast: WoW GCD (~1.5s) would block a defensive if you had just pressed a builder; PoE flasks/defensives are not gated that way. — [r/pathofexile, "why doesn't PoE use GCD"](https://www.reddit.com/r/pathofexile/comments/3pxkzs/what_is_this_game_mechanic_called_and_why_doesnt/) (2015; player explanation, not GGG)

**Last Epoch**

- Wiki: `Attack/Cast Rate = (1 + Attack/Cast Speed) / Base Animation Duration`. Separate melee / throw / cast clocks. — [Last Epoch Wiki, Combat Calculations](https://lastepoch.fandom.com/wiki/Combat_Calculations)

**Grim Dawn**

- Official guide names Slow as reducing attack speed, cast speed, move speed, or a combination. Shield block has a **Block Recovery** lockout. Constitution out-of-combat regen requires **2.5s** without dealing or taking damage. Potions: health 12s CD, energy 25s CD. No GCD. Onslaught (Fangs of Asterkarn): each stack +15% damage on the next qualifying cooldown skill. — [Crate Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)

**Diablo IV**

- Season 11 potion: instant **35%** max life, base **4** charges, +1 charge every **30s**. Life on Hit returns with a "minor cooldown" so it does not scale with density. — [Blizzard, Season 11 systems](https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes)
- No official GCD or published APS equation was found in the official blogs fetched.

### Inferences

- ARPG pace is **animation length**, not a shared GCD. The design lever is "how many frames/seconds until the next decision," plus **recovery locks** (D2 FHR, GD block recovery, PoE stun action-speed).
- D2 breakpoints create **gear plateaus** (the extra 4 FCR between 105 and 200 does nothing). D3/PoE/LE continuous % speed does not.
- Cheng's command queue is the transferable "GCD-as-pace-setter" idea: a short, readable lock that still lets you **buffer** the next verb.

### Gaps

- D4 attack-speed formula (weapon APS × IAS? animation cancel rules?) not found in official posts fetched.
- D3 later-era APS caps / breakpoint-like animation cancel rules not covered by the 2012 primer.
- PoE 3.x+ specific action-speed floors on bosses (maven/eater) not pulled.

---

## What must NOT be imported from WoW vs what transfers?

### Takeaway

Blizzard's own Diablo designers already ran this experiment. WoW **threat tables**, **holy-trinity roles**, **out-of-combat regen as the heal model**, **soft potion diminishing returns**, and **1.5s GCDs on an 8-button rotation** were tried or explicitly contrasted and rejected for ARPG pacing. What did transfer: a **readable decision window** (Cheng's 3–5s TTD), **limiting healing to limit damage**, **animation-lock as a pace setter**, and **diminishing returns on stacked secondaries**.

### Cited Findings

**Do not import (designer-tested or structurally incompatible)**

- **WoW in/out-of-combat regen as primary heal.** Cheng: WoW has "monster, empty space, monster, empty space." Diablo does not. Monsters off-screen or behind geometry kept the player "in combat." Continuous ARPG contact made the mechanic fail. Lesson slide: "just because a mechanic works in one type of game doesn't mean you can port it." — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript) (2013)
- **Soft diminishing-return potions.** Cheng's first iteration (100/75/50/25% heal over 8s) produced **more** potion spam. "Diminishing returns or soft limits aren't always a good idea, particularly when you're in a fast-paced combat situation." — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- **FPS-style hide-to-heal.** Induced "chicken with its head cut off" kiting; not the Diablo fantasy. — [PureDiablo / Cheng GCD](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- **Unlimited belt potion spam (D2) as the heal model.** Cheng: devalues DR, debuffs, and CC. — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- **WoW GCD (~1.5s) gating all verbs.** PoE players' contrast: a GCD after a builder can deny a defensive; ARPGs keep flasks/interrupts off a global clock. This is **player analysis**, not a GGG manifesto. — [r/pathofexile](https://www.reddit.com/r/pathofexile/comments/3pxkzs/what_is_this_game_mechanic_called_and_why_doesnt/) (2015)
- **Tank/healer/DPS threat tables and 8–10 button raid rotations as the default ARPG loop.** Game-design thread (not a studio doc): ARPGs "wipe waves with giant AoE"; a holy trinity "would never work" at that pace; suggested CC / clear / assassin instead of tank/heal/dps. — [r/gamedesign](https://www.reddit.com/r/gamedesign/comments/hfa3bk/combining_game_mechanics_arpg_diablo_and_mmo/) (2020; opinion)
- Mosqueira GDC 2015: launch D3's dogmatic **D2 structure** (repeat campaign difficulties, stingy loot, AH) failed; the correction was **efficiency of slaying**, Adventure Mode, and loot fantasy — not an MMO rotation. — [PureDiablo / Mosqueira GDC 2015](https://www.purediablo.com/josh-mosqueira-diablo-3-presentation-gdc-2015)

**Does transfer (with the D3/D4 citations attached)**

- **TTD as a reaction window (starting budget 3–5s under heavy damage).** Cheng; pair it with limited healing. Not a trash-TTK. — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- **Limit healing to limit incoming damage** so CC/DR/positioning have a canvas. — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript)
- **A short lock that paces decisions** (D3 command queue / animation lock; D2 FHR; GD block recovery). This is the ARPG cousin of a GCD, **without** locking every other button for 1.5s. — [PureDiablo / Cheng GDC](https://www.purediablo.com/wyatt-chengs-gdc-panel-full-video-transcript); [Diablo Wiki, Breakpoints](https://diablo2.diablowiki.net/Breakpoints); [Crate Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- **Diminishing returns on stacked secondaries**, so one rating cannot finish the game: D3 dodge brackets and armor/resist vs monster level; D4 S11 explicit "rating systems, diminishing returns"; PoE increased-vs-more and armour-vs-hit-size; LE area-scaled armor. — [MMO-Champion D3](https://www.mmo-champion.com/threads/1145671-Diablo-3-Stat-Mechanics); [Blizzard S11](https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes); [PoE Wiki, Armour](https://pathofexile.fandom.com/wiki/Armour); [EHG Armor](https://support.lastepoch.com/hc/en-us/articles/46361891210651-Armor)
- **Health as a readable resource** (Cheng 2013: 95% should feel safe, 5% should feel doomed). Rapid full↔empty loops are a WoW-raid-cooldown pattern that Cheng said **destroys** ARPG tactics. — [r/Diablo Cheng 2013](https://www.reddit.com/r/Diablo/comments/1n3shk/wyatt_cheng_lets_talk_about_combat_cutting_down/)

### Inferences

- The clean import list is **pacing and DR shape**, not **role structure**. If a design doc starts from threat, absorb-heal rotations, or a 1.5s GCD, it is writing a different genre (Cheng already paid to learn this).
- D4 Season 11's instant 35% potion + 4-charge cap is a **Cheng-shaped** heal (limited, readable, tactical), not a WoW out-of-combat drink.

### Gaps

- No GGG, Crate, or EHG essay was found that names WoW systems to exclude.
- No official Blizzard document titled "do not use threat tables in Diablo" — the exclusion is inferred from shipped systems and Cheng/Mosqueira talks.
- WoW secondary-stat DR constants (e.g. Combat Rating diminishing returns tables) were intentionally **not** collected; they are not ARPG defaults.

---

## Cross-game formula card (verified pieces only)

| Game | Outgoing skeleton | Crit | Armor | Resist | Pace clock |
|---|---|---|---|---|---|
| D2/D2R | base→eth→weap ED→flat→one % pool→×2 phys crit→convert→SrcDam | exclusive 2× physical; monster +5% can ×2 all | Defense = to-hit, not DR | linear %; 75/95 ele; 50% player PDR; 100%+ immune | 25 fps breakpoints |
| D3 | WDPS × (1+prim/100) × (1+CC×CD) × IAS | sheet expected value | `A/(A+50×mlvl)` all dmg (**community-spaded**) | `R/(R+5×mlvl)` (**community-spaded**) | APS + anim queue |
| D4 S2–S10 | additive +damage; status bases ×1.2/×1.5/×1.5 | ×1.5 baseline; extra +crit additive | physical only (this era) | additive 70/85 | not officially specified |
| D4 S11 announced | not republished | not republished | rating vs **all** dmg; new Phys resist | rating, DR | potion 35% / 4 + 30s |
| Grim Dawn | flat vs %; convert once **before** % | PTH tiers 1.1–1.5×; floor 55 | location subtractive × 70% absorb | % before armor; RR has 3 families | atk/cast/move; 2.5s constit. |
| PoE | (base+added)×inc×more | 150% base; per-action; accuracy confirm | `A/(A+5D)`, 90% cap, hits only | linear `(1−res)` | atk/cast × action speed; per-skill CD |
| Last Epoch | (base×mults×crit)+added, then inc, then each more, ±25% | 200% default; no tech chance cap | hits; vs area lvl; 85% cap; 70% vs non-phys | 75% cap; pierce after cap | `(1+speed)/anim` |

**TTK/TTD starting budget (not truth):** Cheng 2013, D3 playtests, **3–5 seconds player TTD** under heavy damage. Per-tier enemy TTK: **not found**.
