# Genres

Read this from section 2 of [`framework.md`](framework.md). That section is
written for an action game. For another genre, this file says which of its
bullets stay and what the spec writes in place of the others.

## Lock the genre

Take the genre from the project's spec, and quote the file and line. When
the project has a balance write-up from `/combat-balance`, use its genre
lock. Ask the user only when the spec names no genre. Write the lock as the
first line of section 2, in this form, with the "Combat stage" value of the
row:

`Genre lock: <row>. Combat stage: yes or no. Source: <file>:<line>.`

`/new-project` and `/combat-balance` read that line.

A hybrid takes the row of its main loop, the loop that fills most of a
session, and adds the "Keep" bullets and the "In place" list of the second
row for the part of the game that the second row covers. Its lock names
both rows, and its combat stage is yes when one of them says yes.

A genre with no row takes the closest row. Say which row and why.

## Rows

Each "In place" item needs numbers, as every part of the framework does.
"Combat stage" says if `/combat-balance` applies to the game.

**Who owns a number.** `/combat-balance` owns combat numbers only. When a
project file, such as a content doc or a data file, holds the number of an
"In place" item, that file owns it: cite the file and line. This spec owns
a number only when no other file does.

### Action, ARPG, shooter, horde, party
- **Keep:** every bullet of section 2.
- **Combat stage:** yes. `combat-balance/references/genres.md` picks the
  module.

### Turn-based and tactics
- **Keep:** Enemy AI, written as the rule each enemy uses to choose its
  action. Balance intent.
- **In place of kinematics and frame data:**
  - The turn model: what one turn is, the order of actors, and if time moves
    while the player waits.
  - The action economy: the actions in a turn, the action points or turns
    that each one takes, and each resource (stamina, mana) with its pool
    size and its refill. What an action costs in a resource is a balance
    number.
  - The grid: tile size, movement cost, height levels, line of sight.
  - The time on screen of one action in ms, and when input opens again.
- **Combat stage:** yes, with the turn-based module.

### Horror with no combat
- **Keep:** Movement kinematics, with the noise each gait makes. Enemy AI,
  written as the threat: its states, the threshold and timer of each
  transition, and its perception values. Mark Balance intent `N/A`.
- **In place of combat:**
  - The detection meter: fill rate, drain rate, and the value where the
    threat acts.
  - The player's answers to the threat (hide, break the line of sight, a
    light), with the cost of each.
  - What a capture takes from the player, and where play resumes.
- **Combat stage:** no.

### Deduction and desk games
- **Keep:** none of the bullets of section 2, Balance intent included. Mark
  them `N/A`.
- **In place:**
  - The case: what one case holds, which facts are free to see and which
    cost something.
  - The tools: for each one, what it shows and its cost in time or resource.
    The tool that gives the answer outright costs more than the cheaper
    tools together, so deduction pays.
  - The call: the rule for a correct call, and the cost of a wrong one.
  - False reads: how an honest case can look guilty, and the cross-check
    that settles it.
  - The pressure: the clock or quota, the length of a shift, and the cases a
    good player closes in it.
  - The ramp: the rule or tool that each day adds.
- **Combat stage:** no.

### Management and tycoon
- **Keep:** none of the bullets of section 2, Balance intent included. Mark
  them `N/A`.
- **In place:**
  - The calendar: the cycle (day, week, season) and its length in real time.
  - The actions in one cycle, and what each costs in money, action slots or
    time.
  - The resource flow: each source and each sink, the income of one cycle
    for a good player and for a poor one, and what each income buys.
  - The fail state, and the way out of a broke spiral.
  - The pressure across cycles: what rises, and by how much.
- **Combat stage:** no.

### Puzzle and score-builder
- **Keep:** none of the bullets of section 2, Balance intent included. Mark
  them `N/A`.
- **In place:**
  - The board: its slots, and if their order matters.
  - The scoring rules: each rule, its formula, and the order in which the
    rules fire.
  - The random pool: its weights, and how the player changes them.
  - The quota: the target of each round, and the cost of each extra move.
  - The run: rounds in a run, and what a failed target ends.
- **Combat stage:** no.
- **Hand-made levels:** the solution check, the hint rule and the undo rule
  have no source project yet. Propose them, and mark them for a playtest.

## Sections 1 and 3 for these genres

- **Section 1:** every bullet applies to every genre.
- **Section 3:** a game with no level to cross describes its play space in
  place of the greybox: the desk, board or counter, its regions, and what
  sits in each. Critical path applies when the game has a route to follow,
  and Encounters when it has arrivals to stage (customers, cases, waves).
  Mark the one that does not apply `N/A`. Keep Teaching beats, Pacing curve
  and Signposting.
