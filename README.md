# Unity Performance Audit Skill

English | [한국어](#한국어)

A Codex skill for generating broad Unity optimization audit reports from project files, Unity Editor context, profiler evidence, and static scan hints.

This skill is designed for both **2D and 3D Unity projects**, with dedicated coverage for mobile, GPU, shaders, Addressables, networking, terrain, UI, audio, build size, GC allocations, platform profiles, and auto-fix candidates.

## What It Audits

- Mobile optimization: fill rate, overdraw, thermal risk, battery, target FPS
- GPU analysis: vertex count, triangle count, fragment cost, shader complexity
- 2D optimization: Sprite Atlas, Tilemap, 2D physics, Pixel Perfect Camera, URP 2D lights
- 3D optimization: LOD, occlusion culling, mesh/rendering cost, terrain
- Texture and audio import settings
- Draw calls, batching, instancing, SRP Batcher readiness
- Shader audit: transparent queues, multi-pass shaders, keyword/variant explosion
- Addressables audit: groups, bundle layout, duplicate dependency risk
- Networking audit: Mirror, Photon, Netcode for GameObjects, FishNet, RPC/sync patterns
- Build size audit: large assets, StreamingAssets, build scenes, shader count
- GC allocation audit: LINQ, per-frame allocations, `WaitForSeconds`, string allocation patterns
- Scene architecture: scene count, bootstrap/persistent manager candidates, loading boundaries
- UI overdraw and layout rebuild risks
- Animation import and Animator Controller complexity
- Platform profiles and P0-P3 priority scoring
- Auto-fix candidates that still require user approval before changes are applied

## Repository Structure

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   └── report-template.md
└── scripts/
    └── unity_static_scan.py
```

## Install

Copy this folder into your Codex skills directory:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\unity-performance-audit-skill"
```

If you want to keep the original skill invocation name, copy it as `unity-optimize` instead:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\unity-optimize"
```

Restart Codex or reload skills if needed.

## Usage

Ask Codex:

```text
Use $unity-optimize to analyze this Unity project and generate an optimization report.
```

Or provide an explicit project path:

```text
Use $unity-optimize to analyze C:\Path\To\MyUnityProject and generate a Unity performance audit report.
```

A Unity project root usually contains:

```text
Assets/
Packages/
ProjectSettings/
```

## Static Scanner

The bundled scanner can run without opening Unity:

```powershell
python scripts\unity_static_scan.py C:\Path\To\MyUnityProject --out C:\Path\To\MyUnityProject\unity-static-scan.json
```

The scanner produces JSON evidence for Codex to use in the final report. It can detect project structure, asset import hints, texture/audio settings, scripting patterns, Addressables, shaders, terrain, networking frameworks, 2D components, UI risks, animation/controller complexity, build-size candidates, platform hints, and auto-fix candidates.

## Important Limitations

This tool is an audit assistant, not a replacement for profiling on target hardware.

Static analysis can identify likely risks, but it cannot prove runtime bottlenecks such as thermal throttling, real fill-rate cost, shader GPU time, bandwidth usage, memory residency, or exact frame-time impact. For final decisions, validate findings with Unity Profiler, Frame Debugger, Memory Profiler, Addressables Analyze, RenderDoc, and target-device testing.

---

## 한국어

Unity 프로젝트 최적화 리포트를 생성하기 위한 Codex 스킬입니다. 프로젝트 파일, Unity Editor 정보, Profiler 증거, 정적 스캔 결과를 바탕으로 넓은 범위의 성능 감사 리포트를 작성하도록 설계되었습니다.

이 스킬은 **2D와 3D Unity 프로젝트 모두**를 대상으로 하며, 모바일, GPU, 셰이더, Addressables, 네트워킹, 터레인, UI, 오디오, 빌드 크기, GC 할당, 플랫폼별 프로필, 자동 수정 후보까지 다룹니다.

## 분석 범위

- 모바일 최적화: Fill Rate, Overdraw, Thermal, Battery, Target FPS
- GPU 분석: Vertex Count, Triangle Count, Fragment Cost, Shader Complexity
- 2D 최적화: Sprite Atlas, Tilemap, 2D Physics, Pixel Perfect Camera, URP 2D Light
- 3D 최적화: LOD, Occlusion Culling, Mesh/Rendering Cost, Terrain
- 텍스처 및 오디오 Import Settings
- Draw Call, Batching, Instancing, SRP Batcher 준비 상태
- Shader Audit: Transparent Queue, Multi Pass, Keyword/Variant Explosion
- Addressables Audit: Group, Bundle Layout, Duplicate Dependency Risk
- Networking Audit: Mirror, Photon, Netcode for GameObjects, FishNet, RPC/Sync 패턴
- Build Size Audit: 큰 에셋, StreamingAssets, 빌드 포함 씬, Shader Count
- GC Allocation Audit: LINQ, 프레임 단위 할당, `WaitForSeconds`, 문자열 할당 패턴
- Scene Architecture: 씬 수, Bootstrap/Persistent Manager 후보, 로딩 경계
- UI Overdraw 및 Layout Rebuild 위험
- Animation Import 및 Animator Controller 복잡도
- Platform Profile 및 P0-P3 우선순위 점수
- 사용자 승인 후 적용 가능한 Auto-Fix 후보

## 설치

이 폴더를 Codex skills 폴더로 복사합니다.

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\unity-performance-audit-skill"
```

기존 호출 이름인 `$unity-optimize`를 유지하고 싶다면 `unity-optimize` 이름으로 복사하세요.

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\unity-optimize"
```

필요하면 Codex를 재시작하거나 스킬을 다시 로드하세요.

## 사용법

Codex에게 이렇게 요청합니다.

```text
$unity-optimize 사용해서 이 Unity 프로젝트 최적화 리포트 만들어줘.
```

프로젝트 경로를 직접 줄 수도 있습니다.

```text
$unity-optimize 사용해서 C:\Path\To\MyUnityProject 분석하고 Unity 성능 감사 리포트 만들어줘.
```

Unity 프로젝트 루트는 보통 다음 폴더들을 포함합니다.

```text
Assets/
Packages/
ProjectSettings/
```

## 정적 스캐너

Unity를 열지 않고도 포함된 스캐너를 실행할 수 있습니다.

```powershell
python scripts\unity_static_scan.py C:\Path\To\MyUnityProject --out C:\Path\To\MyUnityProject\unity-static-scan.json
```

스캐너는 최종 리포트에 사용할 JSON 근거를 생성합니다. 프로젝트 구조, 에셋 Import 힌트, 텍스처/오디오 설정, 스크립트 패턴, Addressables, Shader, Terrain, Networking Framework, 2D 컴포넌트, UI 위험, Animation/Controller 복잡도, Build Size 후보, Platform 힌트, Auto-Fix 후보를 탐지할 수 있습니다.

## 한계

이 도구는 감사 리포트 보조 도구이며, 실제 타겟 기기 프로파일링을 대체하지 않습니다.

정적 분석은 가능성이 높은 위험을 찾을 수 있지만 Thermal Throttling, 실제 Fill Rate 비용, Shader GPU Time, Bandwidth, Memory Residency, 정확한 Frame Time 영향은 확정할 수 없습니다. 최종 판단은 Unity Profiler, Frame Debugger, Memory Profiler, Addressables Analyze, RenderDoc, 실제 타겟 기기 테스트로 검증해야 합니다.
