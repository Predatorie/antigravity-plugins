# Engagement & Mechanics Hooks

Read this from [`SKILL.md`](SKILL.md) or [`framework.md`](framework.md) when designing or auditing a game's core loop, reward cadence, defeat screen, mid-run choices, pacing, or replayability, or when the user asks how to make a mechanic more gripping.

## Workflow

1. **Audit what exists first.** Inspect `spec.md`, `doc/design/`, or source code and list which hooks the game already implements.
2. **Pick 1 to 3 hooks only.** Match the specific question (for example, defeat-screen retention or mid-run build variety). Never dump the whole catalogue.
3. **Check failure modes and difficulty impact.** Test each proposal against its **Failure mode** below, the project's pillars, and whether it shifts difficulty. Any hook that alters damage, HP, healing, multipliers, or combat scaling must defer concrete numbers to `/combat-balance`.
4. **Propose before building.** Give a concise recommendation and wait for the user's pick before writing code.

---

## 1. Core-Loop Tension & Risk

- **Visible Risk vs. Safe Route.** Offer an approachable baseline path alongside a visibly harder shortcut or objective that pays meaningfully more. Both risk and payout must be legible before the player commits.
  - *Failure mode:* Over-rewarding the risky route until the safe path feels pointless, or hiding the hazard until after commitment.
- **Manual Push-Your-Luck Banking.** Accumulate unbanked value that grows nonlinearly per consecutive success, with an always-accessible bank action and a stinging full/heavy loss on failure.
  - *Failure mode:* Auto-banking progress removes the player's wager and flattens the tension.
- **Decaying Streak / Combo Meter.** Escalate score, tempo, or rank on consecutive successes while a short decay timer forces forward momentum; escalate visual and audio feedback with each tier (`juice.md`).
  - *Failure mode:* Allowing a single safe, repeated move to sustain the meter indefinitely (reward variety or aggressive positioning instead).
- **Precision Timing Window.** Keep standard input timing functional for newcomers while rewarding a tight peak window (around 80–120 ms, tuned by playtest) with a distinct payoff, audio accent, and visual flash (`juice.md`).
  - *Failure mode:* Weak or late telegraph cues that force guesswork instead of skill.
- **One Shared Resource, Two Competing Uses.** Feed both defense/recovery and offense/mobility from a single scarce pool earned through active play rather than idle regeneration.
  - *Failure mode:* Passive regen lets players stall safely between fights and erases the tradeoff (coordinate healing gates with `/combat-balance`).

## 2. Build Choice & Tactical Depth

- **Curated 1-of-3 Drafts.** Pause active combat at clear beats and offer three mutually exclusive options that alter behavior or tactics rather than tiny flat stat bumps; prevent duplicate archetypes in one roll.
  - *Failure mode:* Including one dominant pick that turns a draft into an autopilot click, or offering more than 3–4 choices that stall pacing.
- **Tag-Driven Synergies.** Tag items, units, and traits so distinct mechanics amplify or transform each other into memorable build combos.
  - *Failure mode:* Either flattening every interaction into sterile +5% math, or letting uncapped multiplicative stacking break late-game curves (always enforce `/combat-balance` compounding caps).
- **Counter Triangles in Mixed Encounters.** Give distinct unit/enemy roles clear silhouette-readable strengths and weaknesses (`art-bible.md`), then spawn mixed compositions so no single tool solves every encounter.
  - *Failure mode:* Binary rock-paper-scissors checks that decide outcomes before play begins instead of rewarding tactical adaptation.

## 3. Readable Combat & Momentum

- **Three-Phase Telegraphed Threats.** Structure major hazards as a readable wind-up (distinct pose + audio), fast active strike, and punishable recovery window (`framework.md` Section 2, `juice.md`).
  - *Failure mode:* Reusing identical wind-up cues for attacks with different dodge timings early in the learning curve.
- **Temporary Role-Flip Power Spikes.** Build sustained pressure, then grant a rare, time-bounded reversal where hunters flee and audio/visual state shifts with a clear expiry warning.
  - *Failure mode:* Triggering the spike so often that baseline vulnerability disappears.
- **Visible Comeback Leverage.** Scale catch-up tools to trailing players based on the actual deficit, fading smoothly as they close the gap so skill still decides the win.
  - *Failure mode:* Hidden rubber-banding that arbitrarily slows the leader and breaks player trust.
- **Shrinking Play Space.** Open wide for exploration or setup, then contract the safe arena in clearly announced stages to guarantee an escalating climax.
  - *Failure mode:* Shrinking faster than players can reposition so the boundary kills players instead of the encounter.

## 4. Loss-to-Retry Loops

- **Honest Near-Miss Progress Readout.** On defeat, display one uncluttered progress indicator showing how close the run got to the goal alongside personal best, directly above the retry action (`screen-spec.md`, `theme.md`).
  - *Failure mode:* Faking or exaggerating near-misses; players spot dishonesty quickly and stop trusting feedback.
- **Sub-Second In-Memory Retry.** Reset state in memory with one input and zero modal confirmations or scene-reload stalls when retrying a short attempt.
  - *Failure mode:* Unskippable death animations, forced splash screens, or replaying long trivial stretches before the real challenge.
- **Variable Reward Surprises.** Keep baseline rewards steady while allowing occasional high-roll drops or bonus reveals to punctuate routine pickups.
  - *Failure mode:* Monetizing randomized drops for real money or gating required progression behind rare luck.
- **Personal-Best Ghost Replay.** Record and replay the player's own best run as a non-blocking translucent ghost with a live split delta so the opponent is always matched to their skill.
  - *Failure mode:* Showing only unattainable world-record ghosts instead of personal-best or small incremental targets.

## 5. Pacing, Exploration & Emergence

- **Skill-Gated Shortcuts.** Hint at optional faster lines with subtle environmental signposting (`framework.md` Section 3) that require execution skill and save meaningful time or resources.
  - *Failure mode:* Concealing clues so deeply that players never discover them without external guides.
- **Peak-and-Rest Intensity Waves.** Alternate escalating encounters with genuine low-threat breathers (calmer audio, vista, light preparation) building toward a capstone peak (`framework.md` Section 3).
  - *Failure mode:* Relentless maximum intensity that numbs the player within minutes.
- **World-Opening Utility Tools.** Preview unreachable areas early, then grant a versatile movement or interaction tool that unlocks them while staying fun in moment-to-moment play, routing players back past an early preview soon after.
  - *Failure mode:* Single-purpose "keys" that only open matching doors and add nothing to core play.
- **Global Systemic Rule Collisions.** Encode consistent element/physics rules across every actor and prop (player, enemies, terrain) rather than one-off scripted triggers, and connect each new system to at least two existing rules.
  - *Failure mode:* Patching out clever, fair player solutions to force one designer-intended script.
## 6. Meta-Progression & Return-Session Hooks (Paid Indie / Steam-Safe)

Use these hooks when designing the **Meta loop** (`framework.md` Section 1) or probing retention in `/spec-interview`. Pick at most 1 to 3 that fit the genre; mark `N/A` for tight linear or narrative games.

- **Session-Boundary Goal Framing ("Almost There").** Surface the nearest unfinished meta-unlock, mastery bar, or trophy (`80–95%` complete) on results and hub screens so the next session can open with a quick, loudly celebrated finish ([`juice.md`](juice.md)).
  - *Failure mode:* Artificially throttling XP/drops to force fake 92% teases, or teasing three sessions in a row without payoff.
- **Fail-Forward Meta Carryover.** On defeat, let players keep a tuned fraction (typically `25–35%`) of run meta-currency or unlock progress, show exact distance to the next unlock on the defeat screen, and make the next run visibly stronger. Defer concrete rates and caps to `/combat-balance`.
  - *Failure mode:* Keeping `100%` of run rewards on failure (erases the stakes of winning) or keeping `0%` in a high-attrition roguelite.
- **Silhouette Collection / Compendium ("The Missing One").** Display unowned enemies, relics, cards, or trophies as crisp silhouettes, label where each missing entry is found or earned, and award a clear completion milestone or set bonus.
  - *Failure mode:* Pure-RNG or permanently missable holes that turn collection curiosity into frustration.
- **Segmented Progress Map With Visible Horizon.** Show progression across discrete lit nodes or tiles (campaign stages, act maps, era timelines, hub wings) with a short first leg and an always-visible destination and reward preview on the horizon ([`screen-spec.md`](screen-spec.md), `theme.md`).
  - *Failure mode:* An endless, featureless road with no visible milestone or boss horizon.
- **Visible Bad-Luck Protection (Pity Floor).** For non-monetized in-game RNG (rare drops, shop rerolls, boss relics), guarantee the desired tier within `N` tries, **display the counter visibly**, and celebrate the guaranteed drop cleanly.
  - *Failure mode:* Hiding the pity counter (an invisible floor feels identical to broken RNG) or tying randomized drops to real-money payments.
- **Friends & `±1` Around-You Leaderboards.** Prioritize narrow social comparisons (Steam Friends plus `1` rank above and `1` below via Steamworks `Friends` / `GlobalAroundUser`, or local personal-best splits) on results screens instead of anonymous global rank `#48,291`.
  - *Failure mode:* Dumping players into an unachievable global board full of strangers or sending intrusive push-style nag prompts.

### Genre-Gated Optional Hooks (Paid-Steam Guardrails)

- **Between-Run / In-Game Ripening (Sims, Management, Cozy Only).** Let planted crops, crafting orders, or expeditions mature across in-game days or `1–2` completed runs with zero rot/decay punishment for returning late. *Never* lock core progression behind real-world wall-clock wait timers (`8–12h`) in a paid Steam game.
- **Deterministic Daily / Weekly Seed Mode (Optional Replayability).** Offer an opt-in rotating seeded challenge (*Slay the Spire* / *Spelunky* style) with a clear timer and participation credit. *Never* lock permanent gameplay content behind real-world FOMO expiry windows that punish offline or Steam Deck play.
- **Returning-Player Recap ("Welcome Back").** After a long gap or game update, greet returning players with a non-blocking objective/loadout reminder and concise *What's New* highlights — never a lecture or penalty. Restrict capped offline/rested loot bonuses strictly to idle or sim genres so absence is never more profitable than playing.
