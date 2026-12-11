---
trigger: always_on
---

# AAA Screen Quality Bar (All Game Projects)

Every existing and newly created screen in a game project (Title, Main Menu, Map/Tour, Loadout/Shop, Settings, Pause, Results, and Battle HUD) passes an `/aaa-game-director` + `/opengame-quality-bar` (and `/opengame-front-end`) visual and interaction bar before sign-off:

1. **Zero Flat Panels on Black:** Every menu and non-play screen shows the game's world (key art backdrop, live diorama, or authored scene) with a smooth localized scrim only where text needs contrast — never flat buttons sitting on a flat solid color.
2. **One Shared Theme & UI Kit:** Every frame, button, divider, and modal reads from one shared theme/UI kit (material family, beveled/ornamented borders, cast shadows, primary-vs-secondary CTA hierarchy) and never uses one-off ad-hoc rectangles.
3. **Asymmetric Focal Composition & Ambient Life:** Build layouts from unequal regions around one focal point (leaving the world art unobstructed) with subtle 60 FPS ambient life (dust motes, lighting, or live animated characters).
4. **Console-Grade Input Everywhere:** Full mouse hover + click-on-release alongside keyboard and gamepad navigation, `0.15 s` entry press guard against carried-over presses, and clear device-appropriate prompts inside the 90% title-safe area.
5. **Theme Doc Is the Single Source of Truth:** Save and log every design, color, font, frame, effect, or layout change in `docs/theme.md` (`Registered screens and changes`) to keep one cohesive visual standard across the entire game.
6. **Natural Alternating Walk Cycles (No Skipping):** Walk/run strips show true alternating left-leg and right-leg forward strides (never repeating the same leg forward twice in a row).
7. **Measured-Text Containers & Minimum Readable Font Floor (Zero Overflow):** Size every button, tab, badge, tooltip, and card from measured text (`MeasureWidth + padding`) using the viewport-scaled text unit (`>= 20 px` at 1080p, never tiny `scale = 1` body/description text). Text breaking out of any button or panel is a hard fail.
8. **AAA Gate on Every New or Refactored Screen:** Verify every newly created or refactored screen with an `/aaa-game-director` + `/opengame-quality-bar` pass on real captured screenshots before sign-off.
9. **Contextual Coach Marks for First-Time Players (Settings-Toggleable):** Every game includes contextual, non-blocking coach marks to onboard first-time players:
   - **Anchored, Non-Blocking Hints First:** Use compact callouts anchored to the relevant world interactable (callout pointer + short title + concise action line + dynamic device-appropriate input glyph) or HUD/UI control (directional arrow + target spotlight highlight + concise 1-2 line instruction). Trigger on first relevant encounter, clear automatically once the player completes the action, and persist seen state so hints do not repeat endlessly.
   - **Reserve Larger Tutorial Panels for Complex Mechanics:** Only use modal or multi-step tutorial panels for genuinely complex systems that cannot be taught in a single contextual hint.
   - **Settings Toggle:** Expose a persisted `Coach Marks` (or `Tutorial Hints`) toggle in the Settings screen (enabled by default for new players) so players can turn hints off or re-enable them at any time.
   - **Game-Themed, Localized, and Readable:** Render coach marks using the game's own `docs/theme.md` material family, tokens, and frame kit (never a generic style), clamp them inside the 90% title-safe area with measured-text sizing (zero overflow), respect reduced motion, store all copy in the localization strings table, and run `/humanize` on every hint string.
