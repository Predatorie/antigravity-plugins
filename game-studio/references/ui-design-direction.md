# UI Design Direction

Apply this direction to every new game or application that has a UI. A
project AGENTS.md or a SPEC.md can change any rule except **Surfaces**. Record
each deviation and its reason in the spec's `### Design direction` block.
For a game, `game-visual-direction.md` (beside this file) replaces the
**Surfaces** rule; every other rule here still holds.

## Aesthetic

- **Primary reference: Linear.** Dark-first, flat surfaces, quiet chrome, one
  strong accent. Content carries the screen; decoration does not.
- **Type and spacing: Vercel (Geist).** Tight type scale, generous whitespace,
  strict alignment to a grid.
- **Accessibility bar: Material Design 3.** Contrast, focus, target size and
  state rules at the level M3 asks for.
- **Surfaces:** every surface is flat, or textured in a game, with a tonal
  shift along one axis at most. Show elevation with a lighter step of the
  background ramp and a border. A shadow has a job: it separates a floating
  layer (modal, popover, menu) from the content under it. A glow marks a state,
  such as focus. Glassmorphism, multi-stop or neon gradients, pill-shaped
  controls, decorative glows and decorative soft shadows are the default look
  of generated UI. Leave them out of every surface, overlays and hero areas
  included. Games follow `game-visual-direction.md` in place of this rule.
- Ship a light theme when the platform expects one. Design dark first, then
  derive light from the same tokens.

## Core rules

- **Tokens.** Define color, type, spacing, radius, elevation and motion as
  named tokens. Every component reads tokens; a one-off value is a bug.
- **Color.** Neutral background ramp (5-7 steps), one accent, and semantic
  colors for success, warning, error and info. Never carry meaning by color
  alone: pair it with an icon, text or shape.
- **Contrast.** Body text 4.5:1 or more. Large text (24px+, or 18.5px+ bold),
  icons, borders of inputs and focus indicators 3:1 or more.
- **Type.** One modular scale (about 1.2-1.25 ratio). Geometric sans for
  headings, humanist sans for body. Body line height 1.5; headings 1.1-1.3.
  Use weight and size for hierarchy before you add color.
- **Spacing.** One 4px-based scale (4, 8, 12, 16, 24, 32, 48, 64). Radius
  6-12px, the same value for the same component class.
- **Hierarchy.** One primary action per view. Secondary actions are visibly
  quieter.
- **States.** Every data view has loading (skeleton, not a bare spinner),
  empty (what it is plus the next action) and error (what failed plus how to
  recover) states. Every control has hover, pressed, focused and disabled.
- **Motion.** 120-250ms, ease-out for enter, ease-in for exit. Animate opacity
  and transform. Honor the OS reduced-motion setting.
- **Icons.** One icon set, one stroke weight, sizes from the spacing scale.
- **Targets.** Pointer targets 24px or more; touch targets 44-48px.

## Platform translation

| Concern | Web | WPF / XAML | Game UI | Host plugin |
|---|---|---|---|---|
| Tokens | CSS custom properties | `ResourceDictionary` keys, theme dictionaries | Theme asset or style table loaded at startup | Host theme colors first, own tokens inside own panels |
| Layout | 12-column grid, breakpoints (sm/md/lg/xl) | `Grid` with star sizing, per-monitor DPI awareness | Anchored layout, title-safe area (90%), 16:9 to 21:9 | Host docking and dialog rules |
| Accessibility | Semantic HTML first, ARIA where HTML lacks it | `AutomationProperties.Name`, UIA peers, high-contrast theme | Remappable input, colorblind-safe states, subtitle and text-size options | Host's accessibility model |
| Focus | Visible `:focus-visible` ring | `FocusVisualStyle` on every control | Visible focus on every element for controller and keyboard | Host focus conventions |
| Scale | Fluid type, 320px to 1920px+ | 100-200% DPI | Legible at 1080p and 4K, UI scale option (75-150%) | Host DPI behavior |
| Navigation | Full keyboard, skip links | Tab order, access keys | Full controller and keyboard, no mouse-only paths | Host keyboard shortcuts stay intact |

Game HUDs may trade density for glanceability during play. Menus, settings and
inventory screens follow the full core rules.
