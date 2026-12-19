# {{PROJECT}} - AI Assets

AI makes only what the licensed packs lack. Players notice AI assets and name them in
reviews, so no AI asset ships with a visible AI tell. This doc sets the checks.

## Rules

- Use only an AI tool whose current terms allow commercial use in a shipped game for
  this game's publisher. Record the terms read, with the clause, in the asset log or a
  research note (`copyright_ip.md`).
- Every AI asset is edited by hand after generation. A raw generation never ships.
- Every AI image matches the licensed art: the same finish, palette and treatment
  (`theme.md`). Every image is anchored to `{{DOCROOT}}/art/style-anchor.png` using
  Antigravity's built-in `image-generator` (Nano Banana 3) or scripted batches via
  `gemini-nano-banana-3` (`{{DOCROOT}}/flow-brief.md`), so all AI art shares one look.
- Every asset passes its checklist below before it is committed. Record the result in
  the asset log (`copyright_ip.md`) with "AI" in the Source column, and the tool, plan,
  date and prompt name.
- Every AI asset is declared in Steam's AI content disclosure.
- Player-facing text, in the game and on the store page, passes `/humanize` before it is
  committed. AI-translated text gets the native check in `localization.md` instead.

## Image checklist

Check at 100% and at the size the player sees. Reject or fix the image when any item is
true:

| Tell | What to look for |
| --- | --- |
| Anatomy | Extra, fused or missing fingers; hands that merge with what they hold; teeth or eyes that do not match; limbs that bend wrong or end in nothing |
| Melted detail | Buckles, straps, chain mail or bones that dissolve into noise or blend into each other |
| Fake glyphs | Lettering, runes or numbers that look like writing but read as nothing. Symbols in the game's art are drawn on purpose |
| Asymmetry that should be symmetric | Two different earrings, pauldrons or horns where the design is a pair; a shield boss off its center |
| Light | Light that comes from two directions; a rim light or glow with no source in the scene |
| Rendering finish | Airbrushed skin, plastic gloss, soft focus or bokeh, unless `theme.md` asks for that look |
| Fake texture | Hatching, grain or brush strokes that change angle, spacing or weight at random |
| Composition | The subject dead center and frontal with empty, mood-lit space around it, when the game needs another pose or framing |
| Repeats and seams | The same texture patch repeated; a seam where a tile or a 9-slice edge meets |
| Leftovers | Watermarks, signature smudges, frame borders or stray color from the generator |
| Canvas, bleed & alignment | Non-square or non-power-of-two smooth/painted UI icons (pixel art uses uniform integer cells instead), silhouettes touching the outer `6-8%` bleed margin (`>= 6%` on smooth/painted icons), stray RGB on transparent pixels causing edge halos, or off-center/misaligned baselines relative to sibling icons (run the clean-up process in `art-bible.md`) |

## Audio checklist

Listen on headphones at full volume. Reject or fix when any item is true:

| Tell | What to listen for |
| --- | --- |
| Metallic artifacts | A phasey, robotic or underwater shimmer, mostly in the highs |
| Smeared transients | A hit or impact with a soft attack where it should snap |
| Garbled voice | Words or syllables in a voice or choir that are almost language |
| Loop seam | A click, a jump in level or a cut reverb tail at the loop point (`audio.md`) |
| Drift | A tempo or pitch that wanders inside one cue |
| Mud | A low end that masks the UI cues when the music plays under them |

## Who checks

The agent runs the checklists on each asset it makes and reports each item it fixed or
kept. The user does the final look and listen before the asset is committed.

## Pixel-Art Pipeline (2D Pixel-Art Projects)

For 2D pixel-art games, install the studio tooling and deferred 2D lighting stack with
`/pixel-art-pipeline new` (from the `game-studio` plugin):

- **Arenas:** Export `1:1` LDtk layout plates (`tools/ldtk_surface_plan.py`), paint over them
  anchored to `{{DOCROOT}}/art/style-anchor.png`, and snap to the logical pixel grid and shared
  palette (`tools/snap_palette.py`, `<= 192` colors, `exactBlockRatio == 1.0`).
- **Articulated characters:** Generate one Nano Banana master sprite -> animate on PixelLab
  (`animate_image_pixminimax`) -> run Aseprite CLI 1-px exterior outline (`tools/aseprite_import_strip.lua`).
- **Props, vehicles & VFX:** Tile one master sprite on `#FF00FF` (`tools/make_prop_strip_canvas.py`),
  describe each frame in one edit call, and run `tools/process_prop_strip.py`.
- **2D normal maps & lighting:** Generate pixel-aligned OpenGL tangent-space `*_n.png` maps
  (`tools/generate_normals.py`), verify with `tools/validate_normals.py --all`, and render with
  `shaders/world_lit2d.fx` + `WorldLightPool` + `WorldLightingRenderer`.
