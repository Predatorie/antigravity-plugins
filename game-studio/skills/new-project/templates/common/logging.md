# {{PROJECT}} - Logging

{{PROJECT}} logs for three uses: crash reports, combat balance, and normal diagnostics.
Each one has its own output, so a balance run does not bury a crash.

## Levels

| Level | Use | In release |
| --- | --- | --- |
| Error | A fault the game recovered from, or could not | Yes |
| Warning | Something wrong but expected to happen sometimes | Yes |
| Info | Start-up, shutdown, scene changes, save and load | Yes |
| Debug | Detail for one system while you work on it | No |

- Use one logger API in all code. Do not write to the console directly outside the
  process entry point.
- Each line has a timestamp, level, system name and message. Format numbers and dates in
  log messages with invariant culture so locale separators never distort diagnostics.
- Log a repeated failure once, with a count or dedupe key, not once per frame.
- Do not log in the frame loop at Info or above.

## Files

- Write logs to the platform's user data folder for the game, not the install folder.
  Reject symlinks (`ReparsePoint`) before opening, rotating, or pruning log files.
- Keep the last 5 session logs; delete older ones at start-up.
- Do not emit personal data: redact account names, emails, and full user paths in both
  log entries and thrown exception messages.

## Crash reports

- The top-level handler (see `error-handling.md`) writes one crash report per crash, in
  a `crashes/` folder beside the logs.
- A crash report has: game version and build id, OS and version, GPU and driver when the
  engine gives it, the exception or signal with its stack trace, the last 200 log lines,
  and the current scene or state.
- Tell the player the report path. Do not upload a report without the player's consent.

## Combat balance

- A balance log records combat events as one structured line each (JSON Lines or CSV):
  time, encounter id, actor, target, action, damage or heal, and the result.
- It is off by default. Turn it on with a debug setting or a command-line flag.
- Write it to its own file per session, so a script can read it without the normal log.
- Keep the field names stable. When you change a field, add a version field and note
  the change here.

## Open items

- Choose the structured format (JSON Lines or CSV) when the first balance tool exists.
