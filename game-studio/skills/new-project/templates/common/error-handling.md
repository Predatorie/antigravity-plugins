# {{PROJECT}} - Error Handling

These rules set how {{PROJECT}} handles failure. The goal: the player never loses
progress, and every failure leaves enough data to find the cause.

## Rules

1. **Fail at the edge, not in the loop.** Check inputs where data enters: file load,
   save load, config, network, user input. Inside the game loop, trust the data you
   checked.
2. **Do not hide a failure.** An empty catch is a bug. Each handler does one of three
   things: recover with a stated fallback, report to the player, or let the error go up.
   Log it in every case (see `logging.md`).
3. **Do not use exceptions for flow.** Expected cases (a missing optional file, an item
   not found) return a result the caller checks. Exceptions are for faults.
4. **Do not throw or allocate in the frame loop for normal cases.** A failure check
   in the update and draw path must not allocate.
5. **Keep the game running when an asset fails.** Use a placeholder (a magenta texture,
   a silent sound) and log the failure once, not once per frame.
6. **Protect the save.** Write a save to a temp file, then replace the old save in one
   step. Keep the previous save as a backup. When a save fails to load, offer the backup,
   and never overwrite the bad file without asking.
7. **Catch at the top.** One top-level handler catches what nothing else caught. It writes
   a crash report (see `logging.md`), tries an emergency save to a separate slot, and then
   shows the player a message with the report path.

## What the player sees

| Failure | Player sees | Recovery |
| --- | --- | --- |
| Asset missing or bad | Nothing in a release build; a placeholder in a debug build | Log once, use the placeholder |
| Settings file bad | Default settings, a short notice | Rename the bad file, write defaults |
| Save file bad | "This save could not be loaded" and an offer to load the backup | Load the backup; keep the bad file |
| Crash | A message with the crash report path | Emergency save if it is safe |

## Debug and release

- A debug build stops at the first failed assertion.
- A release build logs the failed assertion and continues when it is safe to.
