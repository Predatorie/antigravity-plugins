---
name: hand-animations
description: >-
  Retargets 64 MIT-licensed 60 fps 3D hand and finger animations from
  kevintngo/handcraft onto any skinned .glb character rig on demand (via a
  sparse ~5.4 MiB download into a user-local cache with zero repo bloat),
  and wires bone-masked finger and wrist layering for Three.js / OpenGame
  3D, Redot / Godot 3D, and Unreal Engine 5. Use for /hand-animations,
  when a 3D character has stiff or mitten hands, or when adding
  first-person grips, prop interactions, climbing holds, or hand gestures.
---

# hand-animations

This skill gives any 3D game project access to the 64 MIT-licensed 60 fps hand animations and GLB retargeter from [kevintngo/handcraft](https://github.com/kevintngo/handcraft) without bundling ~258 MB of binary assets into `synced-plugins` or into your game repo.

Each motion supports left and right hands (128 sided actions) and separates finger curves from optional wrist motion (`--wrist`) so your game's arm IK places the wrist while Handcraft drives the fingers and contact timing.

## 1. Prerequisites & On-Demand Sparse Cache

Requires **Git** and **Node.js `>= 22.12.0`** (`node -v`).

Keep Handcraft in a user-local cache outside your game repo. Cone-mode sparse checkout downloads only ~5.4 MiB (`library/`, `retarget/`, `tools/`, and root `package.json`/`LICENSE`/`NOTICE`) and skips the 197 MB Unreal assets and 48 MB Blender files unless you need them.

### Linux & macOS
```bash
HC_CACHE="${HOME}/.cache/handcraft"
HC_COMMIT="af2c578e6489afe88bf5dcc092a5da5cac11be68"
if [ ! -d "${HC_CACHE}/.git" ]; then
  mkdir -p "${HC_CACHE}"
  git -C "${HC_CACHE}" init -q
  git -C "${HC_CACHE}" remote add origin https://github.com/kevintngo/handcraft.git
  git -C "${HC_CACHE}" sparse-checkout set library retarget tools
fi
if [ "$(git -C "${HC_CACHE}" rev-parse HEAD 2>/dev/null || true)" != "${HC_COMMIT}" ]; then
  git -C "${HC_CACHE}" fetch --depth 1 --filter=blob:none origin "${HC_COMMIT}"
  git -C "${HC_CACHE}" checkout --detach FETCH_HEAD
fi
[ "$(git -C "${HC_CACHE}" rev-parse HEAD)" = "${HC_COMMIT}" ] || { echo "Handcraft commit mismatch" >&2; exit 1; }
npm --prefix "${HC_CACHE}" ci --omit=dev --ignore-scripts
```

### Windows (PowerShell)
```powershell
$HcCache = Join-Path $env:LOCALAPPDATA "handcraft"
$HcCommit = "af2c578e6489afe88bf5dcc092a5da5cac11be68"
if (-not (Test-Path (Join-Path $HcCache ".git"))) {
  New-Item -ItemType Directory -Force -Path $HcCache | Out-Null
  git -C $HcCache init -q
  git -C $HcCache remote add origin https://github.com/kevintngo/handcraft.git
  git -C $HcCache sparse-checkout set library retarget tools
}
$CurrentHead = (git -C $HcCache rev-parse HEAD 2>$null)
if ($CurrentHead -ne $HcCommit) {
  git -C $HcCache fetch --depth 1 --filter=blob:none origin $HcCommit
  git -C $HcCache checkout --detach FETCH_HEAD
}
if ((git -C $HcCache rev-parse HEAD) -ne $HcCommit) { throw "Handcraft commit mismatch" }
npm --prefix $HcCache ci --omit=dev --ignore-scripts
```

To upgrade Handcraft later, review the upstream diff first, then bump `HC_COMMIT` / `$HcCommit` to the new reviewed 40-character SHA instead of running `git pull`.

### Unreal Engine 5 Native Plugin / FBX Sources (Optional)
- **UE 5.9 native content plugin** (`unreal/Plugins/Handcraft`, ~197 MB):
  ```bash
  git -C "${HC_CACHE}" sparse-checkout add unreal/Plugins/Handcraft
  ```
- **Earlier UE5 versions (FBX sources only, skips UE 5.9 `.uasset`s):**
  ```bash
  git -C "${HC_CACHE}" sparse-checkout add unreal/Plugins/Handcraft/SourceArt
  ```
(On Windows PowerShell, substitute `$HcCache` for `"${HC_CACHE}"`.)

## 2. Action Catalog (`library/catalog.json`, 64 Actions at 60 fps)

Use the exact ID below for `--id <ActionId>`:

| Group | Action IDs (8 each) |
| --- | --- |
| **Presence** | `Rest`, `Stretch`, `Fatigue`, `Chill`, `Flinch`, `Hesitate`, `Fidget`, `Resolve` |
| **Signals** | `Point`, `Halt`, `Beckon`, `Wave`, `Two`, `Circle`, `Approve`, `Easy` |
| **Dexterity** | `Oppose`, `Ripple`, `Gather`, `Countdown`, `Quotation`, `Articulate`, `Fan`, `Flick` |
| **Touch** | `Tap`, `DoubleTap`, `Press`, `Swipe`, `ZoomIn`, `ZoomOut`, `Drum`, `ThumbSlide` |
| **Grips** | `Rail`, `Handle`, `Loop`, `Line`, `Cup`, `Pinch`, `Card`, `Case` |
| **Manipulation** | `Dial`, `Token`, `Stylus`, `Feed`, `Catch`, `Toss`, `Cover`, `RollGrip` |
| **Climbing** | `TakeHold`, `BearWeight`, `Slip`, `Recover`, `LeaveHold`, `Crimp`, `Sloper`, `Nub` |
| **Exchange** | `OfferRing`, `ReceiveRing`, `CarryBar`, `HelpLift`, `AdvanceLine`, `FollowLine`, `SteadyTube`, `TwistCap` |

Contact frames, grip timing markers, and reference prop dimensions (in millimeters) live in `${HC_CACHE}/library/catalog.json`, `objects.json`, and `pressure.json`.

## 3. Retarget onto Your Character's Skinned `.glb` Rig

Run `tools/retarget.mjs` against your character's skinned `.glb` file:

```bash
# Single action on both hands (recommended for lean browser / OpenGame bundles)
node "${HC_CACHE}/tools/retarget.mjs" \
  --target path/to/character.glb \
  --out path/to/character_handle.glb \
  --side both \
  --id Handle \
  --wrist
```

On Windows PowerShell:
```powershell
node (Join-Path $HcCache "tools\retarget.mjs") `
  --target path\to\character.glb `
  --out path\to\character_handle.glb `
  --side both `
  --id Handle `
  --wrist
```

### Flags & Guards
- `--side l | r | both`: Target hand(s) (defaults to `r` when omitted).
- `--id <ActionId>`: Export one action from the catalog. Omit `--id` to retarget all 64 actions in one batch.
- `--wrist`: Include the optional wrist motion track alongside finger curls (leave off when gameplay arm IK owns wrist orientation completely).
- `--map <mapping.json>`: Custom bone mapping JSON if your rig uses non-standard finger names. Canonical source joints in `library/bindings.json` are `hand_l`/`hand_r` plus `index_01..03`, `middle_01..03`, `ring_01..03`, `pinky_01..03`, and `thumb_01..03` (suffixed `_l` / `_r`).
- `--keep-rest`: Preserve the target rig's per-joint finger rest pose (still aligns the palm frame) instead of aligning each finger bone's rest axes to the source rig.
- `--raw`: Disable skinned-mesh finger self-collision and interpenetration fitting (`retarget/fit.js`).
- **Input GLB preconditions:** `retarget/glb.js` expects an uncompressed `.glb` with embedded buffers/images (rejects Draco/Meshopt/BasisU `extensionsRequired`). Decompress or re-export uncompressed before retargeting; re-compress with KTX2 + Meshopt only for runtime-GLB targets (Three.js/web), and import uncompressed into Redot/Godot 4 or UE5 per `game-studio/references/3d-optimization.md`.
- **Rig bone budgets:** Reserve full finger chains (`<= 75` bones) for hero/first-person rigs where hand clips are visible; strip finger bones on distant NPCs (`<= 40` bones) per `game-studio/references/3d-optimization.md`.
- **New file guard:** `tools/retarget.mjs` writes with `wx` and refuses to overwrite `--out` or `--target`. Delete any stale output `.glb` before re-running.

## 4. Engine Layering (Keep Arm IK Separate)

Never replace full-body locomotion with a hand clip; always mask hand tracks onto finger (and optional wrist) bones on top of body pose and arm IK:

- **Three.js / OpenGame 3D:** Load the retargeted `.glb` clips into `AnimationMixer`. Keep only finger (and optional wrist) `KeyframeTrack`s so body locomotion and first-person arm IK stay authoritative. Pair with `opengame-characters` (audit every clip on the character's own rig; eliminate mitten hands) and `opengame-weapons` (held viewmodel alignment).
- **Redot / Godot 3D:** Import the retargeted `.glb` as an `AnimationLibrary`. In `AnimationTree`, blend hand clips via `Blend2` / `Add2` with the bone filter enabled only on finger chains (`index_01_*`..`thumb_03_*`) and optional `hand_*` when using `--wrist`.
- **Unreal Engine 5:** For UE 5.9, copy `unreal/Plugins/Handcraft` into `Plugins/` and enable **Handcraft** (for earlier UE5 versions, import the retargeted `.glb` or `SourceArt` FBX). In the Animation Blueprint, apply finger sequences via **Layered Blend per Bone** with branch filters at `index_01_*` through `thumb_01_*` (include descendants), optionally layer the `_wrist` sequence at `hand_*` on the same clock, and use the `Grip` notify markers to trigger gameplay physics handoffs.

## 5. Verification & Attribution Gate

1. **Inspect on the actual rig in-engine:** Check rest palm orientation, thumb opposition without finger self-intersection, prop/weapon wrap contact, and zero drift on forearm/upper-body bones before shipping.
2. **Preserve MIT attribution:** `kevintngo/handcraft` is MIT licensed (`Copyright (c) 2026 Kevin Ngo`) and bundles a Three.js MIT notice (`NOTICE`). Whenever a game ships retargeted Handcraft clips or Unreal plugin assets, copy `LICENSE` and `NOTICE` credits into that game's `THIRD_PARTY_LICENSES.md` or credits screen.
