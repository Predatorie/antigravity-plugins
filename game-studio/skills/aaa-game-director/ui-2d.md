# 2D and 2.5D Game UI

Read this with the UI and HUD rules of [`SKILL.md`](SKILL.md) when the game
is 2D or 2.5D. It adds the craft rules for UI that sits over sprites,
tilemaps and particles. The bar is shipped 2D work: Hades, Hollow Knight,
Dead Cells, Darkest Dungeon II, Slay the Spire, Sea of Stars.

## Material and frames

- **One material family.** Take it from the game's world and record it in
  `theme.md`: hand-inked line, beveled brass or iron, weathered parchment,
  pixel-art trim, industrial stencil plate. Every frame, divider and button
  is made of it.
- **Material hierarchy.** Give each layer its own weight of the material, so
  a modal reads above a panel and a panel above a slot before the player
  reads any text.
- **9-slice frames.** A panel that the engine draws from a flat style is
  not a frame: its border and radius are tokens. For each frame that the
  game has, give the border thickness, the corner ornament, the inner
  padding and the fill texture. Corners keep their source
  size; the edges and the fill stretch or tile. Record each frame under
  Frames and icons in `theme.md`.
- **Ornament.** Corners and dividers carry a bespoke flourish, and the
  flourish can differ between the two ends of one frame. The elements
  themselves stay on the grid.
- **Icons.** One stroke weight, one padding bound per slot size, and a
  silhouette that reads at the smallest slot size.

## Legibility over the scene

- Put text and icons on a backing: a solid or textured dark plate, a
  vignette, or a hard-edged drop shadow.
- Check the contrast ratios of `ui-design-direction.md` against the brightest
  and busiest frame of the scene behind the element, not against a flat
  color.
- Name the screen region that holds the player character and the threats.
  HUD elements stay out of that sightline.
- Give each UI layer a Z order. A menu over gameplay can use parallax depth
  between its layers.

## Pixel grid and resolution

- The usual reference resolutions are 1920x1080 with smooth scaling for
  high-res art, and 640x360 with integer scaling for pixel art. 640x360
  reaches 720p, 1080p, 1440p and 4K by whole factors (2, 3, 4 and 6).
  1280x720 does not reach 1080p by a whole factor, so use it for pixel art
  only with smooth scaling.
- High-res art sits on an 8px grid, with values from the 4px spacing scale.
  Pixel art uses whole pixels at the reference resolution.
- Every position and size is a whole pixel at the reference resolution, so
  that no edge lands between two texels. Pixel art uses nearest-neighbor
  sampling and integer scale factors.
- Each region names its anchor (corner, edge or center) and its offset. Check
  the layout at 16:9, 16:10 and 21:9 inside the title-safe area.

## Text size on a handheld

Use this section when a handheld is a target platform of the game. For
another game, record the project's own text floor and its rule under Display
in `theme.md`.

Valve's Steam Deck review reads text at 30 cm from the screen. It requires
that the smallest character on screen is 9 pixels tall or more at 1280x800,
and it recommends 12 pixels. Source: "Text Legibility" in
https://partner.steamgames.com/doc/steamhardware/compat. The rule measures
the drawn glyph on the Deck's screen, not the font size.

- Convert it to the reference resolution:
  `minimum glyph height = 9 / Deck scale`, rounded up. Use 12 in place of 9
  for the target size.
- The Deck scale is `1280 / reference width` with smooth scaling. With
  integer scaling it is that value rounded down to a whole number. Both
  assume that the game scales its reference canvas to fit the screen. A
  game that draws its UI at another scale on a 1280x800 screen uses that
  scale.
- At 1920x1080 smooth that gives a 14px minimum and an 18px target. At
  1280x720 it gives 9px and 12px. At 640x360 integer it gives 5px and 6px.
- The minimum holds at the smallest UI scale that the game offers.
- Record the minimum under Display in `theme.md` as a font size: the
  smallest size whose cap height (font size x the cap-height ratio of the
  font) reaches the minimum glyph height. Size body, tooltip and dialogue
  text at the target or above.

## Shaders and effects

Each UI effect has a trigger that comes from game state, a row under Effects
in `theme.md`, and a setting that turns it off or down. Typical 2D effects:

- A diagonal sheen sweep across a rare item.
- A white hit-flash overlay on damage.
- A chromatic aberration pulse in a critical state.
- An ink-bleed or dissolve transition between screens.
- A parallax offset between UI layers.

## Engine parts

Use the engine's own part for each concern. The Redot and MonoGame names
below come from the Redot 26.2 class reference and MonoGame 3.8.6. Check a
name against the project's engine version before it goes into a spec.

The GameMaker names come from the LTS manual (manual.gamemaker.io/lts, LTS2026)
and the Defold names from the Defold 1.14.1 manual and API reference, each read
on 2026-12-01; the cells that say "not verified" were not found there.

The Unreal column is not verified. Its names come from a search of Epic's
documentation site, with no engine version and no read of the API reference,
and two cells give the concept only. Check each Unreal name in the editor.

`theme.md` records a rumble cue as weak and strong motor strength (0-1) and
a duration in milliseconds. The strong motor is the low-frequency one and
the weak motor is the high-frequency one. Each engine takes these values in
its own order and unit, as the Rumble row shows. Test the pad-name match on
each target pad, the Steam Deck included.

| Concern | Redot / Godot | MonoGame | Unreal | GameMaker | Defold |
|---|---|---|---|---|---|
| 9-slice frame | `NinePatchRect`, or a `StyleBoxTexture` in a `Theme` | No built-in part: nine `SpriteBatch.Draw` calls with source rectangles | Slate brush with Draw As set to `Box` (or `Border`) and its `Margin` | Sprite Nine Slice (`sprite_set_nineslice`, `sprite_nineslice_create`), drawn with `draw_sprite_stretched` | GUI box node slice9 (`gui.set_slice9(node, vector4)`) |
| Pixel-crisp scaling | `texture_filter` set to `TEXTURE_FILTER_NEAREST`; project setting `display/window/stretch/scale_mode` set to `integer` | `SamplerState.PointClamp` in `SpriteBatch.Begin` | Nearest texture filter | `gpu_set_texfilter(false)` and the Game Option "Interpolate colours between pixels" off | `game.project` `[graphics]` `default_texture_min_filter` and `default_texture_mag_filter` set to `nearest` |
| UI shader | `ShaderMaterial` with a canvas item shader, on the control's `material` | `Effect` passed to `SpriteBatch.Begin` | Material with Material Domain set to `User Interface`, on the brush | `shader_set(shader)` ... `shader_reset()` around the draw | `gui.set_material(node, material)` |
| Focus routing | `focus_neighbor_*` and `grab_focus()` on each `Control` | The game's own focus graph; the framework has no UI focus | Widget navigation rules | The game's own focus graph; UI Layers and Flex Panels do layout only | The game's own focus graph; `acquire_input_focus` routes input, not UI focus |
| Device swap for prompts | Type of the last `InputEvent` (`InputEventJoypadButton`, `InputEventJoypadMotion`, `InputEventKey`, `InputEventMouse`); `Input.get_joy_name()` gives the pad name to match a glyph set against | The device whose state changed last; `GamePad.GetCapabilities(...).DisplayName` gives the pad name to match a glyph set against | CommonUI: `UCommonInputSubsystem` (`GetCurrentInputType`, `OnInputMethodChangedNative`); `UCommonActionWidget` shows the icon of an input action | `gamepad_is_connected`, `gamepad_get_description(device)` for the pad name, `keyboard_check_pressed` for keys | `action.source == hash("gamepad")` in `on_input`, and the Connected and Disconnected bindings; the pad-name field is not verified |
| Rumble | `Input.start_joy_vibration(device, weak_magnitude, strong_magnitude, duration)`: weak first, duration in seconds | `GamePad.SetVibration(index, leftMotor, rightMotor)`: strong (left, low-frequency) first, no duration, so the game sets both to 0 when the cue ends | `APlayerController::PlayDynamicForceFeedback`: one intensity (0-1), a duration, and a flag for each of the four motors (large and small, left and right). The duration unit and the motor that is the strong one are not verified | `gamepad_set_vibration(device, left_motor, right_motor)`, 0-1, no duration, so set both to 0 when the cue ends; Windows (XInput), PlayStation and Xbox only | No rumble API found; not verified as absent |
