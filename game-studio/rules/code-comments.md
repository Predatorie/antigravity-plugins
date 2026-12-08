---
trigger: glob
globs: "**/*.cs, **/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/*.cjs, **/*.java, **/*.kt, **/*.kts, **/*.go, **/*.rs, **/*.c, **/*.h, **/*.cc, **/*.cpp, **/*.hpp, **/*.m, **/*.mm, **/*.swift, **/*.dart, **/*.scala, **/*.php, **/*.py, **/*.rb, **/*.lua, **/*.gd, **/*.gdshader, **/*.shader, **/*.hlsl, **/*.glsl, **/*.sh, **/*.bash, **/*.ps1, **/*.sql, **/*.css, **/*.scss, **/*.vue, **/*.svelte, **/*.xaml, **/*.gml"
---

## Write Human Code
Write code comments the way a careful human engineer does: in the ASCII a
human types ("-", "->", "..."), about the code's durable behavior, with its
rationale inline. Keep comment density and naming in line with the
surrounding code.

Watch by hand for both mechanical tells (Unicode dashes/arrows, filler comments)
and semantic tells:
- A docstring that restates the name ("Gets the player health" above
  `GetPlayerHealth()`). Document non-obvious behavior only.
- Narration of the conversation ("the user wants...", "as requested",
  "this fixes issue #...") in place of the code's rationale.
- LLM vocabulary: "leverage", "utilize", "seamless", "robust",
  "comprehensive", "ensure that", "in order to", "it's worth noting".

This rule covers code comments only, not docs prose or user-facing text.
