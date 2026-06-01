# Unity Optimization Report Template

Use this structure for reports. Keep recommendations specific and backed by evidence.

```markdown
# Unity Optimization Report

Project: <path or name>
Date: <date>
Analysis mode: <Static only / Static + Unity MCP / Static + Unity MCP + Profiler>
Unity Editor status: <connected / unavailable / not used>
Evidence confidence note: <brief limitation summary>

## Executive Summary

| Area | Priority | Summary |
| --- | --- | --- |
| LOD | High/Medium/Low | ... |
| Texture Compression | High/Medium/Low | ... |
| Draw Calls | High/Medium/Low | ... |
| Unity MCP Live Scene | High/Medium/Low | ... |
| Unity MCP Rendering | High/Medium/Low | ... |
| Unity MCP Physics | High/Medium/Low | ... |
| Unity MCP UI | High/Medium/Low | ... |
| Unity MCP Profiler Snapshot | High/Medium/Low | ... |
| Mobile Optimization | High/Medium/Low | ... |
| GPU Analysis | High/Medium/Low | ... |
| Profiler Capture Checklist | High/Medium/Low | ... |
| 2D Optimization | High/Medium/Low | ... |
| Occlusion Culling | High/Medium/Low | ... |
| CPU/Scripts | High/Medium/Low | ... |
| GC Allocations | High/Medium/Low | ... |
| Memory/Loading | High/Medium/Low | ... |
| Build Size | High/Medium/Low | ... |
| Scene Architecture | High/Medium/Low | ... |
| Asset Import Settings | High/Medium/Low | ... |
| Audio | High/Medium/Low | ... |
| Networking | High/Medium/Low | ... |
| Addressables | High/Medium/Low | ... |
| Shader Audit | High/Medium/Low | ... |
| Terrain | High/Medium/Low | ... |
| URP/HDRP | High/Medium/Low | ... |
| Lighting/Shadows | High/Medium/Low | ... |
| Physics | High/Medium/Low | ... |
| UI | High/Medium/Low | ... |
| UI Overdraw | High/Medium/Low | ... |
| Animation/VFX | High/Medium/Low | ... |
| Animation Import/Controllers | High/Medium/Low | ... |
| Build/Platform | High/Medium/Low | ... |
| Platform Profiles | High/Medium/Low | ... |

## Priority Matrix

| Score | Finding | Impact | Confidence | Effort | Fix Type | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| P0/P1/P2/P3 | ... | ... | ... | ... | Auto-fix / Batch-edit / Manual / Profiling | Art/Code/Tech Art/Design |

## Evidence Collected

- Static scan: `<path>`
- Unity MCP editor data: <available/unavailable/not used>
- Profiler data: <available/unavailable/not used>
- Screenshot evidence: <paths or unavailable>
- Scenes reviewed: ...
- Active scene: ...
- Loaded scenes: ...
- Target platform / quality level: ...
- Render pipeline: ...

## Priority Findings

### 1. <Finding title>

- Area: <LOD / Texture / Draw Calls / Occlusion / Other>
- Evidence: `<asset-or-scene-path>`
- Evidence Source: <Static scan / MCP confirmed / Profiler confirmed / Needs device validation>
- Impact: <High/Medium/Low>
- Confidence: <High/Medium/Low>
- Effort: <Low/Medium/High>
- Priority Score: <P0/P1/P2/P3>
- Fix Type: <Auto-fix candidate / Batch-edit candidate / Manual review / Requires profiling>
- Recommendation: ...
- Validation: ...

## LOD Recommendations

| Asset/Scene | Reason | Recommendation | Impact | Confidence |
| --- | --- | --- | --- | --- |

## Texture Compression Recommendations

| Texture | Current evidence | Recommendation | Impact | Confidence |
| --- | --- | --- | --- | --- |

## Draw Call Reduction

| Source | Issue | Recommendation | Tradeoff | Confidence |
| --- | --- | --- | --- | --- |

## Unity MCP Live Scene Audit

| Metric | MCP Evidence | Risk / Interpretation | Recommendation |
| --- | --- | --- | --- |
| Loaded Scenes | ... | ... | ... |
| GameObjects / Components | ... | ... | ... |
| Renderers / Materials | ... | ... | ... |
| Colliders / Rigidbodies | ... | ... | ... |
| Canvas / UI Documents | ... | ... | ... |
| Lights / Probes | ... | ... | ... |

## Unity MCP Live Rendering Stats

| Metric | Value | Interpretation | Follow-up |
| --- | --- | --- | --- |
| Batches / Draw Calls | ... | ... | ... |
| SetPass Calls | ... | ... | ... |
| Triangles / Vertices | ... | ... | ... |
| Shadow Casters | ... | ... | ... |
| Render Pipeline / Quality | ... | ... | ... |

## Unity MCP Live Physics Audit

| Metric | Value | Risk | Recommendation |
| --- | --- | --- | --- |
| Physics Settings | ... | ... | ... |
| Collision Matrix | ... | ... | ... |
| Rigidbody / Rigidbody2D | ... | ... | ... |
| Collider / MeshCollider | ... | ... | ... |
| Joints / Queries | ... | ... | ... |

## Unity MCP Live UI Audit

| Source | Evidence | Risk | Recommendation |
| --- | --- | --- | --- |
| Canvas / GraphicRaycaster | ... | ... | ... |
| UI Toolkit | ... | ... | ... |
| Layout / Overlay Density | ... | ... | ... |
| Screenshot Context | ... | ... | ... |

## Unity MCP Profiler Snapshot

| Counter | Value | Interpretation | Confidence |
| --- | --- | --- | --- |
| CPU Frame Time | ... | ... | Snapshot / Benchmark |
| GPU Frame Time | ... | ... | Snapshot / Benchmark |
| Memory | ... | ... | Snapshot / Benchmark |
| Rendering Counters | ... | ... | Snapshot / Benchmark |
| Physics Counters | ... | ... | Snapshot / Benchmark |

## Screenshot Evidence

| Screenshot | Source | What It Supports | Limitation |
| --- | --- | --- | --- |
| `<path>` | Game view / Scene view / Camera | ... | ... |

## Mobile Optimization

| Topic | Evidence | Recommendation | Validation |
| --- | --- | --- | --- |
| Fill Rate / Overdraw | ... | ... | Device/GPU profiler overdraw view |
| Thermal / Battery | ... | ... | 15-30 minute target-device run |
| Target FPS | ... | ... | Stable frame pacing on target devices |

## GPU Analysis

| Cost Type | Evidence | Recommendation | Confidence |
| --- | --- | --- | --- |
| Vertex/Triangle Count | ... | ... | ... |
| Fragment Cost | ... | ... | ... |
| Shader Complexity | ... | ... | ... |

## Profiler Capture Checklist

| Capture | Required Context | Metrics | Purpose |
| --- | --- | --- | --- |
| CPU Timeline/Hierarchy | Scene, camera path, build type | Main thread, render thread, scripts, GC alloc | Confirm CPU bottlenecks |
| GPU Profiler/Frame Debugger | Device/GPU, graphics API, quality level | passes, batches, overdraw, shader cost | Confirm GPU bottlenecks |
| Memory Profiler | Before/after scene load | textures, meshes, audio, managed heap | Confirm memory residency |
| Physics/Physics2D | Fixed timestep and target scene | simulation time, contacts, queries | Confirm physics cost |
| Addressables/Event Viewer | Load/unload flow | bundle loads, duplicates, retained refs | Confirm loading lifecycle |

## 2D Optimization Audit

| Topic | Evidence | Recommendation | Validation |
| --- | --- | --- | --- |
| Sprite Atlas / Batching | ... | ... | Frame Debugger batches |
| Tilemap / Collider | ... | ... | Physics profiler and collider count |
| 2D Lighting / Overdraw | ... | ... | Scene view overdraw and device GPU profiler |
| 2D Physics | ... | ... | Physics2D profiler and fixed timestep |

## Occlusion Culling Opportunities

| Scene/Area | Why applicable | Recommendation | Validation |
| --- | --- | --- | --- |

## CPU and Script Hotspots

| Script/Pattern | Evidence | Recommendation | Impact | Confidence |
| --- | --- | --- | --- | --- |

## GC Allocation Audit

| Script/Pattern | Evidence | Allocation Risk | Recommendation | Validation |
| --- | --- | --- | --- | --- |

## Memory and Loading

| Source | Risk | Recommendation | Impact | Confidence |
| --- | --- | --- | --- | --- |

## Build Size Audit

| Source | Evidence | Size Risk | Recommendation | Fix Type |
| --- | --- | --- | --- | --- |

## Scene Architecture Audit

| Scene/System | Evidence | Risk | Recommendation | Validation |
| --- | --- | --- | --- | --- |

## Asset Import Settings Audit

| Asset | Import Evidence | Runtime/Build Risk | Recommendation | Fix Type |
| --- | --- | --- | --- | --- |

## Audio

| Clip/Source | Compression Format | Load Type | Streaming | Recommendation |
| --- | --- | --- | --- | --- |

## Networking

| Framework/Source | Evidence | Risk | Recommendation | Validation |
| --- | --- | --- | --- | --- |

## Addressables Audit

| Group/Source | Evidence | Risk | Recommendation |
| --- | --- | --- | --- |

## Shader Audit

| Shader/Material | Evidence | Risk | Recommendation |
| --- | --- | --- | --- |

## Terrain Audit

| Terrain/Scene | Evidence | Risk | Recommendation |
| --- | --- | --- | --- |

## URP/HDRP Analysis

| Pipeline Setting | Evidence | Recommendation | Validation |
| --- | --- | --- | --- |

## Lighting and Shadows

| Scene/Source | Risk | Recommendation | Validation |
| --- | --- | --- | --- |

## Physics

| Scene/Prefab | Evidence | Recommendation | Confidence |
| --- | --- | --- | --- |

## UI

| Canvas/UI Source | Risk | Recommendation | Confidence |
| --- | --- | --- | --- |

## UI Overdraw Audit

| UI Source | Evidence | Overdraw/Rebuild Risk | Recommendation | Validation |
| --- | --- | --- | --- | --- |

## Animation, Particles, and VFX

| Source | Risk | Recommendation | Confidence |
| --- | --- | --- | --- |

## Animation Import and Controller Audit

| Asset/Controller | Evidence | Risk | Recommendation | Validation |
| --- | --- | --- | --- | --- |

## Build and Platform Settings

| Setting/Package | Observation | Recommendation |
| --- | --- | --- |

## Platform Profiles

| Platform/Profile | Target FPS | Budget Focus | Recommended Settings | Validation Device |
| --- | --- | --- | --- | --- |

## Auto-Fix Candidates

| Candidate | Evidence | Why Safe/Unsafe | Suggested Batch | Needs Approval |
| --- | --- | --- | --- | --- |

## Quick Wins

- ...

## Deeper Investigation

- Items that need profiler captures, Memory Profiler snapshots, Frame Debugger, RenderDoc, or target-device testing.

## Follow-up Measurements

- Capture baseline FPS, CPU frame time, GPU frame time, batches, SetPass calls, triangles, texture memory, GC allocations, total memory, physics time, UI layout rebuilds, load time, and build size before changes.
- Re-measure the same scene and camera path after each optimization batch.
```

Priority language:

- High: likely to improve frame time, memory, loading time, or build size materially.
- Medium: likely improvement but needs scene/profiler validation.
- Low: cleanup or situational improvement.

Confidence language:

- High: directly confirmed by project settings, import settings, Unity MCP data, or profiler stats.
- Medium: strongly indicated by asset metadata or scene structure.
- Low: plausible but needs editor inspection.

Priority score:

- P0: high impact, high confidence, low/medium effort, or severe platform risk.
- P1: high/medium impact with good evidence.
- P2: useful cleanup or optimization needing more validation.
- P3: optional, situational, or low-confidence improvement.
