---
trigger: glob
globs: "**/*.cs, **/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/*.cjs, **/*.java, **/*.kt, **/*.kts, **/*.go, **/*.rs, **/*.c, **/*.h, **/*.cc, **/*.cpp, **/*.hpp, **/*.m, **/*.mm, **/*.swift, **/*.dart, **/*.scala, **/*.php, **/*.py, **/*.rb, **/*.lua, **/*.gd, **/*.gdshader, **/*.shader, **/*.hlsl, **/*.glsl, **/*.sh, **/*.bash, **/*.ps1, **/*.sql, **/*.css, **/*.scss, **/*.vue, **/*.svelte, **/*.xaml, **/*.gml"
---

## Check Remote Data Before It Names a File
Treat each value from a network reply, a downloaded file or an API as untrusted
until a check passes. Before such a value builds a file path, a shell command or a
URL host, check it against the exact form it must have (for an id: digits only,
with a regex `fullmatch`), and drop it with a logged note when it fails. Put the
check where the value enters the code, so every reader gets the checked value.
Add a test that feeds a reply with `../x` or an absolute path, and that fails
without the check.

Example, 2026-11-16: `localize/scripts/fetch_market.py` named each `apps/<id>.json`
from a SteamSpy id with no check, so a bad reply could write outside `--out` (PR
#175).
