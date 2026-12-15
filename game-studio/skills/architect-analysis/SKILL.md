---
name: architect-analysis
description: Writes a file:line-cited architecture doc for a .NET or C++ codebase, or a Godot or Redot GDScript project, to doc/architecture.md under the scope root, or docs/architecture.md when the project uses docs/. Takes an optional path that narrows the scope. Five parallel section analysts draft it, one independent skeptic per section audits every claim, a citation checker validates every path:line, and one final checker audits the text no skeptic saw. Use for /architect-analysis or whenever auditing an existing codebase's architecture.
---

# architect-analysis

You are producing the canonical architecture document for a codebase — the `architecture.md` in the project's doc folder, which project `AGENTS.md` files list as mandatory context reading. The user wants a deep, verified snapshot of what the code actually is: every claim in the doc must be backed by `file:line` evidence and must survive an adversarial audit before it is written. Success is a doc a new engineer can trust cold, sitting at `<scope-root>/<docroot>/architecture.md`. The run asks once before it starts the subagents, and again before it overwrites an existing doc.

## 1. Resolve scope and preconditions

1. **Scope root.** No args → the current working directory. One arg → a path, absolute or relative to CWD; resolve it. If the resolved path does not exist or is not a directory, report that and stop — do not fall back to CWD. Ignore any further args with a one-line note.
2. **Stack.** Read the Detect part of [`stack-dotnet.md`](stack-dotnet.md) (.NET and C++) and of [`stack-godot.md`](stack-godot.md) (Godot or Redot, GDScript). Each one says when its stack is in the scope. Use the rest of a stack file only when its stack is in the scope. A scope can hold both stacks. If it holds neither, report that the scope contains no analyzable code and stop. Write nothing.
3. **Search excludes.** In every search of this run, leave out the folders that git ignores, `.agents/`, `.gemini/`, and the folders on the **Search excludes** line of each stack file in use.
4. **Citation root.** The scope root, or the project root when a stack file sets one above the scope root. Every citation is relative to the citation root.
5. **Doc folder `<docroot>` and existing doc.** Use `docs/` when the scope root has it and has no `doc/`. Otherwise use `doc/`. Check whether `<scope-root>/<docroot>/architecture.md` exists. Note it — the overwrite confirmation happens in phase 6, not here.
6. **Git metadata (best-effort).** Capture the current branch and short commit hash for the doc header. Not a git repo → omit them silently; this is not a precondition.
7. **Announce and ask.** State the resolved scope root, the stacks found, the section plan (the five analyst sections plus Overview and Findings in phase 5's template) and the subagent count: five analysts, five skeptics and one checker (`Model: "inherit"`), plus one inventory subagent (`Model: "flash"`) when the tree has more than 30 source files. A failed subagent starts once more, in place of the first. Ask once in plain text (yes/no) before phase 2 starts any subagent. On no, stop and write nothing. After a yes, the run is autonomous until the write step.
8. **Run folder.** After the yes, make a new, empty folder for this run under `<Artifact Directory Path>/scratch/architect-analysis-<timestamp>/` (or the system temp folder when outside a conversation scratchpad). It must stay outside the scope root. Each hand-off file of the run goes there, so the scope stays untouched until the write step.

## Agent rules

A subagent sees its prompt and nothing else of this file. Each subagent of this run uses `TypeName: "self"` so it can read files, run read-only search commands, and write hand-off files in the run folder. Copy these rules into the prompt of each subagent, and write the real path or list in place of each `<...>`:

- **Paths.** The scope root is `<scope root>`. The citation root is `<citation root>`. The run folder is `<run folder>`, and `inventory.md` in it is the inventory of the scope.
- **Read only in scope.** Change no file under the scope root. Write only the hand-off files that your prompt names, inside `<run folder>`.
- **Prove from the text.** Prove each claim from the files, by reading and searching. Run no engine, build, test or script of the project. When only a run can prove a claim, leave it out of the section and record it as "needs a run", with the command that proves it.
- **Evidence.** Evidence is a line of code, config or script under the citation root. A line of a doc proves only what that doc says. Do not open `<the architecture.md that this run replaces>`.
- **Citations.** Write a citation in backticks as `path:line` or `path:line-line`, with a path relative to the citation root and forward slashes.
- **Search excludes.** Leave out of each search: `<the search excludes>`.
- **Dependencies.** For code that the project did not write (the inventory names it), give the name, the version and where the project uses it. Do not analyze its code.
- **Word search.** Use `grep -rw` with `--exclude-dir` for `.git` and for each search exclude (or `rg -w` with `--glob` excludes; on Windows PowerShell, use `rg -w` or Git Bash `grep`). `\b` in `git grep -E` matches nothing on macOS.
- **A count carries its command.** With each number that a search gives, give the search command, so the next subagent can run it again.
- **Hand-off.** Write your full output to your files. Return their paths and a few lines on what they hold.

## 2. Inventory sweep

Build a structured inventory of the scope before any analysis, and write it to `inventory.md` in the run folder. For a small tree (roughly ≤ 30 source files, counted as each stack file's Detect part says and added up over the stacks) do this inline; otherwise invoke one subagent via `invoke_subagent` with `TypeName: "self"`, `Model: "flash"`, `Role: "Codebase Inventory Collector"` — this is mechanical collation, no judgment.

The inventory must capture:

- Top-level folder map with file counts by language.
- Every item in the Inventory part of each stack file in use. An inventory subagent does not see that file, so copy the items into its prompt.

The inventory is a briefing, not a listing. For a long list of like items (each class, each scene), it gives the count and the search command, not the items. For a dependency, it gives what the manifest says and none of its files.

## 3. Section analysis (parallel analysts)

Invoke **five analysts in parallel** (single turn, five `invoke_subagent` calls with `TypeName: "self"`, `Model: "inherit"`, `Role: "Architecture Analyst S1"` through `"Architecture Analyst S5"` — never downgrade analysts). Each prompt includes: the agent rules, the section's charter copied from each stack file in use, and these standing rules:

- Every claim must cite evidence as `path:line` (path relative to the citation root). A claim you cannot cite, you do not make.
- Describe what is. Do not propose redesigns or refactors.
- **Scope.** The section holds what a new engineer needs to work in the code. Where the charter asks for each item of a set, give each one as a table row. For any other set of like items (each file of a kind, each use of a helper), give the count, its command and the items that differ from the rest or carry a risk.
- Each sentence, each table cell and each edge of a diagram states a claim from the claims list.
- Draft prose in ASD-STE100, about 80% strict: active voice, short sentences with one idea each, one topic per paragraph, plain approved words ("use", not "utilize"), same word for the same thing every time. Keep code, identifiers, paths, quotes and citations unchanged.
- Write four files in `<run folder>`, with `N` as the section number:
  - `section-N.md`: the drafted markdown section.
  - `claims-N.md`: one line per claim, as `C<n> | claim | citation`, and `| command` for a count.
  - `risks-N.md`: the **risk/violation candidates** found while working, one line each, as `R<n> | finding | citation | one-line impact`. These feed the Findings section.
  - `notes-N.md`: each "needs a run" claim with its command, and what you left out of the section on purpose.

The five sections are the same for every stack. Each stack file's Section charters part gives the charter of each one, and an analyst does not see that file, so copy the section's charter into its prompt, with the part's opening note when it has one. For a scope with both stacks, the analyst gets both charters and writes one section.

1. **Projects & dependency graph**
2. **Layers & boundary violations**
3. **Patterns, idioms & tech stack**
4. **Entry points & data flow**
5. **Security & risk posture**

## 4. Adversarial audit (skeptic per section)

For each completed section, invoke **one independent skeptic** (parallel, as sections finish) via `invoke_subagent` with `TypeName: "self"`, `Model: "inherit"`, `Role: "Architecture Skeptic S<N>"` (never downgrade a verifier). The skeptic receives the agent rules and the paths of the section's four files, with this brief:

> Try to refute each claim and each risk candidate against the actual code. Open the cited files. Run the command of each count again. An item is REFUTED if the citation doesn't exist, doesn't say what's claimed, or the item overgeneralizes from it. An item that only a run can prove gets the verdict "needs a run". Find each sentence, each table cell and each diagram edge of the draft that no claim backs, give it an id `U<n>`, and audit it as a claim; when it holds, give it a citation. A correction is a new claim: give it a citation that you opened, and the command for a count.
>
> Write three files in `<run folder>`:
> - `verdicts-N.md`: a first line with the totals of the C, R and U ids (confirmed / corrected / refuted / needs a run), then one line per id, as `id | verdict | wording | citation | command`. Give the wording for a corrected item and for each U item, the citation for a corrected item and a confirmed U item, and the command for a count and for a needs-a-run item.
> - `final-N.md`: the draft with each refuted and each needs-a-run item removed, each corrected item replaced by your wording, a citation added to each confirmed U item, and no other change.
> - `findings-N.md`: each confirmed and each corrected risk candidate in its final wording, one line each, as `finding | citation | one-line impact`.

Then merge, from the files:

- **Each id has a verdict.** Count the ids in `claims-N.md` and `risks-N.md` and the C and R lines in `verdicts-N.md`. An id with no verdict line is unaudited: remove its item from `final-N.md` or `findings-N.md` (its text is in `claims-N.md` or `risks-N.md`), and give the number of such ids as a gap.
- Read the totals line and the corrected, refuted and needs-a-run lines of each `verdicts-N.md`. Do not read the confirmed lines.
- `final-N.md` is the audited section. Pick three corrected or refuted items from the verdicts and confirm that `final-N.md` applies them. If one is not applied, apply each corrected, refuted and needs-a-run line to `final-N.md` and `findings-N.md` yourself. The text of an item is in `claims-N.md` or `risks-N.md`, and a corrected line gives the new wording.
- If a majority of a section's C ids are refuted, the section ships **thin**: keep only confirmed content and open it with a one-line note — `> Low confidence: most initial findings for this section did not survive audit.` Never pad a thin section with uncited prose.
- `findings-N.md` holds the risk candidates that reach the Findings section.

## 5. Assemble and check

Assemble the document in the run folder from the `final-N.md` and `findings-N.md` files of each audited section, using this template. Keep the ASD-STE100 writing style from phase 3 in each line that you write:

```markdown
# Architecture — <scope name>

> Generated by /architect-analysis on <date> · scope: `<scope-root>` · <branch>@<short-hash>
> <Only when the citation root is not the scope root:> Citations are relative to `<citation-root>`.
> Every claim below carried a file:line citation and survived an adversarial audit.

## Overview
<5–10 lines: what this codebase is, its shape, and the one-paragraph mental model. Each sentence restates an audited claim.>

## Projects & dependency graph
## Layers & boundary violations
## Patterns, idioms & tech stack
## Entry points & data flow
## Security & risk posture

## Findings: risks & violations
<Numbered list. Each: one-line finding — `path:line` — one-line impact. Facts only, no remediation plans.>
```

No skeptic saw the assembled text, and no one audited a skeptic's corrections. Check both before the write step:

1. **Citations.** Run `python3 <skill-folder>/scripts/check_citations.py <assembled doc> <citation-root>` (`python` on Windows where that is Python 3) and save its output as `citations.txt` in the run folder. It names each bad citation: a path with a `/` that names no file, a line past the end of its file, or a path in another form than the agent rules give. It names a token with no `/` that names no file as "not checked": that is a host, a package, or a citation with a wrong file name. Exit status 0 means that the doc has citations and none is bad. With no Python 3, or with exit status 2, the check did not run: there is no `citations.txt`.
2. **Checker.** Invoke one fresh checker via `invoke_subagent` with `TypeName: "self"`, `Model: "inherit"`, `Role: "Architecture Final Checker"`. It receives the agent rules and the paths of the assembled doc, the `claims-N.md`, `risks-N.md` and `verdicts-N.md` files and `citations.txt`, with this brief:

   > Audit these parts of the doc against the actual code. Open each cited file. An item is REFUTED if its citation doesn't exist, doesn't say what the item says, or the item overgeneralizes from it. A correction needs a citation that you opened, and the command for a count.
   > - The Overview and each line of the Findings list.
   > - Each corrected item in the verdict files: its wording, its citation and its count.
   > - Each refuted and each needs-a-run item in the verdict files: the doc must not hold it. The text of an item is in the claims or the risks file, under its id.
   > - Each bad citation and each not-checked token in `citations.txt`.
   > - Each fact that two sections state differently.
   >
   > Write `check.md` in `<run folder>`, one line per item, as `doc line | confirmed, corrected, refuted or needs a run | the corrected wording | the new citation | the command`. For two lines that disagree, name both doc lines and give the one wording that the code supports. For a not-checked token, say if it is a citation.

3. **Apply.** Remove each refuted and each needs-a-run item, and replace each corrected one. Remove the claim of each not-checked token that the checker calls a citation. Run the citation check again. While it names a bad citation, remove that claim and run it again.

## 6. Write the architecture doc

- The target is always `<scope-root>/<docroot>/architecture.md`, with `<docroot>` from phase 1. Create `doc/` when the scope root has neither folder.
- If the file **exists**: diff mentally against the new content and present a short change summary (sections added/removed, material claim changes), then ask **once** via `ask_question` (`Overwrite` or `Abort`). On `Overwrite`, replace the whole file. On `Abort`, write nothing and stop, stating that nothing was changed.
- If the file does not exist, write it without asking.

## 7. Stop

The skill is one-shot: it ends when the doc is written (or the user declined the subagents or aborted the overwrite). The final message states: the file path, the top 3–5 findings from the Findings section in plain sentences, each "needs a run" item with its command (from the `notes-N.md`, `verdicts-N.md` and `check.md` files), and any gaps (what an analyst left out on purpose, from `notes-N.md`; sections that shipped thin; ids with no verdict; subagents that failed; a check that did not run). Do not commit, do not push, do not open a PR, do not update `AGENTS.md`, and do not launch any follow-up skill.

## Failure modes

- **Path arg doesn't resolve** → report the bad path and stop. No fallback to CWD.
- **No recognizable code in scope** (neither stack found) → report it and stop. Nothing written.
- **An analyst or skeptic dies** (tool error, returns nothing) → retry once. If it fails again: for an analyst, ship the doc without that section and list it as a gap; for a skeptic, do not ship the unaudited section — mark it as a gap instead. Unaudited claims never reach the doc.
- **The checker dies** → retry once. If it fails again, remove each claim that `citations.txt` names as bad, read each not-checked token and remove the claim of each one that is a citation, add the header line `> The Overview, the Findings list and the skeptics' corrections had no second audit.` and list it as a gap.
- **No Python 3 on the machine, or the citation check exits 2 or with a traceback** → the citation check did not run. Say so in the final message.
- **Majority of a section refuted** → ship thin with the low-confidence note (phase 4). Never fabricate replacement content.
- **User declines the subagents** → stop; state that no subagent ran and nothing was written.
- **User aborts the overwrite** → stop cleanly; state nothing was changed.
- **Not a git repo** → proceed; omit branch/hash from the header. Not an error.

## Non-goals

- No code changes, fixes, or refactors — the skill reads code, writes hand-off files in its run folder and writes one doc.
- No CWE-by-CWE vulnerability hunting or severity-rated exploit findings (use `/security-review` or `/code-review`).
- No diff or PR review (use `/code-review`).
- No improvement roadmap or redesign proposals — Findings states facts with citations, nothing prescriptive.
- No commits, pushes, or PRs; no edits to `AGENTS.md` or any file under the scope root other than `<scope-root>/<docroot>/architecture.md`.
