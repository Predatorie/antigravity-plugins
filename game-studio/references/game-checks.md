# Game Development Verification Checks (50 Postmortem-Backed Tests)

Curated studio reference adapted from David Norman's *50 checks for game developers* ([davidnorman.dev/game-checks](https://davidnorman.dev/game-checks/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), based on the 2019–2025 extension of Claude Cardinal and Bruno Bouchard's game development postmortem research.

## Rules for Running These Checks

- Pick only the checks that match the game's **current lifecycle stage** and **genre** (plus applicable General checks). Never force playable-build tests onto a Day-1 doc scaffold.
- For each selected check ID: record the concrete test setup, actual observed result, and one recommended next step.
- **Never fabricate observations.** Mark any check you cannot execute or verify against a running build as `untested` with the reason.

---

## Stage 1 — Scope & Assumptions (`/new-project` -> `/spec-interview`)

Run these 5 high-leverage probes before locking `spec.md`:

- **039 — Smallest complete version:** What is the smallest vertical slice that proves the entire core loop end to end? Cut everything else from v1.
- **015 — Untested milestone assumption:** Which planned milestone depends on an unproven technical or design risk (e.g., multiplayer collisions, pathfinding density, camera readability)? Prototype that risk first before scaling content.
- **018 — Prototype keep-bar:** What concrete observable result makes the prototype worth keeping vs. pivoting or cutting?
- **041 & 044 — Content & combinatorial explosion:** Which promised feature multiplies asset/balance work fastest (extra classes, biomes, characters, or pairwise interactions)? Bound the matrix upfront.
- **043 — Feature becoming a second game:** Has any side system (crafting, meta-hub, minigame, editor) grown into its own separate game? Cut or narrow it (`042`: can the game lose that system and still work?).
- *(Also revisit during milestone planning: `016` release-pipeline wait time, `017` minimum rooms per mechanic, `040` reusing one space for a second challenge.)*

---

## Stage 2 — Technical & Tooling Invariants (`/new-project` -> `testing.md`)

Keep these 10 concrete checks in every project's test and release harness:

- **019 — Save survives offline services:** Disconnect network/telemetry/Steam; verify save and load still succeed cleanly with zero data loss.
- **020 — Save version migration:** Load a fixture from the previous shipped save version in the new build; verify clean migration or safe, non-destructive fallback.
- **021 — Minimum-spec busiest scene:** Profile the heaviest combat/particle scene on minimum-spec hardware (median, p99, and 1% low — never average FPS alone).
- **022 — Input device hot-swap:** Unplug or switch controller/keyboard mid-action; verify focus, prompts, pause behavior, and input recovery.
- **023 — Clean-machine build:** Verify the repo builds and tests from a clean checkout without undocumented local tools or global machine state.
- **024 — Deterministic seed replay:** For procedural/RNG games, verify the same seed reproduces the same layout and run sequence for debugging.
- **025 — Frame-rate-independent physics:** Verify identical jump height, dash distance, and cooldown timing at `30`, `60`, and `144+` fps (fixed timestep).
- **026 — Fast-projectile tunneling (CCD):** Fire the fastest projectile or dash at the thinnest wall/target; verify it never tunnels straight through.
- **047 — Rebuild-free balance tuning:** Verify core combat/economy parameters live in external data files and tune without recompiling code.
- **050 — Active-frame hitbox debug overlay:** Provide a dev-only toggle to pause on an active frame and render attack/hurtbox bounds over sprites/meshes to explain missed hits (`045` slowest edit loop, `046` missing-plugin resilience, `048` reproducible broken builds, `049` scripted vs. manual asset steps).

---

## Stage 3 — First-Playable Design, Playtest & Clarity Audits (`/aaa-game-director pass`)

Run genre-matching checks once a playable build exists; log gameplay/balance issues in `report.md` for `/combat-balance` or gameplay follow-up:

### Design & Balance Falsification
- **001 — Post-mastery choice:** Repeat one encounter `10` times after controls are mastered; verify meaningful tactical decisions survive once execution is automatic.
- **002 — Beginner death explanation:** Pause right after a newcomer's first death; verify they can name what killed them and the telegraph warning they missed.
- **003 — One-tactic dominance test:** Play `3` fights using only one default move; verify distinct enemy roles visibly force different responses before the swing.
- **004 — Decision-changing rewards:** Verify upgrade choices alter the player's next route or tactic rather than collapsing to one obvious pick.
- **005 — Fun before tutorial ends:** Skip opening text, hand over the controller, and watch whether the player repeats a core action by choice within the first minute.
- **006 — Anti-hoarding resource incentive:** Play a combat room hoarding consumables vs. spending early; verify upcoming refills or pressure make spending feel smart now.
- **007 — Quantified risk/reward shortcut:** Compare time saved vs. damage/death cost across safe and risky routes at full and low HP.
- **008 — Infinite crafting/economy loop:** Cycle buy -> craft -> sell `5` times; verify stock, pricing, and sinks prevent infinite-money exploits.

### Playtest & UX Clarity
- **027 — Playtest setup hygiene:** Verify save state, difficulty, and hardware settings are clean before a playtest so setup bugs do not invalidate observations.
- **028 — Colorless pickup/threat readability:** Inspect pickups, teams, and telegraphs in greyscale; verify shape and silhouette separate them without color alone.
- **029 — Uncoached comprehension:** Watch a fresh player with zero verbal coaching; note every hesitation or misread prompt.
- **030 — Off-route resilience:** Ignore the intended critical path (backtrack, skip triggers, spam inputs); verify quests, gates, and soft-locks hold.
- **031 — Interruption recovery:** Minimize, suspend, or pause mid-run and return later; verify the player can immediately tell their objective and state.
- **032 — Regression re-check:** Re-run yesterday's bug fix against the latest build to confirm it stayed fixed.
- **033 — Unambiguous ability copy:** Audit tooltips and ability text for phrasing that can be read two ways (especially additive vs. multiplicative effects).
- **034–035 — Player-friendly bug reports:** Ensure in-game feedback/logs capture state clues without requiring players to know internal jargon (`036` commit rationale, `037` clear patch notes).
- **038 — Locked-action explanation:** Every disabled or locked button/action must state exactly what requirement is missing.

---

## Stage 4 — Pre-Release Marketing Validation (`store-pages.md`)

Validate store assets with real viewers before launch:

- **009 — 5-second stranger thumbnail test:** Show the store capsule for `5` seconds, hide it, and ask a stranger what the player actually does.
- **010 — Muted silent-clip readability:** Mute a gameplay clip with captions hidden; pause on `3` frames to verify cause and effect stay in frame together.
- **011 — Trailer-to-playable promise timer:** Time a fresh save until the player performs the action shown in the trailer's opening shot.
- **012 — Blind peer screenshot test:** Mix one unbranded screenshot with `4` genre peers; check whether a viewer recognizes your game and what visual cue gave it away.
- **013 — Clip-to-demo tap count:** Start from a social clip on mobile; count taps and hesitations to reach the Steam page or demo.
- **014 — Genre-fan pitch check:** Give `3` fans of the genre your short pitch and check whether the mental game they describe matches what the player actually does most.
