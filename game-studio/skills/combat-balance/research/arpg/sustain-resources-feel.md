# ARPG sustain, resources, and combat feel vs balance numbers

Scope: Diablo II, Diablo III, Diablo IV, Grim Dawn, Path of Exile, Last Epoch. Thesis under test: incoming HP/s vs heal/s (danger) often binds before time-to-kill. Estimates labeled. Conflicts noted.

## Potion vs flask vs cooldown heal vs leech vs regen vs shield/ES: intended sustain model, and what happens when leech or potion spam is unconstrained

### Takeaway
Each game picked one primary *gated* heal and treated unconstrained instant refill as a failed combat model. D2's belt-spam potions and PoE's uncapped/instant leech both produced "infinite TTD while you can press the button / keep hitting," so later designs moved heals onto cooldowns, kill-gated charges, decaying shields, or rate-capped leech. When that gate is removed, incoming HP/s stops mattering except as one-shots.

### Cited Findings
- Jay Wilson (2009) called D2/D1 potions a "one-size-fits-all" combat solver: any hard fight can be won by holding the potion button. D3 therefore put potions on a long cooldown and made health globes the main heal, so a low-HP moment has to be solved with a class skill (Frost Nova, Ground Stomp, Blind) rather than another sip. — [Game Informer interview with Wilson, 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class); also archived in [Diablo Wiki Potion](https://www.diablowiki.net/Potion)
- Wilson, same interview: potions remain as an emergency "smooth the edges" tool, not the loop. At 10% HP the potion is not a decision; at 50% it is. He rejected auto-casting at 10% because it removes the choice. Rares were designed to drop globes at health breakpoints ("almost guaranteed to drop about every 25%"). Nearby allies share the globe. — [Game Informer, 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class)
- D3 potions evolved: no-cooldown D2-style → ~8s cooldown in the 2009/2010 demos → **30s cooldown at launch**, later a single **60% max-Life** bottomless potion. Regular stacked potions were deleted in patch 2.2.0 so pickup friction would not exist. — [Diablo Wiki Potion](https://www.diablowiki.net/Potion); [Patch 2.2.0, 2015](https://news.blizzard.com/en-us/article/18642492/patch-2-2-0-now-live)
- Wilson on D2 PvP: unregulated duels became "potion drinking contests" because potions gave "infinite health and mana." D3's cooldown was explicitly to stop that. — [Diablo Wiki Potion](https://www.diablowiki.net/Potion) citing BlizzCon 2008 Q&A
- WWI 2008 design panel: Blizzard tried a Halo-style regenerating shield and rejected it because it forced players to leave combat. Goal was "little to no downtime" and "no WoW system of stopping to drink potions after a fight." Globes exist to keep the player moving *forward* into the next pack, including into a bad position to grab the heal. — [WWI 2008: D3 Design Fundamentals Panel](https://www.diablowiki.net/WWI_2008:_D3_Design_Fundamentals_Panel)
- Wyatt Cheng (senior technical designer, quoted 2015): "It's not healthy for the game when a player's health pool goes from full to nearly empty and back to full on a regular basis very quickly." Fast heal makes mortars non-threats (take the hit, refill) unless they are one-shots, in which case "Who cares if you have 20K or 40K health if you're going to die either way?" Fast refill also deletes slow-drain mechanics and makes 5% HP feel no more dangerous than 95%. First proposed fix: **reduce heal rate**, then restudy monster damage patterns; Life on Hit / regen / mitigation should let you play *slightly* more aggressively, not yo-yo. — [PCGamesN quoting Cheng, 2015](https://www.pcgamesn.com/diablo/blizzard-diablo-iii-s-health-challenging-problem)
- D3 2.1.0 (2014) cut Rare globes from **30% → 15%** Life and Champion/Minion globes from **20% → 15%**, while raising item Life Regeneration, Life on Hit, and Life per resource spent. Life on Hit no longer scaled with proc coefficients (once per damaging attack). This is an explicit shift from burst globe-heal to steadier sheet Recovery. — [Patch 2.1.0](https://news.blizzard.com/en-us/article/15487814/patch-2-1-0-now-live)
- D3 2.1.2 replaced the character-sheet "Healing" stat with **Recovery**: "an estimate of how much Toughness you are expected to be able to recover in combat" from Healing + Life + Toughness. — [Patch 2.1.2](https://news.blizzard.com/en-us/article/17561388/patch-2-1-2-now-live)
- D4 launch sustain (reviews, 2023): continuous standing heal was largely removed; potions are battlefield drops you bank and spend. IGN: if you cannot kill the boss (or its adds) before the potion stack empties, you die — TTK and potion cadence are coupled. This was preferred to D3 orbs because the heal is not auto-consumed. — [IGN D4 review, 2023](https://web.archive.org/web/20230530065736/https:/www.ign.com/articles/diablo-4-review)
- D4 1.0.2d (June 3, 2023) stated a hard design bound: "we generally want to avoid creating situations where players can survive unreasonably high amounts of damage for long periods of time because it too greatly warps our vision for how combat should be in Diablo IV." That is a heal/s-vs-incoming/s statement, not a TTK statement. — [Diablo IV Patch Notes archive, 2023](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- D4 2.5.0 / Season 11 healing rewrite (official PTR, 2025): potions become **instant 35% max Life**, **4 charges**, **+1 charge every 30 seconds**, plus still picking up drops. Alchemist potion upgrades removed. Life on Hit, Life Regen, Life on Kill, Healing % all raised. Fortify stops being a DR buffer and becomes a HoT reservoir that converts Fortify into % max Life/s until Fortify is gone. Dev intent: "more impactful and tactical." — [The 2.5.0 PTR: What You Need to Know](https://news.blizzard.com/en-us/article/24242857/the-2-5-0-ptr-what-you-need-to-know)
- Conflict: Icy Veins' Season 11 writeup quotes both "every 30 seconds" and "every 30 12 seconds" for auto-refill. Treat **30s** as the official PTR number; **12s** is unverified. — [Icy Veins Season 11 potion changes](https://www.icy-veins.com/d4/news/season-11-healing-potion-changes/)
- GGG flask diary (2011): flasks were invented to fix disposable-potion hoarding. Charges refill from kills (and some on-hit/on-crit mods). Charges are held **only while the flask is in the belt**, so inventory stacks cannot be a second life bar. Towns and fountains refill. Prefixes change charge economy / recovery rate; suffixes add utility (ailment cleanse, MS) often at the cost of heal speed. — [Dev Diary: Path of Exile's Flask System](https://www.pathofexile.com/forum/view-thread/55111)
- PoE flask charge table (wiki, citing GGG): normal kill = **1** charge, magic **3.5**, rare **6**, unique **11**; Acts 6–10 and maps grant fewer. Instant Recovery flasks dump the whole heal at duration 0. Five belt slots. — [PoE Wiki: Flask](https://www.poewiki.net/wiki/Flask)
- GGG leech manifesto (2015, post-Sacrifice of the Vaal): leech is wanted as "offensive attack into a defensive form of survivability," but "has always posed some balance problems." New model: stacking instances, **lower base rate**, **hard max leech rate**, all item leech values cut to **20%** of prior (1% → 0.2%). Stated goal: leech as good or better vs **packs**, "more difficult to get to the same levels of survivability… against single powerful monsters." "Leech is not intended to trivialise bosses." New bases: max life/mana leech rate **20% of max / s**; per-instance rate **2% of max / s**. Vaal Pact: 100% of life leech applied instantly, no life regen. — [Development Manifesto: Upcoming changes to Leech, 2015](https://www.pathofexile.com/forum/view-thread/1274806)
- PoE 3.6.0 / Synthesis (2019): added a **per-instance cap of 10% of the resource**. A 4000 Life character can leech at most 400 Life from one hit. Default instance rate 2%/s ⇒ max instance length **5s**. Previously a huge hit could leech "minutes, if not longer" if leech persisted at full life. ES leech added with a **10%/s** total cap (vs 20%/s life/mana); Ghost Reaver doubles ES cap and converts life leech to ES. Instant leech is also bound by the 10% instance cap. — [poedb 3.6.0 notes](https://poedb.tw/Version_3.6.0); [mmogah reprint of Synthesis manifesto](https://www.mmogah.com/news/poe/path-of-exile-development-manifesto-balance-in-synthesis); [PoE Wiki: Leech](https://www.poewiki.net/index.php?title=Life_Leech)
- D2 leech (file-cited theorycraft, 1.10 engine / D2R): LifeStealDivisor / ManaStealDivisor = **1 / 2 / 3** on Normal / Nightmare / Hell (player only; mercs not divided). Then multiplied by per-monster Drain in `monstats.txt` (skeletons 0 in all difficulties; Mephisto 0 in NM/Hell; Diablo 0 in Hell). Formula: `phys damage landed (capped at remaining life) × leech% / 100 / divisor × drain / 100`. Overkill does not leech. Elemental damage does not leech. Life after Kill and Replenish Life ignore both penalties. — [d2r.org Leech](https://d2r.org/mechanics/leech); [d2r.org Difficulty](https://d2r.org/data/difficulty)
- Grim Dawn official combat guide: potions are an **emergency** after skills/defenses fail. **Tonic of Mending**: 25% + 800 Life instant + another 25% over a few seconds, **12s cooldown**. **Elixir of Spirit**: 35% + 250 Energy instant, **25s cooldown**. ADCTH (Attack Damage Converted to Health) is the leech analogue: gear ADCTH applies only to weapon attacks (and % weapon-damage skills, scaled, but **not above 100% weapon damage**); skill ADCTH applies to that skill's **direct** damage only; DoT never leeches. — [Grim Dawn Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- Grim Dawn Constitution (official): after **2.5s** out of combat, a yellow Constitution pool rapidly refills Life. Start with **300** Constitution; each point heals **1% max Life** ⇒ three full out-of-combat refills before the pool is empty. Restored by level-up, Vital Essence / food, death, or the Cook (once per session). Designed to "reduce a player's overall reliance on health potions and eliminate the need to drink potions after battles." — [Grim Dawn Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/); [GD Wiki Game Mechanics](https://grimdawn.fandom.com/wiki/Game_Mechanics) (wiki restates the official numbers)
- Last Epoch 0.7.4 (2019, EHG / Trasochi): potions were failing as a defense — affixes overcapped heal-to-full, bosses without adds starved potion drops, and potions only felt good when missing a lot of Life (so they competed with regen/leech). Changes: base potion heal **50 + 4 × level** (was 50 + 2 × level; **+80% at max level**); bosses drop potions on hit with a rate "designed to avoid disparity between fast hitting builds and slow hitting builds"; new affixes **Ward on potion use** and **% potion health converted to ward** so a full-Life / ward build still has a reason to drink. — [Potion Changes Coming in Patch 0.7.4](https://forum.lastepoch.com/t/potion-changes-coming-in-patch-0-7-4/16332)
- Last Epoch ward (wiki formula, widely used; not an EHG patch note): no max ward. Decay `0.4 × current ward / (1 + 0.5 × ward retention)`. At 0 retention, half of current ward is lost every **~1.73s**. 200% retention doubles duration. Ward regen creates a resting level `regen / decay factor`. Ward is hit before Life. — [Last Epoch Wiki: Ward](https://lastepoch.fandom.com/wiki/Ward)
- EHG (Mike_W, via Discord quoted on official forums, 2023): "Mana spent gained as ward" applies only to **activating** an ability, not triggered/proc spend. That is a deliberate gate on the spend-to-live loop. — [LE forum bug thread](https://forum.lastepoch.com/t/mage-mana-spent-gained-as-ward-not-functional/55749)

### Inferences
- Unconstrained instant refill (D2 potion belt, pre-cap PoE leech / Vaal Pact + Acuity, D3 globe+LoH yo-yo) makes TTD infinite for any hit that is not a one-shot. Designers then have only two levers: raise monster damage to one-shot (Cheng: HP becomes meaningless) or cap heal/s. That is the thesis: **heal/s vs incoming/s binds first**.
- Kill-gated heals (PoE flasks, D4 launch potions, LE potion drops, D3 globes) re-couple sustain to TTK. A long boss with no adds is a potion-starvation fight even if pack heal/s is infinite. LE 0.7.4 and D4 2.5.0 both added **time-gated** potion regen (boss-on-hit drops; 30s auto charge) specifically to stop TTK from being the only refill.
- Rate-capped leech (PoE 20%/s total, 10%/instance; D2 Hell ÷3 × drain) is how you keep "hit to live" without making a single target immortal. GGG said the quiet part: leech should win vs packs and lose vs a lone boss unless you invested.
- Decaying shields (LE ward, D4 Fortify-as-HoT after 2.5.0) convert a burst buffer into a **heal/s budget**. Ward in particular is a pure incoming-vs-generation differential equation; TTK never enters the formula.
- GD's 12s potion + Constitution is a hybrid: in-fight heal is cooldown-capped; between-packs heal is a limited out-of-combat pool. That is the "no WoW drink after combat" goal without D3's globe vacuum.

### Gaps
- No official Blizzard table of D2 potion HP values or belt/inventory stack rules was fetched; Wilson's "infinite" claim is qualitative. File-mined Super Healing / Rejuv numbers were not independently verified here.
- D4 *launch* potion heal% , HoT split, and Renown charge cap were not in the official pages fetched. IGN confirms drop-and-bank potions; 2.5.0 confirms the *old* potion had a HoT component and Alchemist upgrades. Exact launch numbers are a gap (estimate from secondary writeups only: do not treat as fact).
- PoE 3.15 Expedition flask-effect / Mageblood / Pathfinder nerfs were not fetched; unconstrained-flask history after 2016 is incomplete.
- No primary EHG page for current (2024–2026) potion slot count, cooldown, or heal formula; 0.7.4 numbers may be stale.
- Wyatt Cheng's original Battle.net post was not fetched; PCGamesN (2015) is a quotation aggregator.
- D2R vs 1.10 leech: d2r.org notes merc-divisor behavior from D2MOO / 1.10 and says some D2R cases are untested.

## Resource models: how they pace button presses without becoming a WoW rotation

### Takeaway
The successful ARPG resource is a **short buffer that refills from the same actions that deal damage**, not a mana bar you wait on. D3/D4 Basic→Spender is a 2-button cadence, not a 8-gcd rotation. PoE flasks are the system that most often *does* become a rotation (5 keys, upkeep). Designers repeatedly say running dry and standing still is the failure mode.

### Cited Findings
- Wilson (2009) on class resources: Barb Fury was already well-liked. Wizard should **not** have an "extended resource" because "I don't think it's fun to ever run out of mana" — a Wizard OOM just dies, so they wanted a system that makes her "more blasty, but even more vulnerable" as a player choice. Witch Doctor keeps mana because he has attack-skills that also refund mana and is "not defenseless" via pets when empty. Health globes should not also be the resource refund for every class ("we don't want to cannibalize an existing gameplay mechanic"). — [Jay Wilson exclusive transcript, 2009](https://www.purediablo.com/jay-wilson-exclusive-full-transcript)
- WWI 2008: explicit anti-WoW downtime. "No WoW system of stopping to drink potions after a fight." Fast pace, little to no downtime. — [WWI 2008 panel](https://www.diablowiki.net/WWI_2008:_D3_Design_Fundamentals_Panel)
- D3 2.2.0 added Bottomless Potion of Rejuvenation: **gain 20–30% of maximum resource when used below 50% Life** — resource panic button tied to the same 30s potion cooldown, not a second rotation. — [Patch 2.2.0](https://news.blizzard.com/en-us/article/18642492/patch-2-2-0-now-live)
- D4 1.1.1 (Aug 8, 2023) raised Barbarian Basic-skill Fury (Bash 11→13, Flay 10→13, Enhanced Frenzy 2→3, Lunging Strike 10→12) specifically to "speed up the flow of combat in the early game." Same patch: designers heard "Basic Skills aren't impactful enough" and said they would "not change the fundamental relationship between Basic Skills and Core Skills" while smoothing the leveling cadence. — [D4 patch notes archive, 2023](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- D4 1.1.1 also **removed the Resource Burn Nightmare affix** — a designer admission that burning the player's resource as a dungeon modifier felt bad, i.e. forced a wait. — [same](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- Season 1 community read (not official): resource-generation affix nerfs plus damage nerfs made combat "really slow" — the failure mode of over-tuning the Basic/Core gate. — [r/Games Season 1 patch thread](https://www.reddit.com/r/Games/comments/1535498/diablo_4_season_1_patch_notes/)
- Grim Dawn official: **Energy** is the cast resource (green bar), scaled by Spirit (+2 Energy and +0.01/+0.26% Energy regen per point). Skills that cost Energy simply fail if empty. Many builds are cooldown-gated more than Energy-gated; Energy matters most on channeled / high-upkeep skills. v1.2.0.0 removed Energy Regen magic suffixes from loot, cut some constellation Energy regen, and **raised Mastery Energy costs** to compensate — Crate tightening unconstrained regen. — [GD Character Basics](https://www.grimdawn.com/guide/character/character-basics/); [GD v1.2.0.0 notes](https://forums.crateentertainment.com/t/grim-dawn-version-v1-2-0-0-v1-2-0-1-v1-2-0-2-v1-2-0-3-hotfixes/132117)
- PoE flask diary: five belt flasks are "part of their character build" and must be budgeted in combat. That is a resource, not just a heal. Charge gain is kill-gated, so a dead map or a long boss is an empty-flask state. — [Flask System diary](https://www.pathofexile.com/forum/view-thread/55111)
- PoE Pathfinder (wiki): 50% chance for flasks not to consume charges; Nature's Adrenaline / The Traitor grant charges over time. That is the unconstrained-flask endgame: the 5-flask "rotation" becomes a permanent uptime buff bar. — [PoE Wiki: Flask](https://www.poewiki.net/wiki/Flask)
- Synthesis manifesto (2019): mana costs were "revised (mostly downwards) for somewhat consistent mana/sec costs" and cast times made faster — GGG pacing casts by **mana/s**, not by a gcd rotation. — [Reddit copy of manifesto](https://www.reddit.com/r/pathofexile/comments/axddue/development_manifesto_balance_in_path_of_exile/); [mmogah reprint](https://www.mmogah.com/news/poe/path-of-exile-development-manifesto-balance-in-synthesis)
- LE "mana spent gained as ward" (community + EHG clarification) is a spend-to-live loop: the same button that costs mana also builds the shield. Triggered spend is excluded so the loop cannot run unattended. — [LE forum](https://forum.lastepoch.com/t/mage-mana-spent-gained-as-ward-not-functional/55749)

### Inferences
- Anti-WoW rule of thumb used by these teams: **never force a standstill refill**. D3/D4 generate on the generator you already press; GD Constitution refills between packs without a drink animation; PoE flasks refill from the kills you were making anyway; LE ward is generated by casting.
- The WoW-rotation failure appears when (a) 5+ timed flasks must be re-pressed (PoE), or (b) Basic skills exist only to feed Core and feel like dead gcd (D4 Season 1 feedback). Designers respond by buffing the generator's *damage* or *resource* (D4 1.1.1), not by adding more buttons.
- Dual-resource designs (D3 DH Hatred+Discipline, mentioned in Wilson's broader resource philosophy; D4 evade charges vs class resource) put **defense on a different meter** so offensive spam does not also pay for survival.
- D2 mana + potion spam is the unconstrained version of the same idea: the "resource" is inventory gold and town trips, not a combat cadence.

### Gaps
- No official Blizzard page fetched that lists current D3 resource names, regen rates, or decay (Fury / Hatred / Discipline / Spirit / Wrath / Essence / Arcane Power). Wilson 2009 covers design intent only.
- No official GD "class resource" second bar (Conviction, etc.) was found in the combat guide. User prompt assumed class resources; official docs treat **Energy + cooldowns + Constitution** as the triad. Treat extra class meters as unverified here.
- LE mana regen formula, reservation, and current potion/mana interaction were not in official 2024–26 notes fetched.
- PoE mana reservation / Blood Magic / Eldritch Battery as alternative resource models were not researched in this pass.

## Documented numbers: potion cooldown, flask charges, leech caps, health orbs

### Takeaway
The numbers that actually bound danger are **heal fraction × cadence** and **leech % of max Life per second**, not raw HP. Across these games the "emergency button" clusters around 30–60% Life on a 12–30s gate, globes/orbs around 15% per pickup, and leech around 20% max Life/s.

### Cited Findings

**Diablo II (file-mined, 1.10 / D2R community tables)**
- Life/Mana steal difficulty divisor: Normal 1, Nightmare 2, Hell 3. — [d2r.org Difficulty](https://d2r.org/data/difficulty)
- Example (d2r.org): 8% life leech on 3000 phys: 240 Life in Normal at 100 drain; Hell vs drain-50 zombie: `240 / 3 × 0.5 = 40`. Leech cannot exceed target remaining Life. — [d2r.org Life Leech](https://d2r.org/mechanics/life-leech)
- Drain examples: Skeleton 0/0/0; Zombie 100/75/50; Andariel 100/66/33; Duriel 100/100/100; Mephisto 100/0/0; Diablo 100/50/0; Hell Baal 20. — [d2r.org Leech](https://d2r.org/mechanics/leech)
- Potion cadence: no cooldown (designer statements, not a file table). — [Diablo Wiki Potion](https://www.diablowiki.net/Potion); [Game Informer, 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class)

**Diablo III**
- Launch / modern potion: **60% max Life, 30s cooldown**. Demo 2009: ~8s. Wilson 2009: "about once a map" (hyperbole vs the 30s number). — [Diablo Wiki Potion](https://www.diablowiki.net/Potion)
- 2.2.0 (2015): regular potions removed; action-bar potion is Bottomless, still 60%. Vacuum pickup **20 yards** for same-type mats/gems (not globes). Legendary potion secondary effects scaled up (e.g. LoH 1500–3000 → 15000–20000 for 5s). — [Patch 2.2.0](https://news.blizzard.com/en-us/article/18642492/patch-2-2-0-now-live)
- Vanilla flat potions (pre-2.0): 250 / 400 / 550 / 1000 / 1600 / 2500 / 4500 / 6500 / 9000 / 12500 Life by tier. — [Diablo Wiki Potion](https://www.diablowiki.net/Potion)
- Health globes after 2.1.0: **15%** Life from Rare, Champion, and Minion (was 30% Rare, 20% Champ/Minion). — [Patch 2.1.0](https://news.blizzard.com/en-us/article/15487814/patch-2-1-0-now-live)
- Wilson 2009: globe lifetime ~1 minute; rares drop ~every 25% of their Life. — [Game Informer, 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class)

**Diablo IV**
- 2.5.0 PTR (2025): **4** charges; **35%** max Life instant; **+1 charge / 30s**; no Alchemist ranks. Fortify → HoT reservoir up to max Life. — [2.5.0 PTR blog](https://news.blizzard.com/en-us/article/24242857/the-2-5-0-ptr-what-you-need-to-know)
- 1.1.1 (2023): bosses above 60 get more HP — Lv80 **+50%**, Lv100 **+100%**, Lv120 **+120%**, Lv150+ **+150%**. That is a TTK lever used *after* launch sustain complaints. — [D4 patch notes archive](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- Evade default: **~5s** cooldown, no i-frames (secondary guide). — [GameRant dodge guide](https://gamerant.com/diablo-4-how-to-dodge-evade-ability-dodging-mechanic-d4/)

**Path of Exile**
- Flask charges from kills: 1 / 3.5 / 6 / 11 (normal / magic / rare / unique). Crit-charge gain internal CD **0.1s** stated, **~0.132s** effective (0.033s server frames) ⇒ **~7.5 charges/s** cap. — [PoE Wiki: Flask](https://www.poewiki.net/wiki/Flask)
- Example utility flasks (wiki item text): Jade 30/60 charges, 6s; Granite 30/60, 6s; Ruby 20/50, 8s. — [same](https://www.poewiki.net/wiki/Flask)
- Leech defaults after 2015–2019: per instance **10% of max**, instance rate **2% of max / s**, total rate **20%/s** life or mana, **10%/s** ES. Instant leech still instance-capped. — [2015 manifesto](https://www.pathofexile.com/forum/view-thread/1274806); [3.6.0 notes](https://poedb.tw/Version_3.6.0); [PoE Wiki: Leech](https://www.poewiki.net/index.php?title=Life_Leech)
- 2015 item leech values ×0.2. Life leech prefixes moved to ilvl 50/60/70 (Remora's / Lamprey's / Vampire's). — [2015 manifesto](https://www.pathofexile.com/forum/view-thread/1274806)
- Ascendancy (2016): new utility flasks (Basalt PDR, Silver Onslaught, etc.); resistance flasks cut to **+6% max res**; new mods for duration / effect / charges used. — [Utility Flasks for Ascendancy, 2016](https://www.pathofexile.com/forum/view-thread/1580719)

**Grim Dawn**
- Tonic: **25% + 800** instant + **25%** over a few seconds, **12s** CD. Energy elixir: **35% + 250**, **25s** CD. Constitution: **300** points × **1%** Life, 2.5s drop-combat. Armor absorb default **70%**. — [GD Combat Guide](https://www.grimdawn.com/guide/gameplay/combat/)
- v1.1.0.0: non-boss Life Leech Resistance **+5%** on Gladiator difficulty. Cunning/Spirit now grant **1 Health** per point (Physique still 2.5). — [GD 1.1.0.0 notes](https://forums.crateentertainment.com/t/grim-dawn-version-1-1-0-0/49125)

**Last Epoch**
- 0.7.4 base potion: **50 + 4 × character level** (was 50 + 2 × level). — [EHG 0.7.4 blog, 2019](https://forum.lastepoch.com/t/potion-changes-coming-in-patch-0-7-4/16332)
- Ward decay factor `0.4 × Ward / (1 + 0.5 × Retention)`; half-life ~1.73s at 0 retention. — [LE Wiki: Ward](https://lastepoch.fandom.com/wiki/Ward)

### Inferences
- Emergency potion cluster: **~35–60% Life** on a **12–30s** gate (GD 12s / ~50% total, D3 30s / 60%, D4 2.5 30s-or-drop / 35%). That sets a hard heal/s ceiling of roughly **1–2% max Life per second** if you only drink on cooldown — below typical elite pack incoming unless mitigation is high. So the *real* heal/s is globes / flasks / leech / ward, not the potion.
- PoE's 20% max Life/s leech cap is an order of magnitude above those potion ceilings. That is why GGG had to cap it and why instant leech (Vaal Pact) is a different game.
- D2 Hell leech ÷3 × drain 0–50 often drops effective leech below potion spam, which is why Hell melee lives on Rejuvs / LAEK once skeletons and act bosses appear. The difficulty divisor is a heal/s nerf, not a TTK nerf.

### Gaps
- D3 globe heal% from **white** trash after 2.1.0 was not in the fetched patch text (only Rare/Champ/Minion).
- D4 launch potion math, globe-equivalent drop rate, and Fortify DR% before 2.5.0 were not fetched.
- PoE map flask-charge penalty multipliers (the "even fewer still" clause) are cited on the wiki but the numeric table was not extracted.
- No game-file citation for LE current potion charges, belt slots, or potion cooldown.
- No official D2 potion HP table in this pass.

## When designers said combat felt spongy vs lethal, and what they changed

### Takeaway
"Spongy" in these games usually means **player heal/s ≥ monster damage/s** (you face-tank, HP yo-yos, small hits don't register). "Lethal" means **one-shots or empty sustain gates**. Teams oscillate: D3 vanilla Inferno was lethal, RoS Recovery became spongy (Cheng), D4 launch over-sustain got 1.0.2d / Season 1 cuts, then later patches raised boss HP and restored resource flow. PoE's repeated leech/flask nerfs are the same pendulum.

### Cited Findings
- Cheng 2015 (D3, post-RoS Recovery era): dominant play of full→empty→full is bad. If you raise mortar damage to kill through the heal, death becomes binary and Life totals stop mattering. If you don't, the mortar is ignorable. "Reducing the rate at which players heal" is the first line of defense. — [PCGamesN, 2015](https://www.pcgamesn.com/diablo/blizzard-diablo-iii-s-health-challenging-problem)
- D3 2.1.0 globe cut + LoH/regen buff is the mechanical version of Cheng's later essay: less burst globe, more smooth Recovery — which then created the yo-yo he complained about. — [Patch 2.1.0](https://news.blizzard.com/en-us/article/15487814/patch-2-1-0-now-live)
- D3 2.4.0 *cut* several %Life/s group heals (Mantra Sustenance and Inner Sanctuary Safe Haven **30% → 7%** Life/s contribution; Epiphany Soothing Mist globe bonus 25% → 10%) after those stacking Recovery sources had gone too far. — [Patch 2.4.0](https://news.blizzard.com/en-us/article/19998542/patch-2-4-0-now-live)
- D4 IGN interview (via Wowhead): **"Time to kill" is one of the most important metrics.** Killing too fast or too slow "doesn't feel rewarding." Combat should be more "intentional" than D3, with more battlefield clarity and higher stakes. — [Wowhead writeup of IGN interview](https://www.wowhead.com/diablo-4/news/diablo-iv-ign-interview-combat-design-and-visuals-information-versus-immersion-329803)
- D4 1.0.2d (June 2023): Paragon Glyphs "providing too much player power"; some builds "survive unreasonably high amounts of damage for long periods of time." That is the official "too spongy / too immortal" patch. — [D4 patch notes](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- D4 1.1.1 (Aug 2023): monster density up in Nightmare / Helltide; high-level boss HP **+50 to +150%**. That is a TTK lengthening after S1 damage nerfs, not a heal/s change. Leave Dungeon cast restored from a longer punish back to **3s** because the anti-escape change made the game "less responsive" — feel overrode a hardcore-sustain exploit. — [same](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- Ars Technica (May 2023): D4 combat "slightly slower and less superhero-y than Diablo 3"; dodge exists so you bob and weave instead of face-tanking. — [Ars Technica D4 review](https://arstechnica.com/gaming/2023/05/diablo-4-review-off-to-a-hell-of-a-good-start/)
- GGG 2015: leech must not trivialise bosses; pack leech can stay strong. Instant leech (Vaal Pact) kept, values slashed. Community immediately read Acuity/VP as still able to face-tank bosses unless VP changed further. — [Leech manifesto](https://www.pathofexile.com/forum/view-thread/1274806)
- GGG 2019: uncapped per-instance leech could last "minutes." 10% cap is the lethal-boss patch for immortal leech. — [Synthesis manifesto reprint](https://www.mmogah.com/news/poe/path-of-exile-development-manifesto-balance-in-synthesis)
- EHG 2019: potions "nearly always heal you to full" once a few affixes landed — spongy potion, meaningless extra affixes. They raised *base* heal and moved extras to ward so the button stays useful without deleting incoming damage. — [0.7.4 potion blog](https://forum.lastepoch.com/t/potion-changes-coming-in-patch-0-7-4/16332)
- Crate 1.1.0.0: +5% Life Leech Resistance on non-bosses in Gladiator — a small "your ADCTH does not ignore the top difficulty" tweak. — [GD 1.1.0.0](https://forums.crateentertainment.com/t/grim-dawn-version-1-1-0-0/49125)

### Inferences
- Designer language maps cleanly onto the thesis. "Survive unreasonably high damage for a long time" (D4), "full to empty to full" (Cheng), "trivialise bosses" (GGG), "potions nearly always heal you to full" (EHG) are all **heal/s ≥ incoming/s**. They do not start with "monsters have too much HP."
- TTK gets touched *second*, as a feel knob, once sustain is in range: D4 1.1.1 boss HP, IGN "TTK sweet spot," GGG pack-vs-boss leech split (which is actually a heal/s split that *feels* like TTK).
- The lethal failure mode is the empty gate: D2 town-portal / belt dry, D4 launch boss with no potion drops, LE boss without adds (pre-0.7.4), PoE flask-starved boss, D3 Inferno one-shots (not fetched in official notes this pass). Teams then add time-gated refill (LE boss potion-on-hit, D4 30s charge) rather than raising player HP.

### Gaps
- No official Blizzard post on D3 vanilla Inferno one-shots vs later "sponge" was fetched. Community memory is strong; primary Inferno patch notes are a gap.
- D4 launch-week "too spongy / too slow" designer quotes beyond 1.0.2d were thin; Season 1 slowness is mostly player posts.
- No Crate interview was found that uses the words spongy or lethal with a number attached. GD notes are incremental (energy costs, leech resist), not manifesto-scale.
- PoE 3.15 / 3.19 flask and defensive-layer nerfs, and "flask meta" GGG posts after 2016, were not fetched.
- No EHG quote on current (1.1+) ward being over-tuned with a number; Reddit worry about 20k ward is player-side only.

## Feel systems that change TTK, TTD, or danger (hit-stop, i-frames, telegraphs, death anims, pickup radius)

### Takeaway
Only a few "feel" systems move the danger budget: **telegraphs + a dodge without i-frames** (D4) trade HP for positioning; **multi-frame animated payloads** create a walk-out window that changes effective incoming; **pickup radius / ground potions** tax heal/s with movement risk; **shared globe radius** changes who can cash the heal. Hit-stop, ragdolls, and skill-driven death anims are explicitly juice unless they desync when damage is applied.

### Cited Findings
- D4 December 2021 quarterly (Daniel Briggs / Joe Piepiora): previous Diablo AOE/melee applied damage in **one frame**. D4 **animates payloads over multiple frames** so the hit volume matches the VFX. Whirlwind is a rotating pie, not a D3 cylinder ticking on attack-speed. "Animated payloads also add a subtle timing aspect to a variety of skills." That timing aspect is a TTD/TTK change: you can enter or leave the volume mid-swing. Hit-location ragdolls and blood spray are juice on top. — [D4 Quarterly Update, Dec 2021](https://news.blizzard.com/en-us/article/23746639/diablo-iv-quarterly-updatedecember-2021)
- Same post: skill-driven deaths (decapitate, shatter, etc.) return from D3. These fire *after* the kill and do not change TTK/TTD. — [same](https://news.blizzard.com/en-us/article/23746639/diablo-iv-quarterly-updatedecember-2021)
- Joe Piepiora (2023): Evade exists so every player has a baseline tool "to help them dodge out of the way of enemy attacks and move into and out of conflict." It also creates item design space (boots: extra charges, CDR on attack). Not described as i-frames. — [Kakuchopurei interview, 2023](https://www.kakuchopurei.com/2023/05/diablo-4-producer-director-interview-joe-piepiora-ash-sweetring/)
- Secondary but consistent: D4 Evade **does not grant i-frames**; you still take damage if the volume overlaps you. Use it to *leave* a telegraph, not to roll through it. Default ~5s. — [GameRant](https://gamerant.com/diablo-4-how-to-dodge-evade-ability-dodging-mechanic-d4/)
- D4 IGN interview: more battlefield clarity vs D3, because higher stakes require readable tells; monster highlighting is a "balancing act" between information and immersion. TTK is a primary metric. — [Wowhead / IGN](https://www.wowhead.com/diablo-4/news/diablo-iv-ign-interview-combat-design-and-visuals-information-versus-immersion-329803)
- D3 globe design (Wilson, WWI 2008): globes **force positional play**. "Our health system forces the player to go someplace they don't want to go." Pickup is the cost that makes the 15–30% heal not free. Shared radius heals allies so melee cannot starve ranged. — [WWI 2008](https://www.diablowiki.net/WWI_2008:_D3_Design_Fundamentals_Panel); [Game Informer 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class)
- D3 2.2.0 vacuum is **20 yards for mats/gems**, explicitly *not* potions (potions were deleted instead). Globe pickup radius was left as a combat tax. — [Patch 2.2.0](https://news.blizzard.com/en-us/article/18642492/patch-2-2-0-now-live)
- D4 2.2 legendary Of Nebulous Brews: "Healing Potions are now automatically added to your total amount instead of being dropped on the ground" — official confirmation that the default potion is a **ground pickup** with a radius, and that auto-vacuum is powerful enough to be a legendary. — [D4 Patch Notes 2.2](https://news.blizzard.com/en-us/article/24196854/diablo-iv-patch-notes-2-2)
- IGN D4 (2023): ground potions force mobility; standing still to out-heal is the rejected model. — [IGN review](https://web.archive.org/web/20230530065736/https:/www.ign.com/articles/diablo-4-review)
- PoE flasks hold charges only in the belt and refill in town — no ground-pickup heal, so no pickup-radius tax. Charge siphon ("Siphons Flask Charges": **-6 charges / 3s**) is a monster affix that attacks the heal gate directly. — [Flask diary](https://www.pathofexile.com/forum/view-thread/55111); [PoE Wiki: Flask](https://www.poewiki.net/wiki/Flask)
- LE 0.7.4: potion-on-boss-hit rate is anti-disparate across attack speeds so pickup cadence is not a hidden attack-speed stat. — [0.7.4 blog](https://forum.lastepoch.com/t/potion-changes-coming-in-patch-0-7-4/16332)

### Inferences
- **Telegraph + no-i-frame dodge** lets designers keep lethal hit sizes. The danger budget moves from HP to "did you leave the volume." That substitutes for lower damage only if the tell is readable (D4's own information-vs-immersion tension).
- **Multi-frame payloads** are the closest official thing to hit-stop that changes numbers: damage is no longer a single-frame point. Walking out mid-payload is a TTD reduction; walking in is a TTK increase on the monster side.
- **Pickup radius** is a heal/s multiplier < 1. A 15% globe you die walking to is 0% heal. Increasing radius (or auto-add, D4 legendary / D3 vacuum) raises effective heal/s without changing the tooltip.
- Death animations and directional ragdolls do not change TTK/TTD; exclude from the danger budget. Hit-stop *as animation freeze* was not documented as a numeric TTD tool in official sources fetched.

### Gaps
- No official "i-frames: none" sentence from Blizzard; Piepiora describes Evade as reposition, GameRant/players report overlap damage.
- No official hit-stop duration tables for any of the six games.
- D2 / GD / LE telegraph and pickup-radius numbers were not in official notes fetched. GD combat guide is silent on i-frames and hit-stop.
- PoE dodge/spell-dodge (Quartz flask, 2016 manifesto) is a chance-to-avoid, not an i-frame; not researched as a feel system beyond the flask note.

## How these games teach the player they are in danger before they die, and whether that substitutes for lower damage

### Takeaway
Low-HP teaching is a **vignette / flash / audio sting plus a still-meaningful Life bar**. Cheng's point is the constraint: if heal/s yo-yos the bar, the warning has nothing to say. Telegraphs teach *incoming* danger before the hit, which *does* substitute for lower damage. Low-HP UI does not — it only helps if the next hit is survivable.

### Cited Findings
- Grim Dawn official: "When your health runs low, the edges of the screen will flash red in warning." Heal verbs in the same paragraph: Tonic of Mending or skills; Constitution after 2.5s out of combat. The flash is timed to the potion/skill decision, not to a regen wait. — [GD Character Basics](https://www.grimdawn.com/guide/character/character-basics/)
- Cheng 2015: if you regularly run 100↔5, "5% doesn't make you feel in danger and 95% doesn't have you feeling safe." The globe/bar stops being a teaching surface. Players then only play around one-shots ("crossing your fingers") and never make a tactical change at low Life. — [PCGamesN](https://www.pcgamesn.com/diablo/blizzard-diablo-iii-s-health-challenging-problem)
- Wilson 2009: the interesting potion decision is at **half Life**, not at 10%. At 10% "it's not even a decision." Globe positional risk is the teaching: you feel the danger by walking into the pack to cash the heal. — [Game Informer 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class)
- D3 Recovery stat (2.1.2) is a character-sheet teaching tool: it tries to tell you your heal/s vs Toughness before you die, i.e. it is an official "danger budget" readout. — [Patch 2.1.2](https://news.blizzard.com/en-us/article/17561388/patch-2-1-2-now-live)
- D4 2.5.0 **Toughness** stat: "total amount of raw damage of each type you can take after considering all damage mitigation." Hover breakdown per damage type. Same idea as D3 Recovery, moved to mitigation. — [2.5.0 PTR](https://news.blizzard.com/en-us/article/24242857/the-2-5-0-ptr-what-you-need-to-know)
- D4 IGN interview: readable monster tells vs immersion. Clarity is required because stakes (hit size) went up. That is designers saying **telegraphs substitute for lowering damage**. — [Wowhead / IGN](https://www.wowhead.com/diablo-4/news/diablo-iv-ign-interview-combat-design-and-visuals-information-versus-immersion-329803)
- Piepiora 2023: monster "personalities and things they would do as part of a fight" plus Evade = mastery through reading patterns, not through a bigger Life pool. — [Kakuchopurei](https://www.kakuchopurei.com/2023/05/diablo-4-producer-director-interview-joe-piepiora-ash-sweetring/)
- PoE flask enchantments (wiki): "Used when Charges reach full" and condition-triggered Instilling orbs automate the danger response — the teaching is outsourced to the item, which *reduces* the need for the player to see low Life. That is the opposite of Wilson's "don't auto-potion at 10%." — [PoE Wiki: Flask](https://www.poewiki.net/wiki/Flask)
- LE ward UI (wiki): ward is a semicircle beside the Life orb, fill compressed relative to max Life, with a numeric value. A decaying ring is a continuous danger tell (you can see generation losing to decay) that Life yo-yo does not provide. — [LE Wiki: Ward](https://lastepoch.fandom.com/wiki/Ward)
- D4 1.0.2d / Cheng together: if the player can sit in damage "for long periods," neither the red flash nor the Life bar is doing work — the number that failed is heal/s, not the UI.

### Inferences
- **Pre-hit teaching (telegraphs, audio wind-ups, payload VFX)** can replace HP. D4's whole evade/telegraph bet is that a readable one-shot is fair. That does not lower the danger budget; it moves it from mitigation to execution.
- **Post-hit teaching (red edges, heartbeat, Low Life flask)** only works if heal/s is low enough that the bar spends time in the warning band. Cheng is the citation for "UI cannot substitute for lower damage" when Recovery is unbounded.
- Auto-flasks / auto-potion (PoE Instilling; Wilson's rejected D3 auto-cast) *remove* the teaching. They raise effective heal/s and hide the warning.
- Sheet stats named Recovery / Toughness are designers admitting the real question is **incoming vs heal/mitigation**, and they want the player to see that before the death.

### Gaps
- No official D3/D4/PoE/LE/D2 documentation of heartbeat volume, vignette threshold (% Life), or whether those effects change incoming damage (they almost certainly do not). GD's "edges flash red" is the only official sentence fetched.
- No designer quote that low-HP UI was used *instead of* cutting monster damage.
- D2 Life-orb-only HUD: no official "we rely on the orb" interview fetched.
- Sound-as-danger (PoE flask pop, D4 evade, LE ward crackle) — no numeric or official design notes fetched.

## Thesis check (incoming HP/s vs heal/s binds before TTK)

### Takeaway
Primary-source designers in D3, D4, PoE, and LE argue and patch as if **heal/s vs incoming/s is the binding constraint**. TTK is treated as a secondary feel metric (D4 IGN; D4 1.1.1 boss HP) or as the refill engine for kill-gated heals (flasks, globes, launch D4 potions). When heal/s is uncapped, they do not "fix TTK"; they cap the heal.

### Cited Findings
- Cheng 2015: first lever is heal rate, not monster HP. — [PCGamesN](https://www.pcgamesn.com/diablo/blizzard-diablo-iii-s-health-challenging-problem)
- GGG 2015: "Leech is not intended to trivialise bosses"; pack vs single-target is a leech-*rate* split. — [Leech manifesto](https://www.pathofexile.com/forum/view-thread/1274806)
- GGG 2019: minute-long leech instances deleted via 10% cap. — [3.6.0 / Synthesis](https://poedb.tw/Version_3.6.0)
- D4 1.0.2d: "survive unreasonably high amounts of damage for long periods" is the thing they will not allow. — [D4 patch notes](https://web.archive.org/web/20230803152716/news.blizzard.com/en-us/diablo4/23964909/diablo-iv-patch-notes)
- Wilson 2008–2009: D2 potion spam = infinite Life; rejected. — [Diablo Wiki Potion](https://www.diablowiki.net/Potion); [Game Informer 2009](https://gameinformer.com/games/diablo_iii/b/pc/archive/2009/10/27/feature-diablo-iii-game-director-discusses-monks%2C-health-globes-and-the-game%E2%80%99s-mysterious-fifth-class)
- Counter-finding (TTK still binds when heal is kill-gated): IGN D4 launch — empty potion stack on a long boss is a TTK check. LE 0.7.4 existed because bosses without adds starved potions. PoE flask charges are kill-gated, so map clear speed *is* heal/s. — [IGN 2023](https://web.archive.org/web/20230530065736/https:/www.ign.com/articles/diablo-4-review); [EHG 0.7.4](https://forum.lastepoch.com/t/potion-changes-coming-in-patch-0-7-4/16332); [Flask diary](https://www.pathofexile.com/forum/view-thread/55111)

### Inferences
- **Hold the thesis for standing, rate-based sustain** (leech, regen, LoH, ward, Fortify-HoT, D3 Recovery). Incoming vs heal is the fight; TTK only matters as the clock on which those rates integrate.
- **Qualify the thesis for charge/drop sustain** (D2 belt if you count town trips, PoE flasks, D4 launch potions, LE potions, D3 globes). There TTK *is* the heal gate: faster kills ⇒ more charges/globes ⇒ higher heal/s. Designers who want TTK to stop being the heal gate add time-based refill (D4 2.5 30s; LE boss-on-hit).
- Practical balance order these teams actually used: (1) cap or cadence the heal, (2) add readable telegraphs so remaining spike damage is fair, (3) nudge TTK for feel.

### Gaps
- No designer in this set wrote the inequality "incoming HP/s vs heal/s" in those symbols. Cheng is the closest prose.
- No fetched combat log / game-file comparison of typical elite incoming HP/s vs typical player heal/s at endgame for any title. The thesis is supported by design intent and patch direction, not by a measured DPS table.
