# 3D Asset & Runtime Optimization Budgets

Read this before importing, generating, rigging, or optimizing 3D assets in Redot 3D, Godot 3D, Unreal Engine 5, or Three.js. Ignore this file on 2D-only projects.

## 1. Mesh Budgets & Decimation

Raw AI-generated meshes (Meshy, Tripo, Rodin) and high-poly sculpts commonly ship at 200k–500k+ triangles with dense interior noise. Decimate to role budgets before engine import:

| Asset Role | Target Triangles (LOD0) | Notes |
| :--- | :--- | :--- |
| Hero / first-person held asset | `15k–30k` | Preserve silhouette and close-camera bevels; strip hidden interior faces. |
| Interactive / midground prop | `1k–5k` | Match detail to camera screen coverage, not world size. |
| Distant / background prop | `<= 500` | Simple silhouette; rely on baked normals and shared atlases. |

- Always inspect silhouette and UV distortion after every decimation pass.
- **Avoid:** Applying one uniform decimation ratio across an entire asset (collapses faces, hands, and thin edges first).
- **UE5 Nanite note:** Static opaque Nanite meshes skip manual triangle/LOD decimation, but these budgets still strictly apply to skinned/deforming skeletal meshes, translucent meshes, masked foliage (high overdraw), Redot/Godot 3D, and Three.js.

## 2. Retopology for Deforming Meshes

- Use clean **quad flow** with concentric edge loops around deforming joints (shoulders, elbows, knees, hips, fingers) and facial features (eyes, mouth). Triangles are fine on rigid non-deforming surfaces.
- A clean `15k–25k` quad hero deforms far better and skins faster than a `50k` auto-triangulated mesh.
- **Avoid:** Shipping auto-triangulated or raw AI topology on an animated hero character.

## 3. LOD Chains & Distance Impostors

- Build a 3-tier LOD chain for non-Nanite 3D assets (`LOD0 100%`, `LOD1 ~50%`, `LOD2 ~15%`) plus billboard/octahedral impostors for distant props (`> 100 m` or small screen-space bounds).
- Tune switch distances by screen-space coverage (typical starting point: `10 m` and `30 m` for human-scale assets), then verify visually for popping.
- **Avoid:** Shipping one full-detail mesh across the entire map.

## 4. High-to-Low Texture Baking

- Bake **Normal + Ambient Occlusion (AO) + Curvature** together from the high-poly sculpt onto the clean low-poly mesh using a tight cage offset, and inspect every bake under neutral + in-game lighting for ray misses and hard seams.
- Match map resolution to viewing distance: `2K` for hero/first-person assets (and shared prop atlases), `512`–`1K` for small or midground standalone props.
- **Avoid:** Relying on blurry `512 px` normal maps on close-up hero meshes, or wasting standalone `2K`/`4K` textures on tiny clutter.

## 5. Material Consolidation & Texture Atlasing

- Every unique material adds draw-call and shader-state cost. Pack related static props into shared `2K` atlases with at least `8 px` UV island padding (prevents mipmap bleed) and reuse shared materials scene-wide.
- **Avoid:** Assigning a unique material instance per minor prop.

## 6. GPU Instancing

- Batch repeated environment assets (trees, rocks, fences, crates, debris) with GPU instancing (`MultiMeshInstance3D` in Redot/Godot, `InstancedMesh` in Three.js, `HISM`/`ISM` in Unreal) with per-instance scale, rotation, and tint variation plus distance culling.
- **Avoid:** Duplicating hundreds of identical static mesh nodes/draw calls by hand.

## 7. Culling (Frustum, Occlusion & Interiors)

- Keep frustum culling enabled everywhere.
- **Redot / Godot 4:** Use `OccluderInstance3D` (`Bake Occluders`) for both dense exteriors and interior walls/doorways (Godot 4 removed Godot 3's `Room`/`Portal` nodes).
- **Unreal Engine 5:** Rely on hardware occlusion queries, Precomputed Visibility Volumes, and HLODs.
- **Three.js / custom renderers:** Use frustum culling, distance culling, and explicit sector/portal culling for indoor maps where implemented.
- Verify culling bounds and overdraw in wireframe/debug view so occluded rooms cost nothing.

## 8. Skeleton & Bone Budgets (Pairs with `/hand-animations`)

- **Hero / first-person rigs:** Target `<= 75` active bones. Keep full finger chains where `/hand-animations` retargeting and close-up grips are visible.
- **Midground / background NPCs:** Target `<= 40` bones; strip finger bones on extras and bake secondary cloth/hair/physics bones into animations or simplified spring chains.
- **Avoid:** Running a full 75+ bone facial/finger rig on every distant crowd NPC.

## 9. Shipping Compression (By Engine Target)

- Keep source/retarget `.glb` files uncompressed during authoring (required by `/hand-animations` `retarget/glb.js`).
- **Runtime-GLB targets (Three.js / web):** Compress shipping `.glb` assets with `gltf-transform` using **Meshopt** geometry and **KTX2/BasisU** textures (`etc1s` for color/albedo maps; `uastc` for normal and data maps). Target `< 5 MB` initial playable load where possible (pair with `opengame-loading` when enabled).
- **Redot / Godot 4 & Unreal Engine 5:** Import uncompressed `.glb`/`.fbx` sources and let the engine importer/cooker apply native VRAM texture compression (BPTC/BC/ETC2/ASTC) and mesh/animation compression. Do **not** pre-compress with `KHR_texture_basisu` or `EXT_meshopt_compression` before Godot/Redot import (unsupported by built-in `GLTFDocument` import) or UE5 cooking.
- **Avoid:** Shipping raw uncompressed `40 MB` PNG-embedded GLBs to web players.

## 10. Profile First, Measure Tails

- Never optimize from guesswork. Add a dev-only stats overlay (frame time, draw calls, triangles, active lights/shaders, memory) and profile with engine profilers or RenderDoc before changing assets.
- Measure **median, p99, and 1% low** frame times on the real player path — not average FPS alone (`16.6 ms` ceiling for 60 fps, with p99 held close to median). Make **one change per measurement** and record before/after deltas.
