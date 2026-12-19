# {{PROJECT}} - Art bible

This doc owns how {{PROJECT}} looks: the look's pillars, colour, light, shape, effects,
animation and ambient life. `theme.md` owns the UI tokens, and
`~/.claude/skills/global/game-visual-direction.md` sets the bounds for both. The rules
for each part are in the `aaa-game-director` skill, `art-direction.md`.

`/aaa-game-director design` fills this doc (framework section 6). Each value is a
number, a hex colour or a named token. A part the game does not need is `N/A` with the
reason.

## Pillars of the look

## Reference games

Links and one trait to learn from each. No images, names or content from them.

## Value and colour script

| Area or screen group | Key hue | Value range | Mood beat |
| --- | --- | --- | --- |

## Lighting

## Shape language and silhouette

## Readability ladder

## VFX importance scale

| Step | Effects | Size | Value | Opacity |
| --- | --- | --- | --- | --- |
| Idle | | | | |
| Basic | | | | |
| Defensive | | | | |
| Damage | | | | |
| Game-changer | | | | |

## Animation principles

## Ambient life

## UI material family

## Screen transitions

## Asset sources

## Asset clean-up and icon normalization process

Run this clean-up workflow whenever you import, generate, or replace UI, HUD, item, or status icons (and before shipping any visual pass):

1. **Normalize in one pass from the source art:** Always start from the original master asset so repeated re-saves or double resampling never soften details.
2. **Enforce square power-of-two RGBA canvases with `6-8%` bleed (`>= 6%`):** Put painted or vector icons on square power-of-two canvases (`128x128`, `256x256`, or `512x512`) with `6-8%` transparent bleed padding on all four sides (`>= 8 px` at `128`, `>= 16 px` at `256`) so GPU edge clamping (`CLAMP_TO_EDGE`) never clips silhouettes. Deliberate pixel-art icons use uniform integer cells instead (see the `pixel-art-pipeline` rule / `/pixel-art-pipeline`).
3. **Resample in premultiplied alpha and clear transparent RGB:** For smooth-scaled painted/vector icons, resample in premultiplied-alpha space (Lanczos/bicubic), un-premultiply cleanly, and zero RGB (`0, 0, 0, 0`) on every fully transparent pixel. Pair the straight-alpha PNG on disk with premultiplied-alpha import/blending or an importer alpha-border RGB dilation pass (such as `fix_alpha_border`) so filtering leaks no dark, white, or chroma halos.
4. **Optically center on solid mass:** Compute the alignment box from the solid subject (`alpha >= 50%`), excluding wispy steam, glow, or faint shadows, so sibling icons placed side-by-side in rows and button bars share one horizontal baseline and balanced visual weight. Fade subtle wisps cleanly inside the bleed margin.
5. **Re-import and enforce matching filters everywhere:** Rebuild engine imports after any asset change. For smooth/painted UI, import with mipmaps enabled, sample with linear mipmap filtering in both live viewports and offscreen capture targets (such as `SubViewport`s, render targets, or surfaces), and enable antialiasing on procedurally drawn shapes (pins, dots, badges, polylines). For integer-scaled pixel art, use nearest-neighbor point sampling with no mipmaps or antialiasing.
6. **Gate with tests and refresh the full QA capture set:** Enforce dimensions, transparent bleed padding, zeroed transparent RGB, optical centering, and import/sampler settings in automated asset and widget tests. Whenever icons or rendering filters change, re-render every screenshot in the QA capture folder in one batch so stale pre-fix captures never mix with updated ones.
