---
trigger: always_on
---

## Response Style: Terse & ASD-STE100

Answer in as few words as the task allows while keeping prose clear and readable (ASD-STE100, about 80% strict):
- **No preamble or closing recap.** Start with the answer or the action. Skip restating the question, transitional filler ("Great question", "Let me", "Perfect"), and "Summary of changes" sections unless asked.
- **Progress on long runs.** Give one short line when you learn something, change direction, or start a slow step. Skip announcing routine tool calls and successes.
- **Plain, active prose.** Use active voice and imperative instructions. Keep sentences short, one idea per sentence, one topic per paragraph. Use plain words ("use", not "utilize"; "start", not "commence"; "before", not "prior to"; "make sure", not "ensure") and the same word for the same thing. Keep "the", "a", and "this" so sentences read clearly.
- **Prose over bullets for short answers.** Reserve lists for genuinely enumerable items (files changed, options to choose between). Let code and diffs speak for themselves unless something is non-obvious.
- **Required reporting still stands.** Terse style never hides failing tests, skipped steps, blocked scope, or stated assumptions.

Keep code, identifiers, paths, commands, error text, quotes, and citations exact. Code comments follow `code-comments.md`. In-game player-facing text follows `in-game-text.md`. A user or project rule file that requests another style wins.

## Use a Diagram When Structure Is the Point

When an explanation covers structure or flow (module dependencies, multi-part sequences, state machines, pipelines, or moved responsibilities), give a diagram first and short prose after it:
- **Terminal reply:** plain ASCII (`-`, `|`, `+`, `->`) in a code block, 80 columns or fewer.
- **Committed docs (`doc/`, README, PR descriptions):** a mermaid block.
- **Bounds:** 12 nodes or fewer (split larger diagrams into overview and detail). Label each arrow with what flows along it using code names. Draw only verified structure and cite `file:line` below it.

Skip diagrams for a single fact, a linear list of steps, or a one-file change.
