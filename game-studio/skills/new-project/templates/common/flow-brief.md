# {{PROJECT}} — Media & Previs Brief (Nano Banana 3, Flow, Genie 4, Lyria, Gemini Audio)

Use **Nano Banana 3** inside Antigravity (`image-generator` subagent) for in-repo style anchors, transparent sprite cutouts, icons, and UI mockups. Use your Google AI Ultra media tools upstream for 3D previs, trailers, music, and VO.

## 1. Nano Banana 3 (Inside Antigravity)
- **Style Anchor:** `{{DOCROOT}}/art/style-anchor.png` (generated from `{{DOCROOT}}/theme.md` and `{{DOCROOT}}/art-bible.md`).
- **Rule:** Pass `style-anchor.png` as the reference for every follow-up sprite, icon, portrait, or UI element so assets stay visually consistent without drift.
- **Native Capabilities:** Request exact HEX colors from `{{DOCROOT}}/theme.md`, transparent background cutouts for sprites/icons, layer splitting (background/graphic/text), and layered SVGs with live text for HUD or web UI.
- **Batch Assets:** For 10+ assets, use the `gemini-api` plugin with `gemini-nano-banana-3` and `style-anchor.png` as the reference input.

## 2. Genie 4 (Playable 3D World Previs)
Upload `{{DOCROOT}}/art/style-anchor.png` into **Project Genie** (or `genie-4` via `gemini-api`) before greyboxing levels:
- **Test:** Walk the biome at 24 fps with WASD to validate scale, sightlines, lighting, and mood.
- **Mid-Session Steers:** Test weather, time-of-day, and hazard variations live, then capture reference frames into `{{DOCROOT}}/art/` for level design.

## 3. Google Flow & Veo (Ingredients + Trailer Previs)
Upload `style-anchor.png` plus key silhouettes from `{{DOCROOT}}/art-bible.md` into Flow as **Ingredients**:
- **Hero / Player Subject:** [Fill after art-bible pass]
- **Signature Environment / Biome:** [Fill after design framework pass]
- **Key Prop / Enemy / UI Focal Point:** [Fill after design framework pass]

Prototype trailer beats in Flow's **Scene Builder (Veo)** before scripting in-engine capture rigs:
1. **Hook (0–5s):** Core verb in motion, high-contrast focal subject.
2. **World & Loop (5–20s):** Biome pan, progression beat, UI glimpse.
3. **Escalation (20–40s):** Fast cuts of peak action or boss/hazard reveal.
4. **Title Card (40–45s):** Clean title reveal matching `{{DOCROOT}}/theme.md`.

## 4. Lyria & Google Flow Music (Soundtrack & Adaptive Stems)
Generate up to 3-minute tracks and stems from `{{DOCROOT}}/theme.md` and `style-anchor.png` (Lyria 3.5 via `gemini-api` accepts up to 10 concept images):
- **Cues to Draft:** Main menu theme, core loop / biome bed, combat escalation stem, boss theme.
- **Shipping Gate:** Edit loop points by hand, pass the Audio checklist in `{{DOCROOT}}/ai-assets.md` (loop seams, mud, metallic artifacts), and pack via `/game-audio` (MonoGame) or the engine audio pipeline.

## 5. Gemini Audio (VO, Playtest Transcription & Live Reviews)
- **Speech Generation (TTS / Voice Design):** Batch-generate temp or final NPC barks, tutorial VO, and announcer lines from `{{DOCROOT}}/localization.md` string tables via `gemini-api`.
- **AI Transcription:** Record spoken playtest feedback while playing a build and transcribe it directly into `{{DOCROOT}}/spec.md` or your bug list.
- **Live Dialogue:** Use hands-free voice brainstorming during playtests.

*(Compliance: check current commercial terms for each consumer Ultra vs. Gemini API output before shipping, and log every used asset in `{{DOCROOT}}/copyright_ip.md`, `{{DOCROOT}}/ai-assets.md`, and Steam's AI disclosure.)*
