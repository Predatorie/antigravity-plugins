# {{PROJECT}} — Gemini Notebook Handoff

Use Gemini Notebook as the design brain and simulation lab for **{{PROJECT}}** ({{STACK}}) so Antigravity quota stays focused on architecture, code, and verification.

## 1. Sources to Upload
Create a Notebook named **{{PROJECT}} — Design Brain** and upload:
- `{{DOCROOT}}/spec.md`
- `{{DOCROOT}}/theme.md`
- `{{DOCROOT}}/art-bible.md`
- `{{DOCROOT}}/design/` (framework, screen specs, combat balance sheets as they land)
- Any lore notes, dialogue scripts, or CSV balance tables

## 2. High-Value Prompts to Run in Notebook
- **Scope & Continuity Audit:**
  > Review all uploaded docs for {{PROJECT}}. List contradictions between spec, theme, and design docs, plus any mechanic that lacks a clear player feedback loop.
- **Economy / Balance Simulation (Python):**
  > Using Python, simulate 1,000 runs of the core loop / combat numbers in these docs. Report median time-to-kill, dead-end resource states, and dominant strategies.
- **Pacing Check (Audio Overview):**
  > Generate an Audio Overview focused on the first 10 minutes of player experience and flag where pacing drags or onboarding overloads the player.

## 3. Bring Decisions Back to Antigravity
Paste any settled design or balance changes into `{{DOCROOT}}/spec.md` or `{{DOCROOT}}/design/`, then `@`-mention the updated doc in Antigravity and run `/plan`.
