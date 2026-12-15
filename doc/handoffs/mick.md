# Handoff - mick - 2026-12-15
Sync the new `game-studio` engineering standards, AAA coach-mark rule, `/code-review`, `/security-review` (with every-10th-PR `security-cadence.sh`), `/be-ambitious`, automated `/localize` workflow, `code-reviewer` subagent, and `pixel-art-pipeline` across macOS, Windows, and Linux.

## Resume here
**Next step (AGENT ACTION ON MAC / WINDOWS FIRST):**
1. Check `~/.gemini/config/synced-plugins` (macOS/Linux) or `%USERPROFILE%\.gemini\config\synced-plugins` (Windows). If missing, clone and run `setup.sh` / `setup.ps1`; if present, run `git pull` + `setup.sh` / `setup.ps1`.
2. Remove any legacy machine-local duplicates (`aaa-screen-quality-bar.md`, `no-secrets-in-git.md`, `engineering-standards.md`, `pixel-art-asset-workflow.md`, local `code-review`/`security-review`/`code-reviewer`) so `synced-plugins/game-studio/` is the single owner.
3. Verify `security-cadence.sh` syntax and read-only `--check` on your platform (macOS stock `/bin/bash`, Windows Git Bash `C:\Program Files\Git\bin\bash.exe`).
4. If not already done on this machine, verify `pixel-art-pipeline` prerequisites (`pillow`, `numpy`, `dotnet-mgfxc`) and wire local `redot-mcp` (see `README.md`).

### macOS (Terminal, stock bash 3.2)
```bash
# 1. Sync shared plugins (or git clone if fresh machine)
git -C ~/.gemini/config/synced-plugins pull
~/.gemini/config/synced-plugins/setup.sh

# 2. Remove stale local duplicates so synced game-studio is the sole owner
rm -rf ~/.gemini/config/rules/pixel-art-asset-workflow.md \
       ~/.gemini/config/rules/engineering-standards.md \
       ~/.gemini/config/rules/aaa-screen-quality-bar.md \
       ~/.gemini/config/rules/no-secrets-in-git.md \
       ~/.gemini/config/skills/code-review \
       ~/.gemini/config/skills/security-review \
       ~/.gemini/config/agents/code-reviewer \
       ~/.gemini/config/agents/code-reviewer.md

# 3. Verify security-cadence.sh and its regression suite under stock macOS bash 3.2
chmod +x ~/.gemini/config/synced-plugins/game-studio/skills/security-review/scripts/security-cadence.sh \
         ~/.gemini/config/synced-plugins/game-studio/skills/security-review/scripts/test-security-cadence.sh
/bin/bash ~/.gemini/config/synced-plugins/game-studio/skills/security-review/scripts/test-security-cadence.sh
# Expect: ALL 14 SECURITY-CADENCE TESTS PASSED
(cd ~/.gemini/config/synced-plugins && /bin/bash game-studio/skills/security-review/scripts/security-cadence.sh --check)
# Expect: OK: ... or DUE: ... (exit 0)

# 4. Verify pixel-art-pipeline character IK/gait scripts and prerequisites
python3 -m pip install --upgrade pillow numpy
for s in build_mannequin_library.py extract_nb3_strip.py stabilize_strip.py assemble_sheet.py process_character_strip.py generate_normals.py; do
  python3 ~/.gemini/config/synced-plugins/game-studio/skills/pixel-art-pipeline/scripts/$s --selftest
done
python3 ~/.gemini/config/synced-plugins/game-studio/skills/architect-analysis/scripts/check_citations.py --selftest
dotnet tool install -g dotnet-mgfxc || dotnet tool update -g dotnet-mgfxc
```

### Windows (PowerShell)
`security-cadence.sh` requires Git Bash (`C:\Program Files\Git\bin\bash.exe`; do not invoke `Git\usr\bin\bash.exe` directly from Windows). PowerShell does not expand `~` for external executables, so pass `$env:USERPROFILE`.

```powershell
# 1. Sync shared plugins (or git clone if fresh machine)
git -C "$env:USERPROFILE\.gemini\config\synced-plugins" pull
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\synced-plugins\setup.ps1"

# 2. Remove stale local duplicates so synced game-studio is the sole owner
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue `
  "$env:USERPROFILE\.gemini\config\rules\pixel-art-asset-workflow.md", `
  "$env:USERPROFILE\.gemini\config\rules\engineering-standards.md", `
  "$env:USERPROFILE\.gemini\config\rules\aaa-screen-quality-bar.md", `
  "$env:USERPROFILE\.gemini\config\rules\no-secrets-in-git.md", `
  "$env:USERPROFILE\.gemini\config\skills\code-review", `
  "$env:USERPROFILE\.gemini\config\skills\security-review", `
  "$env:USERPROFILE\.gemini\config\agents\code-reviewer", `
  "$env:USERPROFILE\.gemini\config\agents\code-reviewer.md"

# 3. Verify security-cadence.sh and its regression suite via Git Bash (keep LF line endings via .gitattributes)
$Cadence = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\security-review\scripts\security-cadence.sh"
$CadenceTest = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\security-review\scripts\test-security-cadence.sh"
& 'C:\Program Files\Git\bin\bash.exe' $CadenceTest
# Expect: ALL 14 SECURITY-CADENCE TESTS PASSED
Push-Location "$env:USERPROFILE\.gemini\config\synced-plugins"
& 'C:\Program Files\Git\bin\bash.exe' $Cadence --check
Pop-Location
# Expect: OK: ... or DUE: ... (exit 0)

# 4. Verify pixel-art-pipeline character IK/gait scripts and prerequisites
python -m pip install --upgrade pillow numpy
$PixelScripts = "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\pixel-art-pipeline\scripts"
foreach ($s in "build_mannequin_library.py","extract_nb3_strip.py","stabilize_strip.py","assemble_sheet.py","process_character_strip.py","generate_normals.py") {
  python "$PixelScripts\$s" --selftest
}
python "$env:USERPROFILE\.gemini\config\synced-plugins\game-studio\skills\architect-analysis\scripts\check_citations.py" --selftest
dotnet tool update -g dotnet-mgfxc
```

### Verify in a Fresh Antigravity Session (All Platforms)
Confirm:
- `engineering-standards.md`, `aaa-screen-quality-bar.md` (with Rule 9 Coach Marks), and `no-secrets-in-git.md` load from `synced-plugins/game-studio/rules/` with no local duplicates.
- `/code-review`, `/security-review`, `/architect-analysis`, and `/be-ambitious` appear in the `/` skill menu.
- `code-reviewer` appears in available subagents.

## What I did this session
- Migrated `/architect-analysis` into pure-Antigravity `game-studio/skills/architect-analysis/` (`SKILL.md` adapted for `AGENTS.md` + `invoke_subagent` + `ask_question`, `stack-dotnet.md`, `stack-godot.md`, and cross-platform `scripts/check_citations.py` with built-in `--selftest` covering all contract and citation edge cases) and added pointers in `new-project` `architecture.md` templates (`monogame`, `godot-csharp`, `godot-gdscript`, `unreal`) and `README.md`.
- Added automatic asset routing and `/pixel-art-pipeline pixellab` fallback -> Studio Finish workflow in `game-studio/rules/pixel-art-pipeline.md` and `game-studio/skills/pixel-art-pipeline/SKILL.md` so non-humanoids (e.g., horses/quadrupeds), side-scrollers, and bespoke combat cycles automatically route to PixelLab `animate_image_pixminimax` and finish through `snap_palette.py` + Aseprite 1-px outline + `generate_normals.py`/`validate_normals.py`.
- Added `/pixel-art-pipeline character` mode (clean-room lean integration of `nb3-pixel-character-craft` CC0/MIT 2-Bone IK mannequins, sub-pixel grid extraction, Gait Physics QC, auto-mirrored multi-direction assembly, and `process_character_strip.py` chained into `snap_palette.py` + per-row Aseprite 1-px outline + multi-row `generate_normals.py`/`validate_normals.py`; updated `SKILL.md`, `rules/pixel-art-pipeline.md`, `references/character-prompts.md`, `THIRD_PARTY_LICENSES.md`, and `README.md`).
- Added standalone `/be-ambitious` skill (`game-studio/skills/be-ambitious/SKILL.md` + MIT `LICENSE`) and updated `THIRD_PARTY_LICENSES.md` and `README.md` (2026-12-13).
- Added pure-Antigravity synced rules to `game-studio/rules/`:
  - `engineering-standards.md` (Architecture & Design, Unit & UI Test Coverage, Localization, Exception & Error Handling, No AI Tells in UI, Fresh-Agent Code Review gate, Security-by-Default & Every-10th-PR `/security-review`).
  - `aaa-screen-quality-bar.md` (moved from local `~/.gemini/config/rules/` and added Rule 9: Contextual Coach Marks for First-Time Players, settings-toggleable and game-themed).
  - `no-secrets-in-git.md` (moved from local `~/.gemini/config/rules/`).
- Aligned `game-studio/rules/global-directives.md` and `game-studio/rules/writing.md` so `/humanize` applies strictly to in-game player-facing text in game projects (skipping PR descriptions/comments and non-in-game docs) and PR creation/updates require fresh-agent `/code-review`.
- Added pure-Antigravity `game-studio/agents/code-reviewer.md`, `game-studio/skills/code-review/` (`SKILL.md` + `references/review-rules.md`), and `game-studio/skills/security-review/` (`SKILL.md` + `scripts/security-cadence.sh` storing markers strictly in `<git-common-dir>/agy-review/security/` with zero Claude/Codex coupling).
- Added `__pycache__/` and `*.pyc` to `.gitignore`, removed legacy local duplicates on Linux, committed `test-security-cadence.sh`, and verified 14/14 regression tests plus fresh-agent `/code-review`.

## Open threads
- **macOS & Windows:** Pull `synced-plugins`, remove stale local duplicates (`engineering-standards.md`, `aaa-screen-quality-bar.md`, `no-secrets-in-git.md`, `pixel-art-asset-workflow.md`, and local `code-review` / `security-review` / `code-reviewer` / `code-reviewer.md`), and run the `test-security-cadence.sh` verification block above.
- **macOS & Windows:** If not yet done, install `pillow`, `numpy`, and `dotnet-mgfxc`, and wire local `redot-mcp` (see `README.md`).

## Decisions & rationale
- **Pure Antigravity, zero symlinks, zero Claude/Codex coupling:** All rules, skills, scripts, and subagents live directly in `synced-plugins/game-studio/` and store security cadence markers solely under `<git-common-dir>/agy-review/security/`.
- **Single owner per rule:** `named-values.md` and `code-comments.md` already exist as glob rules in `game-studio/rules/`; `engineering-standards.md` cross-references them instead of duplicating them, and local copies of `aaa-screen-quality-bar.md` and `no-secrets-in-git.md` are retired in favor of the synced versions.
- **PowerShell `~` safety:** Documented explicit `$env:USERPROFILE` invocation for `C:\Program Files\Git\bin\bash.exe` on Windows because PowerShell does not expand `~` for external executables.

## Files & pointers
- Touched: `.gitignore`, `README.md`, `THIRD_PARTY_LICENSES.md`, `doc/handoffs/mick.md`, `game-studio/rules/{global-directives.md,writing.md,engineering-standards.md,aaa-screen-quality-bar.md,no-secrets-in-git.md,pixel-art-pipeline.md}`, `game-studio/agents/code-reviewer.md`, `game-studio/skills/{architect-analysis,code-review,pixel-art-pipeline,security-review}/**`, `game-studio/skills/new-project/templates/*/architecture.md`
- Start at: `doc/handoffs/mick.md` and `README.md`

---
_Updated on 2026-12-15._
