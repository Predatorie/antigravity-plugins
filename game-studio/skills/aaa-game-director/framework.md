# Framework

Read this from step 3 of [`SKILL.md`](SKILL.md) for a framework run. Write
all eight sections, scoped to what the request covers. Sections 6-8
come after the deliverables only to keep the older section numbers; write
them before you fill the parameter tables of section 5, which take their
values too.

### 1. Vision and core loop
- **Elevator pitch:** the narrative and gameplay hooks.
- **Primary loop:** moment-to-moment actions, for example
  Explore -> Engage -> Acquire -> Upgrade.
- **Meta loop:** what the primary loop pays out (XP, currency, parts), what
  the long-term loop spends it on, and what that gives back to the next run.
  Consult [`mechanics-hooks.md`](mechanics-hooks.md) Section 6 to pick 1–3
  Steam-safe return-session hooks (fail-forward carryover, visible progress
  map, silhouette compendium, visible pity floor, Friends `±1` leaderboard)
  or mark `N/A` for linear/narrative games.
- **Signature moment:** the one action the game is built around, how often
  it happens (in a minute for a fast action, in a session for a slow one),
  and the feedback of section 4 that marks it.
- **Session flow:** entry -> preparation -> play -> results, with the
  expected session length, and the behavior on pause, pad disconnect,
  handheld suspend and a quit in the middle of a run.
- **Pillars:** 3-4 non-negotiable rules. Trace each later decision back to
  a pillar.

### 2. Mechanics and systems
These bullets fit an action game. Read [`genres.md`](genres.md) first: it
locks the genre, and for another genre it says which bullets stay and what
replaces the others. When diagnosing loop tension, reward cadence, defeat-screen
retry, or replayability hooks, read [`mechanics-hooks.md`](mechanics-hooks.md).

- **Movement kinematics:** velocity curves, acceleration and deceleration,
  jump arcs (apex height, time to apex, gravity scale on fall), coyote time,
  input buffer, mantle, dodge/dash with i-frames, rumble and haptics.
- **Combat and interaction:** hitboxes and hurtboxes, frame data
  (startup / active / recovery), cancel windows, combo paths, target lock
  rules, and the resources (stamina, mana, heat) with the pool size and
  the refill rate of each. Frame data is in ticks of 1/60 s, with ms beside
  each value.
- **Enemy AI:** aggro state machine (idle -> alert -> engage ->
  search -> reset), flanking and token systems that cap simultaneous
  attackers, telegraph lead times per attack, dynamic escalation triggers.
  Give the perception values (sight cone angle and range, hearing radius),
  the architecture (state machine, behavior tree or scripted) with its
  reason, and what each difficulty mode changes: behavior, numbers or both.
- **Balance intent:** for a genre with a combat stage, the balance write-up
  of `/combat-balance` owns damage, HP, hit chance, time-to-kill,
  time-to-die, mitigation, healing, the cost of each attack and the combat
  growth curves. This spec holds none of those numbers. It gives their
  intent in words: the archetypes, how long a fight against each is meant
  to feel, and the feel of each difficulty mode. List the lines of the
  project's `spec.md` that hold combat numbers, without the values. Link to
  `combat-balance.md` in the design folder as the file that
  `/combat-balance` writes, and do not say if it exists yet.

### 3. Level and environment
- **Greybox layout:** arenas, sightline lengths, verticality, cover density
  and navigation flow. Give metrics in units tied to player size and jump
  distance.
- **Critical path:** the route most players take, each choke point on it,
  and the fallback at that point (detour, hint or checkpoint).
- **Encounters:** for each arena, the enemy mix, the wave order and the
  spawn points.
- **Teaching beats:** where each mechanic is introduced with no threat,
  practiced under low threat, and tested.
- **Pacing curve:** map intensity across
  Breather -> Tease -> Escalation -> Climax/Boss -> Resolution, with the
  expected duration of each phase.
- **Signposting:** light guiding (contrast, color warmth), leading lines,
  audio cues, breadcrumb placement, landmark visibility.

### 4. UI and HUD pass
Write the "Whole game" rules of `SKILL.md` once: the teaching prompts, the
comfort limits and the accessibility settings table.

- **A UI pass across named screens:** apply the "Each screen" rules of
  `SKILL.md`, and for a 2D game the rules of `ui-2d.md`, to each of those
  screens.
- **A whole game:** list its screens with one line each (what the screen is
  for, and what opens it), and apply the rules only to what the screens
  share: the frame, the focus style and the regions of the HUD. A screen
  spec owns the detail of each screen.

### 5. Implementation deliverables
- **Parameter tables:** movement speeds, timings and AI values, or for
  another genre the numbers of its "In place" items in `genres.md`. Cite a
  number that a project file owns. Damage and HP tables are in the balance
  write-up; link to it.
- **Component structures:** state machines, class or component layout, and
  UI trees in the format chosen in step 1.
- **Budgets:** the target frame rate (median and p99/1% low) for each platform,
  and the most AI agents active at one time. Frame data stays in ticks of 1/60 s
  at every frame rate. The UI budgets are under Display in `theme.md`. For 3D
  projects, set triangle, LOD, bone, draw-call, and compression budgets from
  `game-studio/references/3d-optimization.md`.

### 6. Art direction
Read [`art-direction.md`](art-direction.md). Write or audit the game's
`art-bible.md` (in `doc/` or `docs/`): pillars of the look, references, value and colour
script, lighting, shape language and silhouette, the readability ladder, the
VFX importance scale, animation, ambient life, the UI material family,
screen transitions and asset sources. This section gives the summary and the
path; the art bible holds the detail.

### 7. Juice
Read [`juice.md`](juice.md). Give the event table (event, visual, sound,
rumble, hit-stop, shake) for the game's main events, the trauma and hit-stop
values, the squash and anticipation values, and the forgiveness and input
response numbers that apply to the genre. Mark the ones that do not apply
`N/A`.

### 8. Audio
Read [`audio-design.md`](audio-design.md). Give the bus layout and the
ducking, the loudness target, the voice limit and variation rules of each
cue group, the UI sound family, the music layers and their triggers, and the
rumble presets. Name new cues as the Sound list of `audio.md` does.
