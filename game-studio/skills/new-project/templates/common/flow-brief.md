# {{PROJECT}} — Google Flow & Nano Banana 3 Visual Brief

Use **Nano Banana 3** inside Antigravity (`image-generator` subagent) for in-repo style anchors, transparent sprite cutouts, icons, and UI mockups, and **Google Flow** (Imagen + Veo) for moodboards, motion tests, and trailer previsualization.

## 1. Nano Banana 3 (Inside Antigravity)
- **Style Anchor:** `{{DOCROOT}}/art/style-anchor.png` (generated from `{{DOCROOT}}/theme.md` and `{{DOCROOT}}/art-bible.md`).
- **Rule:** Pass `style-anchor.png` as the reference for every follow-up sprite, icon, portrait, or UI element so assets stay visually consistent without drift.
- **Native Capabilities to Use:** Request exact HEX colors from `{{DOCROOT}}/theme.md`, transparent background cutouts for sprites/icons, layer splitting (background/graphic/text), and layered SVGs with live text for HUD or web UI.
- **Batch Assets:** For 10+ assets, use the Gemini API plugin with `gemini-nano-banana-3` and `style-anchor.png` as the reference input.

## 2. Google Flow Ingredients (Character & World Consistency)
Upload `style-anchor.png` plus key silhouettes from `{{DOCROOT}}/art-bible.md` into Flow as **Ingredients**:
- **Hero / Player Subject:** [Fill after art-bible pass]
- **Signature Environment / Biome:** [Fill after design framework pass]
- **Key Prop / Enemy / UI Focal Point:** [Fill after design framework pass]

## 3. Scene Builder Trailer Previs (Veo)
Prototype your trailer beats in Flow before scripting in-engine capture rigs:
1. **Hook (0–5s):** Core verb in motion, high-contrast focal subject.
2. **World & Loop (5–20s):** Biome pan, progression beat, UI glimpse.
3. **Escalation (20–40s):** Fast cuts of peak action or boss/hazard reveal.
4. **Title Card (40–45s):** Clean title reveal matching `{{DOCROOT}}/theme.md`.

*(Note: Flow and Nano Banana outputs carry invisible SynthID watermarks—keep final shipped game assets and Steam capsules compliant with `{{DOCROOT}}/copyright_ip.md` and `{{DOCROOT}}/ai-assets.md`.)*
