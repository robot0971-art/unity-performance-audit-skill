---
name: unity-optimize
description: Analyze Unity projects and generate broad optimization reports. Use when Codex is asked to review a Unity 2D or 3D project for mobile optimization, fill rate, overdraw, thermal/battery risks, target FPS, GPU cost, sprite atlas, tilemap, 2D physics, URP 2D lighting, LOD recommendations, texture/audio compression, draw call reduction, batching/instancing, occlusion culling, networking, Addressables, shader variants, terrain, URP/HDRP settings, lighting, UI, scripts/CPU, GC allocations, memory, scene architecture, asset import settings, animation, particles/VFX, build size, platform profiles, auto-fix candidates, profiler risks, Unity MCP enhanced live editor analysis, or to create a Unity optimization report from project assets, scenes, profiler data, or Unity MCP/editor access.
---

# Unity Optimize

## Workflow

1. Confirm the Unity project root. Prefer the directory containing `Assets/`, `ProjectSettings/`, and `Packages/manifest.json`.
2. Gather static evidence with `scripts/unity_static_scan.py`. Run it from this skill folder or by absolute path:

```bash
python scripts/unity_static_scan.py <unity-project-root> --out <report-dir>/unity-static-scan.json
```

3. Detect the available evidence mode:
   - `Static only`: project files and `unity_static_scan.py`.
   - `Static + Unity MCP`: static scan plus live Unity Editor data.
   - `Static + Unity MCP + Profiler`: static scan, live editor data, and profiler/frame/memory counters.
4. If Unity MCP/editor tools are available, run MCP Enhanced Mode:
   - Use scene hierarchy, asset search, rendering stats, camera screenshots, profiler counters, frame timing, memory counters, physics validation, build settings, and scene validation where useful.
   - Prefer read-only operations unless the user explicitly asks to apply optimizations.
   - Capture the active scene names, loaded scenes, target platform, quality level, render pipeline, and any unavailable tool limitations.
   - Treat Unity MCP live data as stronger evidence than static file inference when they disagree.
   - Label findings as `MCP confirmed`, `static scan`, `profiler confirmed`, or `needs device validation`.
5. Read `references/report-template.md` before writing the final report.
6. Produce a Markdown report in the workspace unless the user requests another format. Include evidence paths, confidence, expected impact, effort, priority score, evidence source, and whether each item is an auto-fix candidate or manual investigation.

## Unity MCP Enhanced Mode

Use Unity MCP when it is installed and connected to an open Unity project. Keep the pass read-only by default.

### Live Scene Audit

Collect loaded scenes, active scene, GameObject count, active/inactive distribution when available, component distribution, renderer counts, collider counts, Rigidbody/Rigidbody2D counts, Canvas/GraphicRaycaster counts, Light/ReflectionProbe counts, Animator/ParticleSystem/VisualEffect counts, Terrain and Tilemap counts, and prefab/scene validation output.

### Live Rendering Stats

Collect rendering stats when available: batches, SetPass calls, draw calls, triangles, vertices, shadow casters, render pipeline, quality level, render scale, and camera context. Use these values to confirm or downgrade static draw-call and GPU-risk findings.

### Live Physics Audit

Use MCP physics tools to inspect physics settings, collision matrix, Rigidbody counts, Collider/MeshCollider counts, Joint counts, query/collision risks, validation results, and fixed timestep concerns. Separate 3D Physics and Physics2D observations when evidence allows it.

### Live UI Audit

Inspect Canvas, GraphicRaycaster, UI Toolkit `UIDocument`, PanelSettings, layout-heavy UI, and screen-space overlay/camera/world-space canvas distribution when available. Screenshot evidence is useful for UI density, overlapping layers, and report context, but do not treat screenshots alone as overdraw proof.

### Live Profiler Snapshot

When profiler tools are available, capture frame timing, CPU/GPU frame time, memory counters, rendering counters, physics counters, and object memory for suspicious assets. If only a single frame is available, label it as a snapshot, not a benchmark.

### Screenshot Evidence

Use Game view or Scene view screenshots for report context, camera framing, UI density, scene complexity, and visual validation. Include screenshot paths in the evidence table when saved. Use camera-specific screenshots only when the missing overlay UI tradeoff is acceptable.

### MCP Safety Rules

- Do not modify GameObjects, components, assets, import settings, scenes, build settings, or packages unless the user explicitly asks for changes.
- Do not start play mode unless required for the requested analysis and the user has allowed it.
- Do not apply auto-fix candidates automatically.
- If MCP tools are unavailable or disconnected, continue with static analysis and report the limitation.
- If MCP data and static scan data conflict, prefer MCP for the currently open scene and static scan for unopened assets/scenes.

## Analysis Areas

### LOD Recommendations

Look for high-poly meshes, repeated large props, distant environment objects, vegetation, rocks, buildings, modular architecture, and non-interactive decoration. Recommend LODGroups where objects are likely visible at multiple distances. Do not recommend LOD for tiny UI, particles, skinned character faces, first-person viewmodels, or objects that are always near camera unless evidence supports it.

When mesh triangle counts are unavailable from static files, report the limitation and infer only from asset names, prefab usage, scene placement, or Unity MCP mesh data.

### Texture Compression

Find textures over 1024 px, uncompressed or default platform import settings, normal maps not marked as normal maps, readable textures, mipmaps disabled on 3D world textures, and UI textures with unnecessary mipmaps. Recommend platform-specific formats:

- Desktop: BC7 for high-quality color/albedo, BC5 for normal maps, BC4/BC5 for masks where appropriate.
- Android: ASTC when supported, ETC2 as a compatibility fallback.
- iOS: ASTC.
- WebGL: Basis/KTX2 or Unity-compatible compressed settings when the project supports it.

Tie recommendations to target platforms from `ProjectSettings` or build settings when known. If target platforms are unknown, list assumptions.

### Draw Call Reduction

Look for many materials, duplicated material variants, multi-material renderers, small static meshes, repeated prefabs without instancing, transparent materials, many lights, and excessive canvases. Recommend static batching, GPU instancing, SRP Batcher compatibility, material atlasing, shared materials, mesh combining for static decoration, UI canvas splitting by update frequency, and light baking when supported by the project.

Avoid generic "combine everything" advice. Note tradeoffs such as memory growth from static batching and worse culling from over-combined meshes.

### Mobile Optimization

Treat mobile as a separate target, not a smaller PC. Review fill rate, overdraw, transparent UI/effects, target FPS, resolution scaling, thermal throttling risk, battery cost, memory limits, shader quality, shadow distance, post-processing, texture formats, and loading spikes. Recommend device testing for FPS stability, skin temperature/thermal state, battery drain, and long-session performance. If no mobile target is configured, mark mobile recommendations as conditional.

### GPU Analysis

Analyze vertex count, triangle count, fragment cost, shader complexity, transparent rendering, post-processing passes, shadow casters, skinning cost, particles, and full-screen effects. Use Unity MCP rendering stats, Frame Debugger, RenderDoc, or profiler data when available. Static scans can only infer GPU risk from asset counts, shader files, renderers, terrain, particles, transparency, and pipeline settings; state that limitation clearly.

### Profiler Capture Checklist

Always include a measurement checklist when the user wants a real optimization report. Cover CPU Timeline, Hierarchy, GC Alloc, GPU Profiler, Rendering Stats, Frame Debugger, Memory Profiler snapshots, Physics/Physics2D modules, UI layout/rebuild markers, Addressables Event Viewer, and target-device captures. Separate baseline captures from after-change captures, and specify the scene, camera path, target device, graphics API, quality level, and build configuration used for comparison.

### 2D Optimization Audit

When 2D assets or components are present, include a dedicated 2D section. Review Sprite Atlas usage, SpriteRenderer batching, material diversity, SortingGroup count, Tilemap chunking, Tilemap Collider plus Composite Collider usage, Rigidbody2D/Collider2D volume, 2D physics timestep, transparent sprite overdraw, large layered backgrounds, Pixel Perfect Camera, URP 2D Renderer, 2D Lights, ShadowCaster2D, skeletal 2D animation, and sprite animation texture memory. Recommend Sprite Atlases, shared materials, tilemap collider merging, reducing overlapping transparent layers, culling offscreen effects, and platform-specific sprite compression.

### Occlusion Culling

Identify scenes with rooms, corridors, dense city blocks, terrain with occluders, indoor/outdoor transitions, or large opaque structures. Recommend occlusion culling areas, occluder static flags, occludee static flags, portal-like scene partitioning, and validation cameras. Avoid recommending occlusion culling for open fields, sparse skies, tiny scenes, or mostly transparent geometry unless evidence supports it.

### CPU and Scripts

Look for script patterns that can create CPU or GC pressure: many `Update`/`LateUpdate` methods, `FindObjectOfType`, `GameObject.Find`, `GetComponent` in per-frame methods, LINQ in hot paths, frequent `Instantiate`/`Destroy`, `Resources.Load`, synchronous scene loads, logging in loops, and repeated allocation patterns. Recommend profiler validation before rewriting architecture.

### GC Allocation Audit

Audit managed allocation risks separately from general CPU cost. Look for `new` allocations in per-frame methods, LINQ in hot paths, string concatenation or interpolation in `Update`, repeated `WaitForSeconds` creation, `ToArray`/`ToList`, closure-heavy delegates, boxing-prone APIs, `Debug.Log` in frequent paths, and instantiate/destroy churn. Recommend Unity Profiler allocation recording or Memory Profiler confirmation before large rewrites.

### Memory and Loading

Review large textures, readable textures, audio clip settings, `Resources` folder usage, duplicate assets, Addressables usage, scene size, and build settings. Recommend Addressables or asset bundles for large optional content, async loading for scene transitions, texture/audio compression, and unloading unused assets only where a loading boundary exists.

### Build Size Audit

Audit likely build size contributors: large source assets, large textures/audio/video, `Resources`, `StreamingAssets`, included build scenes, Addressables group layout, shader variants, unused packages, duplicate assets, and platform import overrides. Separate raw project asset size from actual player build size when build reports are unavailable.

### Scene Architecture Audit

Review scene count, single-scene scale, additive scene opportunities, bootstrap/loading scenes, persistent manager objects, scene dependencies, loading boundaries, Resources usage, and async loading. Recommend scene partitioning only when it improves load time, memory residency, streaming, team workflow, or platform stability.

### Asset Import Settings Audit

Audit importer settings that commonly affect runtime cost: texture read/write, mipmaps, max size, platform override, normal map type, mesh read/write, mesh compression, optimize mesh, animation import compression, rig type, audio compression/load type, and video import settings. Mark safe auto-fix candidates separately from settings requiring art or QA review.

### Audio

Audit audio as its own section. Check compression format, load type, streaming, decompress-on-load usage, preload settings, clip size, background music versus short SFX, platform overrides, and `AudioSource` counts. Recommend Vorbis/ADPCM/PCM based on clip purpose, streaming for long music, compressed-in-memory for medium clips, and decompress-on-load only for small frequent SFX.

### Networking

If multiplayer packages or scripts are present, audit networking separately. Detect Mirror, Photon, Netcode for GameObjects, FishNet, or custom networking. Review RPC frequency, `NetworkTransform`, SyncVar/NetworkVariable usage, serialization size, tick rate, interest management, bandwidth, prediction/reconciliation, and authority model. Static analysis can flag patterns; require runtime packet/bandwidth profiling for final conclusions.

### Addressables Audit

If Addressables is installed or `Assets/AddressableAssetsData` exists, audit groups, labels, profiles, remote/local build paths, bundle packing mode, duplicate dependencies, large groups, update cadence, and load/unload lifecycle. Recommend running Addressables Analyze for duplicate bundle dependencies and checking bundle size output before changing group layout.

### Shader Audit

Review shader and Shader Graph assets for transparent queues, multi-pass shaders, GrabPass-like patterns, high keyword counts, local/global keyword usage, variant explosion risk, expensive fragment operations, tessellation, alpha clipping, decals, and SRP Batcher compatibility. Recommend variant stripping, keyword consolidation, pass reduction, opaque rendering where possible, and mobile-specific shader tiers.

### Terrain Audit

For large maps, audit terrain layers, splat map count, tree count, detail density, grass density, terrain pixel error, basemap distance, heightmap resolution, holes, terrain collider cost, vegetation rendering, and streaming/tiling strategy. Static scans can detect Terrain components and terrain assets; use Unity editor inspection for actual density and draw cost.

### URP/HDRP Analysis

If URP or HDRP is installed, include a pipeline-specific section. For URP, review renderer features, render scale, MSAA, SSAO, decals, camera stacking, opaque/depth textures, shadow cascades, shadow distance, additional lights, post-processing, and renderer data. For HDRP, review volumetrics, decals, SSR/SSAO, contact shadows, ray tracing, reflection probes, diffusion profiles, and quality levels. Tie recommendations to the target platform.

### Lighting and Shadows

Check for many realtime lights, shadow-casting lights, reflection probes, light probes, baked lighting settings, and pipeline choice. Recommend baked or mixed lighting for static scenes, shadow distance tuning, cascade tuning, probe placement, and disabling shadows on small or distant props where visual impact is low.

### Physics

Look for many Rigidbody, Collider, Joint, Cloth, and CharacterController components, MeshColliders on dynamic objects, missing collision matrix pruning, continuous collision on many bodies, and high fixed timestep cost. Recommend layer collision matrix cleanup, primitive colliders, fixed timestep validation, sleeping, and query batching.

### UI

Check Canvas count, GraphicRaycaster usage, dynamic text/images, layout groups, content size fitters, overdraw-heavy full-screen UI, and frequently changing UI mixed with static UI. Recommend splitting canvases by update frequency, disabling raycast targets, pooling UI lists, avoiding layout rebuild churn, and using sprite atlases.

### UI Overdraw Audit

Audit full-screen `Image` components, alpha-heavy panels, masks, nested scroll views, TextMeshPro atlas usage, layout rebuild sources, raycast target noise, and transparent overlay stacks. Use Frame Debugger, overdraw scene view, or device GPU profiling where available. Treat static scan findings as overdraw risk, not proof.

### Animation, Particles, and VFX

Look for many Animator, Animation, SkinnedMeshRenderer, ParticleSystem, TrailRenderer, LineRenderer, and VisualEffect components. Recommend culling modes, animator update mode review, skinned mesh bounds checks, particle max count limits, GPU instancing where supported, and LOD/culling for effects.

### Animation Import and Controller Audit

Audit animation import settings and runtime controller complexity: clip count, animation compression, keyframe density, rig type, humanoid retargeting cost, apply root motion, Animator culling mode, layer/state count, blend tree complexity, SpriteSkin/bone counts, and animated UI. Use editor data when available for controller internals.

### Build, Platform, and Pipeline Settings

Check render pipeline, quality levels, target platforms, scripting backend, managed stripping, code stripping, shader variant risk, Addressables/package usage, and compression settings. Tie recommendations to the user's target platform. If the platform is unknown, state assumptions and separate platform-specific advice.

### Platform Profiles

If target platforms are known, create platform-specific profiles for Android low/mid/high, iOS, WebGL, PC, VR/AR, or console. Include target FPS, resolution/render scale, texture formats, memory budget, shader tier, shadow/post-processing budget, loading constraints, and validation device list. If targets are unknown, provide conditional profiles and ask the user to choose.

### Auto-Fix Suggestions

Classify each recommendation as `auto-fix candidate`, `batch-edit candidate`, `manual art/code review`, or `requires profiling`. Good auto-fix candidates include disabling texture read/write where unused, adding max texture size review candidates, flagging audio load type candidates, and removing unused package candidates. Do not apply fixes unless the user explicitly asks.

## Reporting Standards

Use evidence-first language. Each finding should include:

- Asset or scene path
- Why it matters
- Recommended action
- Expected impact: high, medium, or low
- Confidence: high, medium, or low
- Effort: low, medium, or high
- Priority score: P0, P1, P2, or P3
- Fix type: auto-fix candidate, batch-edit candidate, manual review, or requires profiling
- Validation step after applying the change

Separate "confirmed findings" from "worth checking in Unity Editor" when static analysis cannot prove a performance issue.

Priority scoring:

- P0: high impact, high confidence, low/medium effort, or severe platform risk.
- P1: high/medium impact with good evidence.
- P2: useful cleanup or optimization needing more validation.
- P3: optional, situational, or low-confidence improvement.

## Resources

- `scripts/unity_static_scan.py`: static scanner for Unity project settings, texture meta files, materials, prefabs, scenes, and mesh-like asset hints.
- `references/report-template.md`: report structure and scoring language.
