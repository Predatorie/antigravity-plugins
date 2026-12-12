---
name: localize
description: >-
  Localizes a game from en-US with AI: picks the target languages from live
  Steam data, runs a fully automated parallel translation and fresh-agent review
  workflow (via run_workflow) with a glossary and deterministic validation, and
  checks every table for missing keys, broken placeholders, length and plural
  forms. Use for /localize plan, /localize translate <language>, /localize
  check, the localization stage of /new-project, or a request to choose,
  translate or check a game's languages. Does NOT trigger for setting up an
  engine's localization system (the project's localization.md and the engine's
  own tools cover that), or for English text edits (/humanize).
argument-hint: plan | translate <language> [<table or keys>] | check [<language>]
---

# localize

You localize a game whose source text is en-US. By default, `/localize translate` runs a
**fully automated end-to-end pipeline** using `run_workflow`: parallel translator agents
draft every batch, deterministic checks validate and auto-repair failures, and a fresh
reviewer agent inspects every batch with zero manual copy-pasting. Manual prompt-file
review (pasting into another model family) remains available when the user asks for it or
when `run_workflow` is unavailable. The scripts in `<skill dir>/scripts/` hold the data
pull, the reusable workflow runner, and the table check, so every number and every pass
or fail in your report comes from a script run. `<skill dir>` is this file's folder.
Run the scripts with the first of `python3`, `python` and `py -3` that runs Python 3: on
Windows, `python3` can be the Microsoft Store alias.

## Find the project (every mode)

1. **Doc folder `<docroot>`:** `docs/` when it exists and `doc/` does not, otherwise `doc/`.
2. **Stack:** `project.godot` -> Redot / Godot (C# when a `*.csproj` is beside it, else
   GDScript); a `*.csproj` that references `MonoGame.Framework.*` -> MonoGame; a
   `*.uproject` -> Unreal; a `*.yyp` -> GameMaker. None -> ask with `AskUserQuestion`,
   header `Engine`. An engine outside this list has no template: say that this skill
   supports only these stacks, and stop.
3. **`<docroot>/localization.md`:** when it is missing, write it from
   `<skill dir>/../new-project/templates/<stack folder>/localization.md` (the folder names
   are in the stack table of `../new-project/SKILL.md`), with the tokens replaced as that
   skill does. Say that you wrote it.
4. **Mode:** the first word of the args. None -> `plan` when the Target languages section
   is missing, else ask which mode.

The skill owns these parts of the project, and no other place holds them:

| Path | Holds |
| --- | --- |
| `## Target languages` in `localization.md` | the chosen languages, their codes, tiers, register and status |
| `<docroot>/localization/glossary.csv` | header `en,<code>...,note`: names and terms, `KEEP` for a term that stays English |
| `<docroot>/localization/strings-meta.json` | `{key: {"context", "max"}}`: what each string is, and its max length in characters |
| `<docroot>/localization/work/<code>/` | the batches of a translation in progress; delete it after the merge |

When you create `<docroot>/localization/` in a Redot / Godot project, also write an empty
`.gdignore` in it. The docs folder is inside `res://`, and without it the editor imports
`glossary.csv` as a translation table.

## /localize plan

1. **Pull the data.** Run `<skill dir>/scripts/fetch_market.py --out
   <temp>/localize-market`, where `<temp>` is the session's scratchpad folder, or the
   system temp folder. It makes about 200 requests with a 0.4 s gap: about two minutes,
   with its own stop at 300 s. Run it in the background, or with a Bash timeout of
   360000 ms.
   - Exit 0 -> use its table.
   - Exit 1 -> use its table, and say how many games each count is out of.
   - Exit 2 or no network -> use `<skill dir>/references/market-snapshot.md`, and give its
     date.

   Done when you have one table: language, survey share, top count, indie count.
2. **Rank.** Put each non-English language in the first tier whose rule it meets:

   | Tier | Rule |
   | --- | --- |
   | 1 | share of 4% or more |
   | 2 | share of 2% or more, or of 1% or more when 80% or more of the indie games with data ship it |
   | 3 | share of 1% or more |

   Show the table with the tiers, and list the other rows as untiered. Under it, say what
   each column measures, from the snapshot's section "What each column measures". Take
   each number in that text (survey month, indie row count, overlap) from this run's
   header, not from the snapshot. Do not explain a gap between share and game count
   without a source.
3. **Choose.** Ask with `AskUserQuestion`, `multiSelect`, header `Languages`: one option for
   each tier, with its languages named, tier 1 first and marked as the recommendation.
   Then ask for the register (formal or informal address) of each chosen language in plain
   text, in one message.
4. **Write.** Write the `## Target languages` section of `localization.md` after its
   project choices section, or at the end. When the section exists, replace it, and keep
   each Code and Status it already has.
   - A line with the date and the data source (the survey month, or the snapshot date).
   - A table: Language, Code, Tier, Survey share, Register, Status. Status is `planned`.
   - **Code:** the form the project's tables already use. With no tables yet, BCP 47
     (`zh-CN`, `pt-BR`, `es-ES`), written with `_` in a Redot / Godot project (`zh_CN`).
     Each later run reads the code from this table and reuses it.

   Remove the open item that names target languages, when there is one. Search
   `<docroot>/*.md` for other lines that set the game's languages ("English only"). Leave
   each one, and list it in the report as a conflict for the user, with `file:line`.
5. **Report.** Give the tier table, the chosen languages, and these items:
   - **Fonts:** list the project's font files (`*.ttf`, `*.otf`, and the engine's font
     resources) and the fallback chain the theme or code sets. For each chosen language,
     probe each font for a sample letter (`中` zh, `あ` ja, `한` ko, `Ж` ru, `ł` pl, `ş` tr,
     `ñ` es, `ã` pt, `é` fr, `ß` de, `ก` th, `ع` ar) with `fc-query --format=%{charset}` or
     fontTools, and report "covers" or "lacks" for each font. With no probe tool, list the
     fonts and say that coverage is not verified.
   - **Steam AI disclosure:** AI-translated text that ships is content that players
     consume. As read on 2026-11-16, Valve's Content Survey names localization in that
     list, so declare it there:
     https://partner.steamgames.com/doc/gettingstarted/contentsurvey
   - **Store page:** translating the store page is not part of this skill. Say that it is an
     open decision, and name the store page files in `<docroot>` when there are any.

## /localize translate <language> [<table or keys>]

The language must be in the Target languages table; take its Code from there. When it is
not in the table, ask whether to add it (with a tier from the last plan), or stop. The
scope is every table, or the one table or the list of keys that the args or the user name.

1. **Find the tables.** Read the Format line of `localization.md`. When it has none, look
   for the stack's tables (Godot CSV with a `keys` column, `.po`/`.pot`, `.resx`, one
   JSON per language). Done when you have each source table
   in scope and its target table or column (missing is fine: step 7 creates it).
   - No table, and the code holds player-facing literals -> stop. Report the files and
     lines you found, and say that moving text into tables comes first and is not part of
     this skill.
   - **Plural pattern:** find how the game shows counts (plural objects, `.po` plurals,
     a key per form such as `_ONE` / `_MANY`). When it holds fewer forms than this
     language needs (the `PLURALS` table in `check_strings.py`),
     the fix is a code change: list the keys in the report, and translate the forms the
     game has.
2. **Glossary.** When `glossary.csv` or its column for this code is missing, create it,
   and propose terms from the source: proper names, the game's own words, and UI words that
   repeat. Show them, ask which stay `KEEP`, then fill the column. Done when every proposed
   term has a value.
3. **Meta.** Add each key in scope that has no entry to `strings-meta.json`. Take the
   context and max from the table when it has them (resx `<comment>`, po `#.`). Otherwise write the context from the code that reads the key; when no code
   names the key, look for the prefix that code builds it from (`"DAWN_%d" % day`), else
   write it from the English text and set `"flag": "context"` in the draft. Leave out
   `max` where nothing gives one.
4. **Batch and draft (automated via `run_workflow`).** The keys to translate are the keys
   in scope with no target text, plus any key the user names. Split them by table into
   batches of at most 140–200 entries (use smaller batches of ~20–25 for long-prose tables
   such as codex, lore, or dialogue so output stays compact). Write each batch to
   `work/<code>/<table>-NN.json` as `[{"id", "source", "context", "max"}]` (omit `max`
   when there is none), plus `work/<code>/manifest.json` as
   `{"tables": [{"table": "<table>", "batches": ["<table>-01.json", ...]}]}` (paths may be
   absolute, CWD-relative, or `work/<code>/`-relative).
   - **Run `<skill dir>/scripts/workflow_translate.py` through `run_workflow`** with
     `model="inherit"` (do not downgrade translation quality to `flash`), in parallel waves
     (default `wave_size: 7`), with per-worker error handling and resumability (skip
     batches that already have a valid `*.draft.json` / `*.final.json`).
   - **Two-stage consistency:** pass tables that reference other tables' names (for example
     `quests`, `recipes`, or `dialogue` referencing `enemies`, `items`, or `spells`) in
     `dependent_tables` (and optionally `name_tables` / `name_field_suffix`; when
     `name_tables` is omitted, all non-dependent tables are mined by default). The workflow
     drafts core tables in Stage 1A, extracts the translated entity/item names, and injects
     matching names into Stage 1B prompts.
   - **Deterministic check + auto-repair:** immediately after each batch draft returns via
     `finish`, validate ID coverage, `check_strings.py`, project font/charset rules,
     inline-token parity, glossary `KEEP` terms, and `max` caps. Send only failing entries
     back on the same stateful agent (up to 2 repair turns) before writing
     `<table>-NN.draft.json`.
   - Done when every batch has a passing `<table>-NN.draft.json` covering every id.
5. **Review (automated fresh-agent pass by default).**
   - **Default (`review_mode: "agent"`):** Inside the same `run_workflow` run, dispatch a
     **fresh** agent (`model="inherit"`, no shared conversation history with the
     translator) per batch using the Review prompt in `<skill dir>/references/prompt.md`.
     Save its JSON fixes to `<table>-NN.reply.json`. Validate every suggested fix
     individually against the full batch through `check_strings.py`, exact-match glossary
     `KEEP` guards, charset/token checks, and `max` caps (while the reviewer prompt checks
     broader glossary and register consistency); reject any fix that fails validation,
     record taken and rejected fixes in `<table>-NN.review-report.json`, and write
     `<table>-NN.final.json`.
   - **Optional manual paste (`review_mode: "prompt-file"`):** Use only when the user
     explicitly asks to review in another model family by hand, or when `run_workflow` is
     unavailable. Write `<table>-NN.review-prompt.md`, give the user the file paths, stop
     and wait, then filter the saved `<table>-NN.reply.json` with the same checks.
   - **Optional skip (`review_mode: "skip"`):** When the user skips review, copy drafts to
     `<table>-NN.final.json` and record the language as `not reviewed`.

   Done when every batch has a `<table>-NN.final.json`.
6. **Merge.** Write each final batch into its target table in the table's own format. Keep
   every other column, key, comment and byte.
   - **CSV:** add the column with a text edit, not a CSV library rewrite: each line stays as
     it is, plus `,<cell>`. Quote the cell when the source cell is quoted, or when it holds
     `,`, `"` or a line break. Keep the line endings and the final newline.
   - **`.po`:** keep the target's header. When the target does not exist, create it with
     `msginit --no-translator --locale=<code>` from the `.pot`. With no `msginit`, stop and
     ask.
7. **Make it load.** A table the game does not load shows nothing. Redot / Godot: the
   editor's import writes a `.translation` file per column beside the CSV (`ui.csv` ->
   `ui.<code>.translation`); add its `res://` path to
   `internationalization/locale/translations` in `project.godot`. Other stacks: follow
   `localization.md`, or the code that sets the language. When the game has no way to
   load or pick the language yet, list it in the report as open.
8. **Check and project tests.** Run `/localize check <language>` (below). Fix each FAIL
   in the table, and run it again until exit 0 (or, for a partial run, only "no
   translation" outside scope). Then run the project's full build, format check, unit/UI
   layout tests, and any demo/build-flavor contract tests. When a layout-fit test flags an
   overlong string, tighten the translation **and** record its discovered `max` cap in
   `<docroot>/localization/strings-meta.json` so every later language obeys it up front.
9. **Status and report.** Set the Status: `drafted <n> of <total>` for a partial run, then
   `reviewed` or `not reviewed`, then `checked <date>`. Collect draft flags and review
   counts from `work/<code>/` before deleting `<docroot>/localization/work/<code>/`. Report:
   - the keys translated in each table, out of its total;
   - the flags from the drafts (`length`, `context`, `glossary`, `culture`), each with its
     key;
   - the fixes taken and the fixes kept back, with the reason;
   - the check output, leaving out "same as the source" for `KEEP` terms;
   - the plural keys from step 1, and the load step from step 7 when it is open;
   - the work folder to delete;
   - **Native check:** the translation is not verified until a native speaker reads a
     sample of about 50 strings in the game.
   - **Screenshot pass:** a length check counts characters, so look at each screen in the
     game for overflow and missing glyphs.
   - **`/humanize`:** it scans English text, so it does not cover the translated strings.
     The native check takes its place for this language.

## /localize check [<language>]

Check each language of the Target languages table whose Status is not `planned`, or the
one named; list the planned ones as not started. Run `<skill dir>/scripts/check_strings.py`
once for each table and each language, with `--meta <docroot>/localization/strings-meta.json`
when it exists:

- per-language files (JSON, resx): `--source <en file> --target <code file> --locale <code>`;
- a CSV that holds all languages: `--source <csv> --target <csv> --source-col en
  --target-col <code> --locale <code>`;
- gettext: `--target <code>.po --locale <code>`.

Report each run's FAIL, WARN and NOTE lines with its exit status, grouped by language. A
WARN "same as the source" is a decision for the user: keep the text, or translate it. Exit
2 is a table the script cannot read: name the file and the error.

## Stage contract

When `/new-project` runs this skill as its localization stage, it runs `plan` only, because
the project has no strings yet. End with the step 5 report: those are the items for
`/new-project` to show.

## Non-goals

- Moving hard-coded text into string tables, setting up the engine's localization system,
  and adding plural forms to the code. `localization.md` holds those rules.
- Translating the store page, audio or images.
- Calling external third-party APIs directly from scripts. Automated drafting and review
  run inside Antigravity via `run_workflow` (or manual prompt files when requested).
