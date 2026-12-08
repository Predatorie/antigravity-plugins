---
name: combat-balance
description: >-
  Combat balance for any genre: fixes an anchor, budgets time-to-kill and
  time-to-die, derives HP and damage from those budgets, caps compounding
  stats, gates healing, and leaves an audit tool and a drift test. Use for
  /combat-balance, the combat balance stage of /new-project, or a request
  to balance or retune a game's combat numbers. Does NOT trigger for a bug
  in combat code, for combat design such as frame data, AI or feel
  (aaa-game-director), or for the economy or score numbers of a game
  with no combat.
---

# Combat balance

Balance is a set of **budgets** tied to one **anchor**, with every other number derived from them and checked by a script. A number is reliable only when the sheet derives it, `scripts/budget_check.py` confirms it, and the project's audit test keeps it there. The playtest moves a budget. It never gets to skip the derivation.

Each number you write carries an **evidence tag**:

- `[O]` a designer or studio said it, with the link;
- `[C]` community-measured (a wiki or a datamine), with the link;
- `[H]` a heuristic starting budget, which a playtest must confirm.

Genre references give ranges. They are not targets.

## Steps

1. **Genre.** Read [references/genres.md](references/genres.md). Infer the genre from the project's plan and code, as that file says, and quote the evidence. Ask only when the signals conflict or there are none.
   Done when the reply names:
   - the primary genre module, plus a secondary one for a hybrid, with at least two `file:line` signals or the user's answer;
   - the time unit (seconds, turns or actions);
   - the difficulty ladder (fixed tiers, or open-ended).

   When the project's design folder has a framework spec of `/aaa-game-director`, start from the `Genre lock:` line that opens its section 2, and quote it: it names the genre, and this step adds the module, the unit and the ladder. When that line says `Combat stage: no`, say so, and continue only when the user confirms that the game has combat.

2. **Read the rules.** Read [references/core.md](references/core.md), then the genre module from step 1, then the secondary module's sections on its own topic only.
   Done when you have read both files.

3. **Fill the sheet.** Write the balance sheet in the format of [references/sheet.md](references/sheet.md). Take each existing number from the project's configs, never from memory, and cite its file. Take each new budget from the genre module, with its tag. A number that the project's `spec.md` or its design spec gives is an existing number too: cite its file and line, and give it no tag. Only a number that no project file gives is a new budget; on a project with no code yet, that is most of them. In a real-time genre (unit `s`), when the design spec has frame data, the startup, active and recovery ticks of an attack (1/60 s each) are the floor of its `cycle`: sheet.md defines the cycle, and it is never shorter than that sum.
   Done when:
   - the anchor is named;
   - every enemy has a tier, and every tier has a TTK budget;
   - every threat has a TTD budget;
   - every kit entry has a frame;
   - every number has a tag, or the path of the config or the doc that gives it.

4. **Derive and check.** Run `python3 <skill dir>/scripts/budget_check.py <sheet.json>`. Use the first of `python3`, `python` and `py -3` that runs Python 3: on Windows, `python3` can be the Microsoft Store alias, which prints "Python was not found".
   Done when it exits 0, or each FAIL line has a decision written next to it: change the config (name the new value and run the check again), or change the budget (say why the old one was wrong).

5. **Close the open terms.** Apply core.md's sections on caps, sustain, curves and escalation to the design.
   Done when:
   - every stat that compounds, or that nears 1.0 as a share, has a cap, a diminishing-returns curve or an overflow job;
   - every heal source has a gate;
   - the player and enemy growth curves each have a named shape, and their ratio is checked at the first, middle and last level or zone;
   - escalation lists its levers, with raw HP and damage last.

6. **Make it stick.** Add, or update, the project's audit tool and drift test, and name the combat-log fields (core.md, "Keep it true"). When the project has no code yet, skip the tool and the test: list the audit tool, the drift test and the log fields under the open questions, and say that this step is open.
   Done when, for a project with code:
   - the test fails on a config that leaves its frame;
   - the audit prints the derived numbers;
   - the log answers TTK per tier, damage taken against healing, and what killed the player.

## Output

Write the result to `combat-balance.md` in the project's design folder (`doc/design/` by default), with the sheet beside it, unless the user names a place. It holds:

- the genre lock;
- the anchor;
- the budget table, with tags;
- the frame table;
- the checker's output, with each decision;
- the caps and gates;
- the curves;
- the audit and test it added;
- the open questions, each naming the playtest that would settle it.

The ARPG research behind `genre-arpg.md` is in [research/arpg/](research/arpg/report.md). Load it only for a citation or a worked case.
