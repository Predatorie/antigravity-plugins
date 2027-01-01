---
name: new-project
disable-model-invocation: true
description: Writes the standard doc set for a new game project - a root AGENTS.md pointer index plus doc/ (or an existing docs/) with spec.md, architecture.md, theme.md, art-bible.md, copyright_ip.md, localization.md, named-values.md, error-handling.md, testing.md, logging.md, audio.md, ai-assets.md, resources.md, notebook-brief.md and flow-brief.md. Asks for the tech stack and target platforms, runs /spec-interview into spec.md, writes the other docs from bundled templates, skipping files that exist, then offers the design stages one by one - theme pass, style anchor (Nano Banana), design framework, combat balance, first screen spec, localization plan (/localize plan), and the engine stage (/game-audio new or /redot-steam new). Does not create the engine project. The user commits.
argument-hint: <project-name>
---

# new-project

You are setting up the doc set for a new game project in the current directory. The
user passes the project name; you ask for the tech stack and target platforms. You run `/spec-interview`
to write the spec, then write the other docs from the templates bundled with this
skill, and a root `AGENTS.md` that points to each doc. Then you offer the design
stages, each of which is another skill (or Antigravity's built-in `image-generator`
for the Nano Banana style anchor). Success is a project that a new session can
open, read `AGENTS.md`, and find the rule for any topic in one hop.

`templates/` lives next to this SKILL.md. Resolve its absolute path from the skill's
base directory, which the harness gives when it loads the skill.

## 1. Get the inputs

1. **Project name.** Use the args as the name, trimmed. With no args, ask once in plain
   text: *"What is the project called?"* Write nothing until you have a name. Keep the
   name as typed (spaces and case) for `{{PROJECT}}`, which the docs use in prose.
   Make `{{PROJECT_ID}}` from it for paths and assembly names. Split the name into
   words at every character that is not a letter or digit. Capitalize the first letter
   of each word, keep the rest of each word as typed, and join them (`my cool game` and
   `my-cool-game` -> `MyCoolGame`, `GlyphRaid` stays `GlyphRaid`). When the result
   starts with a digit, put `Game` in front (`2048 Clone` -> `Game2048Clone`), because
   C# namespaces, Unreal modules and GameMaker asset names cannot start with a digit.
2. **Tech stack.** Ask with `AskUserQuestion`, header `Engine`: MonoGame, Redot / Godot,
   GameMaker, Unreal Engine. For Redot / Godot, ask a second question, header
   `Language`: C# or GDScript. The answers map to:

   | Answer | `{{STACK}}` | Template folder |
   | --- | --- | --- |
   | MonoGame | MonoGame (C#) | `monogame` |
   | Redot / Godot, C# | Redot / Godot (C#) | `godot-csharp` |
   | Redot / Godot, GDScript | Redot / Godot (GDScript) | `godot-gdscript` |
   | Unreal Engine | Unreal Engine (C++) | `unreal` |
   | GameMaker | GameMaker (GML) | `gamemaker` |

   When the user types a listed engine in Other (`Unreal`, `Godot`), map it to its row
   and ask only the follow-up that row still needs. When the user types another engine,
   say that this skill has templates only for these five stacks, and stop.
3. **Target platforms.** Ask with `AskUserQuestion`, header `Platforms`, with recommended
   default first: `(Recommended) Windows and Linux`, `Windows, Linux, and macOS`, or
   `Windows only`. Strip any `(Recommended) ` prefix and save the plain platform list
   (for example `Windows and Linux`) as `{{PLATFORMS}}` so templates and build rules do
   not generate unused OS packaging scripts, entitlements, or native-library paths.
4. **Doc folder `<docroot>`.** Use `docs/` when it exists and `doc/` does not. Otherwise
   use `doc/`.

## 2. Write the spec

When `<docroot>/spec.md` exists, skip this step and record it as skipped. When only
`./SPEC.md` exists (an earlier run that `/spec-interview` wrote to its default path),
move it to `<docroot>/spec.md` and record it as moved.

Otherwise invoke `/spec-interview` with this brief as its args:

> *<name>, a <stack> game targeting <platforms>. Write the spec to <docroot>/spec.md. For the Design direction
> section, point to <docroot>/theme.md, which owns the theme, and do not repeat it. Probe core-loop and
> return-session retention hooks (1–3 fitting options from `mechanics-hooks.md`, or `N/A`) plus the 5
> Day-1 scope/assumption checks (`039`, `015`, `018`, `041`/`044`, `043`) from `game-checks.md`.*

`/spec-interview` ends with "Stop". In this skill, that stop ends only the interview:
after it writes the spec, go back to this file and do step 3 in the same turn. When it
wrote `./SPEC.md` and not `<docroot>/spec.md`, move the file to `<docroot>/spec.md`.
When the user stops the interview before the spec exists, still write the other docs,
and report `spec.md` as not written, with the command to run it later.

## 3. Write the docs

For each file in `templates/common/` and then `templates/<stack folder>/`:

1. Make the target path `<docroot>/<file name>`.
2. When the target exists, do not read or change it. Record it as skipped.
3. Otherwise read the template, replace every `{{PROJECT}}`, `{{PROJECT_ID}}`,
   `{{STACK}}`, `{{PLATFORMS}}`, and `{{DOCROOT}}`, and write the target.

Then do the same for `templates/AGENTS.md`, with the target `./AGENTS.md`. When
`AGENTS.md` exists, do not change it. Render the template's `## Pointers` section
with the tokens replaced, and show it in the step 5 report, so the user can paste
it into their `AGENTS.md`. Without those pointers a new session cannot find the docs.

After the writes, search the written files for `{{`. A hit is a template bug: name the
file and the token.

## 4. Offer the design stages

Each stage is another skill. This skill gives only the order, the offer and the brief:
every rule of a stage is in that stage's own skill. Offer the stages in this order.
`<stack>` is the stack from step 1, and `<kebab-name>` is the name in kebab case.

| Stage | Skill | Offer when | Writes | Brief (the skill's args) |
| --- | --- | --- | --- | --- |
| Theme pass | `/aaa-game-director` | `spec.md` exists | `<docroot>/theme.md` | *design - The theme only: fill `<docroot>/theme.md` for <name> from `<docroot>/spec.md`. Lock mandatory padding, margin, and breathing-room floors for every panel, HUD scrim, toast, card, modal, and nested frame (no exceptions). Lock uniform left-to-right pane flow with 16 px scrollbar gutters, and same-scale localized heading font parity across all target scripts. Lock sharp, crisp, optically aligned icons using the asset clean-up and normalization process in `<docroot>/art-bible.md` (single-pass normalization, `6-8%` transparent bleed padding on smooth/painted icons, clean alpha borders, and the right filtering for the art style: linear mipmaps and antialiased shapes for smooth/painted UI; integer nearest-neighbor for pixel art). The stack is <stack>.* |
| Style anchor | `image-generator` (Nano Banana) | `theme.md` exists | `<docroot>/art/style-anchor.png` | Generate one master style-anchor concept image for `<name>` strictly matching `<docroot>/theme.md` palette, lighting, and mood, and save it to `<docroot>/art/style-anchor.png` (keep `<docroot>/art/` documentation-only; copy any runtime backdrop such as `title_backdrop.png` into `assets/art/` inside a declared shipping root). |
| Design framework | `/aaa-game-director` | `spec.md` exists | `<docroot>/design/<kebab-name>.md` | *design - Write the design framework for <name> from `<docroot>/spec.md`. The stack is <stack>. Section 1 Meta loop: pick 1–3 fitting return-session hooks from `mechanics-hooks.md` Section 6 (or mark `N/A`). Section 3: the first level or play space only. Section 4: the whole game.* |
| Combat balance | `/combat-balance` | `spec.md` exists and the game has combat (see below) | `<docroot>/design/combat-balance.md` and its sheet | *Balance the combat of <name>.* Add *The project has no code yet.* when the engine project does not exist. |
| First screen | `/aaa-game-director` | `spec.md` exists | One file in `<docroot>/design/` | *design - Write a screen spec for the <screen> of <name>. The stack is <stack>.* |
| Localization | `/localize` | `<docroot>/localization.md` exists | The Target languages section of `<docroot>/localization.md` | *plan - <name> is a <stack> game with no strings yet.* |
| Pixel-art pipeline | `/pixel-art-pipeline new` | `<docroot>/art/style-anchor.png` exists and the game is 2D pixel art | `tools/*.py`, `tools/aseprite_import_strip.lua`, plus MonoGame `world_lit2d.fx` / `WorldLightPool` templates | None |
| Engine stage | `/game-audio new` (MonoGame), `/redot-steam new` (Redot / Godot) | See below | Code in the engine project | None |

For each stage:

1. **Offer it.** Ask with `AskUserQuestion`, header `Stage`, with three options: run
   it, skip it, or end the stages. Name the stage and what it writes in the question.
   On "end the stages", record this stage and each later one as skipped, and go to
   step 5. In the offer of the theme pass, say that the framework and screen stages
   propose the tokens they need when the theme pass is skipped.
2. **Run it.** On "run it", invoke the skill with the brief. For the first screen, first
   ask in plain text which screen (for example the title screen or the HUD).
3. **Come back.** A stage's skill ends with a stop or a report. In this skill that ends
   only the stage. Record the files it wrote and each item that its skill says to show
   in the reply, come back to this file, and offer the next stage in the same turn. A
   stage that fails, or that the user interrupts, also ends only that stage.

**Combat.** Read the `Genre lock:` line that opens section 2 of the framework spec.
Offer the combat balance stage when it says `Combat stage: yes`, and record the stage
as "no combat" when it says no. With no such line, because the framework stage was
skipped or did not finish, offer the stage when `<docroot>/spec.md` describes combat,
and record "no combat" when it does not.

**Engine stage.** It does not read the spec. The engine project exists when:
- MonoGame: a `*.csproj` under the cwd references `MonoGame.Framework.*`.
- Redot / Godot: the cwd has a `project.godot`. `/redot-steam new` is for a game that
  ships on Steam, and it creates a branch; say both in the offer.

The other stacks have no engine stage. `/game-audio new` needs a git repo with a clean
tree, and this skill does not commit. So offer it only when the engine project exists,
the cwd is a git repo, and `git status --porcelain` prints nothing. In every other case
do not offer the engine stage: put its command in the report, with what it waits for
(the engine project, or a commit of the new files).

## 5. Stop

Report the docs in two lists, written and skipped, with paths. Then report each stage
with one state:
- done: the files it wrote, and each item that its skill says to show in the reply;
- skipped, not offered, no combat or failed: the command that runs it later, alone, in
  a new session. The command is the stage's skill and its brief, with the tokens
  replaced.

Then say: *"Review the docs, fill in the open items each one lists, then commit."*

Do not commit, run `git init`, create the engine project, or start building, except
for what a stage does that the user accepted.

## Failure modes

- A template folder or file is missing → write the rest, and name the missing file as a
  skill bug.
- The cwd is the home folder or the root of the file system → ask once whether to
  continue there, because the skill writes `AGENTS.md` into the cwd.
- `/spec-interview` cannot write to `<docroot>/spec.md` → report it, and continue with
  step 3.
- `<docroot>/spec.md` does not exist at step 4 → offer none of the four design stages,
  which read the spec, and put their commands in the report. The localization and
  engine stages keep their own tests.
- A stage fails or the user interrupts it → record what it wrote as "failed", and offer
  the next stage.
- The user picks a stack and then changes it after some docs exist → the re-run skips
  the docs that exist. Tell the user to delete the stack docs (`architecture.md`,
  `localization.md`, `testing.md`, `audio.md`) and `AGENTS.md` first, then run the skill
  again, and to change the stack in `spec.md` by hand. Both name the stack.

## Non-goals

- Creating or configuring the engine project, the solution, or the git repo.
- Committing, pushing, or opening a PR.
- Changing a doc that exists, on the first run or on a re-run. A stage that the user
  accepted is the exception: each stage of `/aaa-game-director` can change
  `theme.md` and the Sound list of `audio.md`, and the localization stage writes the
  Target languages section of `localization.md`.
- Apps or tools that are not games. The templates assume a game.
