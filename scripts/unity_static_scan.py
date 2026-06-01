#!/usr/bin/env python3
"""Static Unity project scanner for optimization report evidence."""

from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


TEXTURE_EXTS = {".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".psd", ".exr", ".hdr", ".bmp"}
SCRIPT_EXTS = {".cs"}
AUDIO_EXTS = {".wav", ".mp3", ".ogg", ".aiff", ".aif", ".mod", ".it", ".s3m", ".xm"}
VIDEO_EXTS = {".mp4", ".mov", ".webm", ".ogv", ".avi"}
MESH_EXTS = {".fbx", ".obj", ".blend", ".dae", ".3ds", ".max", ".ma", ".mb", ".gltf", ".glb"}
MATERIAL_EXTS = {".mat"}
SCENE_EXTS = {".unity"}
PREFAB_EXTS = {".prefab"}
TERRAIN_EXTS = {".terrainlayer"}
SPRITE_ATLAS_EXTS = {".spriteatlas", ".spriteatlasv2"}
ANIMATION_EXTS = {".anim", ".controller", ".overridecontroller", ".mask"}


def read_text(path: Path, limit: int = 2_000_000) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            return handle.read(limit)
    except OSError:
        return ""


def rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def parse_meta(meta_path: Path) -> dict[str, Any]:
    text = read_text(meta_path)
    info: dict[str, Any] = {}
    patterns = {
        "maxTextureSize": r"maxTextureSize:\s*(\d+)",
        "textureCompression": r"textureCompression:\s*(\d+)",
        "compressionQuality": r"compressionQuality:\s*(\d+)",
        "mipmapEnabled": r"mipmapEnabled:\s*(\d+)",
        "isReadable": r"isReadable:\s*(\d+)",
        "textureType": r"textureType:\s*(\d+)",
        "sRGBTexture": r"sRGBTexture:\s*(\d+)",
        "readable": r"readable:\s*(\d+)",
        "meshCompression": r"meshCompression:\s*(\d+)",
        "optimizeMesh": r"optimizeMesh:\s*(\d+)",
        "animationCompression": r"animationCompression:\s*(\d+)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            info[key] = int(match.group(1))
    platform_settings = re.findall(r"buildTarget:\s*([A-Za-z0-9_]+).*?maxTextureSize:\s*(\d+).*?textureCompression:\s*(\d+).*?format:\s*(-?\d+)", text, re.S)
    if platform_settings:
        info["platformSettings"] = [
            {
                "buildTarget": target,
                "maxTextureSize": int(max_size),
                "textureCompression": int(compression),
                "format": int(fmt),
            }
            for target, max_size, compression, fmt in platform_settings
        ]
    return info


def scan_textures(root: Path, assets: Path) -> list[dict[str, Any]]:
    results = []
    for path in assets.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXTURE_EXTS:
            continue
        stat = path.stat()
        meta = parse_meta(path.with_suffix(path.suffix + ".meta"))
        flags = []
        max_size = meta.get("maxTextureSize")
        if max_size and max_size >= 2048:
            flags.append("large_import_size")
        if stat.st_size >= 4 * 1024 * 1024:
            flags.append("large_source_file")
        if meta.get("isReadable") == 1:
            flags.append("readable_enabled")
        name = path.name.lower()
        if any(token in name for token in ["normal", "_n.", "_nrm", "norm"]) and meta.get("textureType") not in (1,):
            flags.append("possible_normal_map_not_marked")
        if "ui" not in rel(path, root).lower() and meta.get("mipmapEnabled") == 0:
            flags.append("mipmaps_disabled_world_texture")
        results.append(
            {
                "path": rel(path, root),
                "bytes": stat.st_size,
                "meta": meta,
                "flags": flags,
            }
        )
    return sorted(results, key=lambda item: (len(item["flags"]), item["bytes"]), reverse=True)


def scan_scripts(root: Path, assets: Path) -> dict[str, Any]:
    patterns = {
        "updateMethods": r"\b(void|async\s+void)\s+(Update|LateUpdate|FixedUpdate)\s*\(",
        "findObjectCalls": r"\b(FindObjectOfType|FindObjectsOfType|FindAnyObjectByType|FindFirstObjectByType)\s*<",
        "gameObjectFind": r"\bGameObject\.Find\s*\(",
        "getComponentCalls": r"\bGetComponent(?:InChildren|InParent)?\s*<",
        "resourcesLoad": r"\bResources\.(Load|LoadAll|UnloadUnusedAssets)\s*\(",
        "instantiateDestroy": r"\b(Instantiate|Destroy)\s*\(",
        "syncSceneLoad": r"\bSceneManager\.LoadScene\s*\(",
        "linqUsage": r"\busing\s+System\.Linq\b|\.(Where|Select|ToList|OrderBy|GroupBy)\s*\(",
        "debugLogging": r"\bDebug\.(Log|LogWarning|LogError)\s*\(",
        "coroutines": r"\bStartCoroutine\s*\(",
    }
    gc_patterns = {
        "newInCode": r"\bnew\s+[A-Z_a-z][A-Za-z0-9_<>,\s]*\(",
        "toListOrArray": r"\.(ToList|ToArray)\s*\(",
        "stringConcat": r"(\$\"|string\.Format\s*\(|StringBuilder|\.ToString\s*\()",
        "waitForSeconds": r"\bnew\s+WaitForSeconds\s*\(",
        "lambdaOrClosure": r"=>|\bdelegate\s*\(",
    }
    totals = Counter()
    gc_totals = Counter()
    files = []
    for path in assets.rglob("*.cs"):
        text = read_text(path)
        hits = {name: len(re.findall(pattern, text)) for name, pattern in patterns.items()}
        gc_hits = {name: len(re.findall(pattern, text)) for name, pattern in gc_patterns.items()}
        hits = {name: count for name, count in hits.items() if count}
        gc_hits = {name: count for name, count in gc_hits.items() if count}
        if hits or gc_hits:
            totals.update(hits)
            gc_totals.update(gc_hits)
            files.append({"path": rel(path, root), "hits": hits, "gcHits": gc_hits})
    return {"totals": totals.most_common(), "gcTotals": gc_totals.most_common(), "files": files[:200]}


def scan_audio(root: Path, assets: Path) -> list[dict[str, Any]]:
    results = []
    for path in assets.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in AUDIO_EXTS:
            continue
        stat = path.stat()
        meta_text = read_text(path.with_suffix(path.suffix + ".meta"))
        flags = []
        load_type = re.search(r"loadType:\s*(\d+)", meta_text)
        compression = re.search(r"compressionFormat:\s*(\d+)", meta_text)
        preload = re.search(r"preloadAudioData:\s*(\d+)", meta_text)
        if stat.st_size >= 2 * 1024 * 1024:
            flags.append("large_audio_source")
        if "loadType: 0" in meta_text and stat.st_size >= 1024 * 1024:
            flags.append("large_decompress_on_load_candidate")
        if "compressionFormat: 0" in meta_text:
            flags.append("possible_uncompressed_audio")
        results.append(
            {
                "path": rel(path, root),
                "bytes": stat.st_size,
                "meta": {
                    "loadType": int(load_type.group(1)) if load_type else None,
                    "compressionFormat": int(compression.group(1)) if compression else None,
                    "preloadAudioData": int(preload.group(1)) if preload else None,
                },
                "flags": flags,
            }
        )
    return sorted(results, key=lambda item: (len(item["flags"]), item["bytes"]), reverse=True)


def scan_shaders(root: Path, assets: Path) -> dict[str, Any]:
    shader_files = []
    totals = Counter()
    for path in assets.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".shader", ".shadergraph", ".compute"}:
            continue
        text = read_text(path)
        flags = []
        lower = text.lower()
        pass_count = len(re.findall(r"\bPass\b", text))
        keyword_count = len(re.findall(r"#pragma\s+(multi_compile|shader_feature|dynamic_branch)", text))
        if "queue" in lower and "transparent" in lower:
            flags.append("transparent_queue")
        if pass_count >= 2:
            flags.append("multi_pass")
        if keyword_count >= 5:
            flags.append("keyword_or_variant_risk")
        if "grabpass" in lower:
            flags.append("grabpass_like")
        if "tessell" in lower:
            flags.append("tessellation")
        totals.update(flags)
        shader_files.append(
            {
                "path": rel(path, root),
                "passCount": pass_count,
                "keywordPragmaCount": keyword_count,
                "flags": flags,
            }
        )
    return {"totals": totals.most_common(), "files": shader_files[:200]}


def scan_networking(root: Path, assets: Path, packages: dict[str, Any]) -> dict[str, Any]:
    package_keys = " ".join(packages.keys()).lower()
    frameworks = []
    package_markers = {
        "Mirror": ["mirror"],
        "Photon": ["photon", "pun", "fusion"],
        "Netcode for GameObjects": ["com.unity.netcode.gameobjects", "netcode"],
        "FishNet": ["fishnet"],
    }
    for framework, markers in package_markers.items():
        if any(marker in package_keys for marker in markers):
            frameworks.append(framework)

    patterns = {
        "mirrorRpc": r"\[(Command|ClientRpc|TargetRpc|Server|Client)\]",
        "mirrorSyncVar": r"\[SyncVar\]",
        "ngoRpc": r"\[(ServerRpc|ClientRpc)\]|\bNetworkVariable\s*<",
        "networkTransform": r"\b(NetworkTransform|ClientNetworkTransform)\b",
        "photonRpc": r"\[PunRPC\]|\bPhotonView\b|\bRaiseEvent\b",
        "fishnetRpc": r"\[(ObserversRpc|TargetRpc)\]|\bFishNet\.",
        "sendCalls": r"\b(Send|SendTo|Broadcast|RaiseEvent)\s*\(",
    }
    totals = Counter()
    files = []
    for path in assets.rglob("*.cs"):
        text = read_text(path)
        hits = {name: len(re.findall(pattern, text)) for name, pattern in patterns.items()}
        hits = {name: count for name, count in hits.items() if count}
        if hits:
            totals.update(hits)
            files.append({"path": rel(path, root), "hits": hits})
    if totals and not frameworks:
        frameworks.append("Custom or package-unresolved networking")
    return {"frameworks": frameworks, "totals": totals.most_common(), "files": files[:200]}


def scan_addressables(root: Path) -> dict[str, Any]:
    addr_root = root / "Assets" / "AddressableAssetsData"
    groups = []
    settings_files = []
    if addr_root.exists():
        for path in addr_root.rglob("*.asset"):
            text = read_text(path)
            rel_path = rel(path, root)
            if "m_GroupName:" in text or "BundledAssetGroupSchema" in text:
                group_name = re.search(r"m_GroupName:\s*(.+)", text)
                entries = len(re.findall(r"m_GUID:", text))
                groups.append(
                    {
                        "path": rel_path,
                        "name": group_name.group(1).strip() if group_name else None,
                        "entryGuidCount": entries,
                        "mentionsBundleMode": "BundleMode" in text or "m_BundleMode" in text,
                    }
                )
            else:
                settings_files.append(rel_path)
    return {
        "exists": addr_root.exists(),
        "groupCount": len(groups),
        "groups": groups[:200],
        "settingsFiles": settings_files[:100],
    }


def scan_terrain(root: Path, assets: Path, yaml: dict[str, Any]) -> dict[str, Any]:
    terrain_layers = []
    terrain_data = []
    for path in assets.rglob("*"):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in TERRAIN_EXTS:
            terrain_layers.append(rel(path, root))
        elif suffix == ".asset":
            text = read_text(path, 200_000)
            if "TerrainData" in text or "m_TerrainLayers" in text or "m_DetailPrototypes" in text:
                terrain_data.append(rel(path, root))
    components = dict(yaml.get("componentCounts", []))
    return {
        "terrainComponentCount": components.get("Terrain", 0),
        "terrainLayerCount": len(terrain_layers),
        "sampleTerrainLayers": terrain_layers[:100],
        "terrainDataAssetCount": len(terrain_data),
        "sampleTerrainDataAssets": terrain_data[:100],
    }


def scan_build_size(root: Path, assets: Path, asset_scan: dict[str, Any]) -> dict[str, Any]:
    large_assets = []
    totals_by_ext = Counter()
    streaming_assets = []
    for path in assets.rglob("*"):
        if not path.is_file() or path.suffix.lower() == ".meta":
            continue
        stat = path.stat()
        suffix = path.suffix.lower() or "<none>"
        totals_by_ext[suffix] += stat.st_size
        rel_path = rel(path, root)
        if stat.st_size >= 5 * 1024 * 1024 or suffix in VIDEO_EXTS:
            large_assets.append({"path": rel_path, "bytes": stat.st_size, "extension": suffix})
        if "/streamingassets/" in rel_path.lower():
            streaming_assets.append({"path": rel_path, "bytes": stat.st_size})

    editor_build_settings = root / "ProjectSettings" / "EditorBuildSettings.asset"
    build_text = read_text(editor_build_settings)
    build_scenes = re.findall(r"path:\s*(Assets/.*?\.unity)", build_text)
    return {
        "totalAssetBytesByExtension": totals_by_ext.most_common(30),
        "largeAssets": sorted(large_assets, key=lambda item: item["bytes"], reverse=True)[:200],
        "streamingAssets": sorted(streaming_assets, key=lambda item: item["bytes"], reverse=True)[:200],
        "buildScenes": build_scenes,
        "buildSceneCount": len(build_scenes),
        "resourcesAssetCount": asset_scan["resourcesAssetCount"],
        "shaderCount": asset_scan["shaderCount"],
    }


def scan_import_settings(root: Path, assets: Path) -> dict[str, Any]:
    texture_candidates = []
    mesh_candidates = []
    animation_candidates = []
    auto_fix_candidates = []
    for path in assets.rglob("*"):
        if not path.is_file() or path.suffix.lower() == ".meta":
            continue
        suffix = path.suffix.lower()
        meta_path = path.with_suffix(path.suffix + ".meta")
        meta = parse_meta(meta_path)
        rel_path = rel(path, root)
        if suffix in TEXTURE_EXTS:
            flags = []
            if meta.get("isReadable") == 1:
                flags.append("texture_read_write_enabled")
                auto_fix_candidates.append(
                    {
                        "path": rel_path,
                        "type": "texture_read_write_disable_candidate",
                        "reason": "Texture importer has isReadable enabled; safe only if scripts do not read pixels at runtime.",
                    }
                )
            if meta.get("maxTextureSize", 0) >= 4096:
                flags.append("very_large_max_texture_size")
            if meta.get("mipmapEnabled") == 0 and "ui" not in rel_path.lower():
                flags.append("world_texture_without_mipmaps")
            if flags:
                texture_candidates.append({"path": rel_path, "meta": meta, "flags": flags})
        elif suffix in MESH_EXTS:
            flags = []
            if meta.get("readable") == 1:
                flags.append("mesh_read_write_enabled")
                auto_fix_candidates.append(
                    {
                        "path": rel_path,
                        "type": "mesh_read_write_disable_candidate",
                        "reason": "Mesh importer appears readable; safe only if runtime mesh access is not used.",
                    }
                )
            if meta.get("meshCompression", 0) == 0:
                flags.append("mesh_compression_off")
            if meta.get("optimizeMesh") == 0:
                flags.append("optimize_mesh_off")
            if flags:
                mesh_candidates.append({"path": rel_path, "meta": meta, "flags": flags})
        elif suffix in ANIMATION_EXTS:
            flags = []
            if meta.get("animationCompression") == 0:
                flags.append("animation_compression_off")
            if flags:
                animation_candidates.append({"path": rel_path, "meta": meta, "flags": flags})
    return {
        "textures": texture_candidates[:200],
        "meshes": mesh_candidates[:200],
        "animations": animation_candidates[:200],
        "autoFixCandidates": auto_fix_candidates[:200],
    }


def scan_scene_architecture(root: Path, assets: Path, yaml: dict[str, Any], asset_scan: dict[str, Any]) -> dict[str, Any]:
    manager_patterns = ["manager", "singleton", "bootstrap", "persistent", "dontdestroy"]
    manager_scripts = []
    for path in assets.rglob("*.cs"):
        rel_path = rel(path, root)
        text = read_text(path)
        lower = (rel_path + "\n" + text).lower()
        if any(pattern in lower for pattern in manager_patterns) or "dontdestroyonload" in lower:
            manager_scripts.append(rel_path)
    scene_sizes = []
    for scene in asset_scan["scenes"]:
        path = root / scene
        if path.exists():
            scene_sizes.append({"path": scene, "bytes": path.stat().st_size})
    components = dict(yaml.get("componentCounts", []))
    return {
        "sceneCount": len(asset_scan["scenes"]),
        "scenes": sorted(scene_sizes, key=lambda item: item["bytes"], reverse=True)[:100],
        "managerScriptCandidates": manager_scripts[:100],
        "rendererCount": yaml.get("rendererCount", 0),
        "canvasCount": yaml.get("canvasCount", 0),
        "lightCount": components.get("Light", 0),
        "terrainCount": components.get("Terrain", 0),
    }


def scan_animation(root: Path, assets: Path, yaml: dict[str, Any]) -> dict[str, Any]:
    animation_assets = []
    controller_assets = []
    for path in assets.rglob("*"):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in {".anim", ".controller", ".overridecontroller"}:
            text = read_text(path)
            flags = []
            if suffix == ".controller":
                state_count = text.count("AnimatorState:")
                layer_count = text.count("AnimatorControllerLayer")
                if state_count >= 50:
                    flags.append("large_controller_state_count")
                if layer_count >= 5:
                    flags.append("many_animator_layers")
                controller_assets.append(
                    {
                        "path": rel(path, root),
                        "stateCount": state_count,
                        "layerCount": layer_count,
                        "flags": flags,
                    }
                )
            else:
                curve_count = text.count("curve:")
                if curve_count >= 100:
                    flags.append("high_curve_count")
                animation_assets.append({"path": rel(path, root), "curveCount": curve_count, "flags": flags})
    components = dict(yaml.get("componentCounts", []))
    return {
        "animatorCount": components.get("Animator", 0),
        "animationComponentCount": components.get("Animation", 0),
        "skinnedMeshRendererCount": components.get("SkinnedMeshRenderer", 0),
        "spriteSkinCount": components.get("SpriteSkin", 0),
        "animationAssets": animation_assets[:200],
        "controllerAssets": controller_assets[:200],
    }


def scan_ui_audit(yaml: dict[str, Any]) -> dict[str, Any]:
    components = dict(yaml.get("componentCounts", []))
    return {
        "canvasCount": components.get("Canvas", 0),
        "graphicRaycasterCount": components.get("GraphicRaycaster", 0),
        "maskCount": components.get("Mask", 0) + components.get("RectMask2D", 0),
        "layoutGroupCount": components.get("LayoutGroup", 0)
        + components.get("HorizontalLayoutGroup", 0)
        + components.get("VerticalLayoutGroup", 0)
        + components.get("GridLayoutGroup", 0),
        "contentSizeFitterCount": components.get("ContentSizeFitter", 0),
        "tmpTextCount": components.get("TextMeshProUGUI", 0),
        "imageCount": components.get("Image", 0),
    }


def build_platform_profiles(settings: dict[str, Any], pipeline: dict[str, Any], two_d: dict[str, Any]) -> list[dict[str, Any]]:
    packages = " ".join(settings.get("packages", {}).keys()).lower()
    profiles = []
    if any(token in packages for token in ["android", "mobile"]) or pipeline.get("mobilePackagesOrTargetsHint"):
        profiles.append({"name": "Android Low/Mid", "targetFps": "30 or stable 60", "focus": "fill rate, thermal, ASTC/ETC2, shader tiers"})
    if "ios" in packages or pipeline.get("mobilePackagesOrTargetsHint"):
        profiles.append({"name": "iOS", "targetFps": "60 where thermal allows", "focus": "ASTC, Metal GPU frame time, memory pressure"})
    if "webgl" in packages:
        profiles.append({"name": "WebGL", "targetFps": "30/60 by content", "focus": "build size, memory ceiling, texture compression, shader variants"})
    if two_d.get("has2DPackageHints"):
        profiles.append({"name": "2D Mobile", "targetFps": "60 preferred", "focus": "sprite overdraw, atlases, tilemap colliders, 2D lights"})
    profiles.append({"name": "PC Baseline", "targetFps": "60+", "focus": "GPU/CPU frame time, shader variants, loading, scalability"})
    return profiles


def scan_2d(root: Path, assets: Path, yaml: dict[str, Any], settings: dict[str, Any]) -> dict[str, Any]:
    sprite_atlases = []
    tile_assets = []
    pixel_perfect_scripts = []
    for path in assets.rglob("*"):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        rel_path = rel(path, root)
        if suffix in SPRITE_ATLAS_EXTS:
            sprite_atlases.append(rel_path)
        elif suffix in {".asset", ".tile", ".tileset"}:
            text = read_text(path, 200_000)
            if "Tilemap" in text or "TileBase" in text or "RuleTile" in text:
                tile_assets.append(rel_path)
        elif suffix == ".cs":
            text = read_text(path, 200_000)
            if "PixelPerfectCamera" in text:
                pixel_perfect_scripts.append(rel_path)

    components = dict(yaml.get("componentCounts", []))
    packages = settings.get("packages", {})
    package_keys = " ".join(packages.keys()).lower()
    has_2d_packages = any(
        token in package_keys
        for token in [
            "com.unity.2d",
            "2d.animation",
            "2d.pixel-perfect",
            "2d.sprite",
            "2d.tilemap",
            "2d.psdimporter",
        ]
    )
    return {
        "has2DPackageHints": has_2d_packages,
        "spriteAtlasCount": len(sprite_atlases),
        "sampleSpriteAtlases": sprite_atlases[:100],
        "tileAssetCount": len(tile_assets),
        "sampleTileAssets": tile_assets[:100],
        "pixelPerfectScriptReferences": pixel_perfect_scripts[:100],
        "spriteRendererCount": components.get("SpriteRenderer", 0),
        "sortingGroupCount": components.get("SortingGroup", 0),
        "tilemapCount": components.get("Tilemap", 0),
        "tilemapRendererCount": components.get("TilemapRenderer", 0),
        "tilemapCollider2DCount": components.get("TilemapCollider2D", 0),
        "compositeCollider2DCount": components.get("CompositeCollider2D", 0),
        "rigidbody2DCount": components.get("Rigidbody2D", 0),
        "collider2DCount": components.get("Collider2D", 0),
        "light2DCount": components.get("Light2D", 0),
        "shadowCaster2DCount": components.get("ShadowCaster2D", 0),
        "spriteSkinCount": components.get("SpriteSkin", 0),
    }


def scan_assets(root: Path, assets: Path) -> dict[str, Any]:
    counts = Counter()
    folders = defaultdict(Counter)
    mesh_assets = []
    material_assets = []
    shader_assets = []
    resources_assets = []
    scene_assets = []
    prefab_assets = []
    for path in assets.rglob("*"):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        counts[suffix or "<none>"] += 1
        parts = rel(path, assets).split("/")
        if parts:
            folders[parts[0]][suffix or "<none>"] += 1
        if suffix in MESH_EXTS:
            mesh_assets.append(rel(path, root))
        elif suffix in MATERIAL_EXTS:
            material_assets.append(rel(path, root))
        elif suffix in {".shader", ".shadergraph", ".compute"}:
            shader_assets.append(rel(path, root))
        elif suffix in SCENE_EXTS:
            scene_assets.append(rel(path, root))
        elif suffix in PREFAB_EXTS:
            prefab_assets.append(rel(path, root))
        if suffix != ".meta" and "/resources/" in rel(path, root).lower():
            resources_assets.append(rel(path, root))
    return {
        "extensionCounts": counts.most_common(),
        "topLevelFolderCounts": {name: counter.most_common() for name, counter in sorted(folders.items())},
        "meshAssets": mesh_assets[:500],
        "materialCount": len(material_assets),
        "sampleMaterials": material_assets[:100],
        "shaderCount": len(shader_assets),
        "sampleShaders": shader_assets[:100],
        "scenes": scene_assets,
        "prefabCount": len(prefab_assets),
        "samplePrefabs": prefab_assets[:100],
        "resourcesAssetCount": len(resources_assets),
        "sampleResourcesAssets": resources_assets[:100],
    }


def scan_yaml_references(root: Path, files: list[str]) -> dict[str, Any]:
    material_refs = Counter()
    mesh_refs = Counter()
    component_counts = Counter()
    static_flags = Counter()
    component_markers = {
        "Light": "Light:",
        "LODGroup": "LODGroup:",
        "MeshRenderer": "MeshRenderer:",
        "SkinnedMeshRenderer": "SkinnedMeshRenderer:",
        "Canvas": "Canvas:",
        "GraphicRaycaster": "GraphicRaycaster:",
        "Rigidbody": "Rigidbody:",
        "Rigidbody2D": "Rigidbody2D:",
        "Collider": "Collider:",
        "Collider2D": "Collider2D:",
        "MeshCollider": "MeshCollider:",
        "Joint": "Joint:",
        "Animator": "Animator:",
        "Animation": "Animation:",
        "ParticleSystem": "ParticleSystem:",
        "TrailRenderer": "TrailRenderer:",
        "LineRenderer": "LineRenderer:",
        "VisualEffect": "VisualEffect:",
        "AudioSource": "AudioSource:",
        "ReflectionProbe": "ReflectionProbe:",
        "LightProbeGroup": "LightProbeGroup:",
        "NavMeshAgent": "NavMeshAgent:",
        "Terrain": "Terrain:",
        "SpriteRenderer": "SpriteRenderer:",
        "SortingGroup": "SortingGroup:",
        "Tilemap": "Tilemap:",
        "TilemapRenderer": "TilemapRenderer:",
        "TilemapCollider2D": "TilemapCollider2D:",
        "CompositeCollider2D": "CompositeCollider2D:",
        "Light2D": "Light2D:",
        "ShadowCaster2D": "ShadowCaster2D:",
        "SpriteSkin": "SpriteSkin:",
        "Mask": "Mask:",
        "RectMask2D": "RectMask2D:",
        "LayoutGroup": "LayoutGroup:",
        "HorizontalLayoutGroup": "HorizontalLayoutGroup:",
        "VerticalLayoutGroup": "VerticalLayoutGroup:",
        "GridLayoutGroup": "GridLayoutGroup:",
        "ContentSizeFitter": "ContentSizeFitter:",
        "TextMeshProUGUI": "TextMeshProUGUI:",
        "Image": "Image:",
    }
    for rel_path in files:
        path = root / rel_path
        text = read_text(path)
        material_refs.update(re.findall(r"-\s*\{fileID:\s*\d+,\s*guid:\s*([a-f0-9]{32})", text))
        mesh_refs.update(re.findall(r"m_Mesh:\s*\{fileID:\s*\d+,\s*guid:\s*([a-f0-9]{32})", text))
        for name, marker in component_markers.items():
            component_counts[name] += text.count(marker)
        static_flags.update(re.findall(r"m_StaticEditorFlags:\s*(\d+)", text))
    renderer_count = component_counts["MeshRenderer"] + component_counts["SkinnedMeshRenderer"]
    return {
        "uniqueMaterialRefs": len(material_refs),
        "topMaterialRefs": material_refs.most_common(20),
        "uniqueMeshRefs": len(mesh_refs),
        "topMeshRefs": mesh_refs.most_common(20),
        "componentCounts": component_counts.most_common(),
        "lightComponentCount": component_counts["Light"],
        "lodGroupCount": component_counts["LODGroup"],
        "rendererCount": renderer_count,
        "canvasCount": component_counts["Canvas"],
        "staticFlagValues": static_flags.most_common(20),
    }


def detect_project_settings(root: Path) -> dict[str, Any]:
    settings: dict[str, Any] = {}
    quality = root / "ProjectSettings" / "QualitySettings.asset"
    graphics = root / "ProjectSettings" / "GraphicsSettings.asset"
    project = root / "ProjectSettings" / "ProjectSettings.asset"
    package_manifest = root / "Packages" / "manifest.json"
    if package_manifest.exists():
        try:
            settings["packages"] = json.loads(read_text(package_manifest)).get("dependencies", {})
        except json.JSONDecodeError:
            settings["packagesParseError"] = True
    for label, path in [("quality", quality), ("graphics", graphics), ("project", project)]:
        if path.exists():
            text = read_text(path)
            settings[label] = {
                "path": rel(path, root),
                "mentionsURP": "UniversalRenderPipeline" in text or "com.unity.render-pipelines.universal" in text,
                "mentionsHDRP": "HDRenderPipeline" in text or "com.unity.render-pipelines.high-definition" in text,
                "colorSpaceLinear": "m_ActiveColorSpace: 1" in text,
            }
    return settings


def analyze_pipeline_and_mobile(settings: dict[str, Any]) -> dict[str, Any]:
    packages = settings.get("packages", {})
    package_keys = set(packages.keys())
    pipeline = "Built-in"
    if "com.unity.render-pipelines.universal" in package_keys:
        pipeline = "URP"
    elif "com.unity.render-pipelines.high-definition" in package_keys:
        pipeline = "HDRP"
    project_text = ""
    project_info = settings.get("project")
    if isinstance(project_info, dict):
        project_text = read_text(Path(settings.get("projectRoot", "")) / project_info.get("path", ""))
    return {
        "renderPipeline": pipeline,
        "hasURP": pipeline == "URP",
        "hasHDRP": pipeline == "HDRP",
        "mobilePackagesOrTargetsHint": any(token in " ".join(package_keys).lower() for token in ["android", "ios", "mobile"]),
        "targetFrameRateMentioned": "targetFrameRate" in project_text,
    }


def build_findings(scan: dict[str, Any]) -> list[dict[str, str]]:
    findings = []
    flagged_textures = [item for item in scan["textures"] if item["flags"]]
    if flagged_textures:
        findings.append(
            {
                "area": "Texture Compression",
                "priority": "High" if len(flagged_textures) >= 10 else "Medium",
                "summary": f"{len(flagged_textures)} textures have compression/import flags worth reviewing.",
            }
        )
    mobile_texture_overrides = [
        item
        for item in scan["textures"]
        for setting in item.get("meta", {}).get("platformSettings", [])
        if setting.get("buildTarget") in {"Android", "iPhone", "iOS"}
    ]
    if mobile_texture_overrides or scan["pipeline"].get("mobilePackagesOrTargetsHint"):
        findings.append(
            {
                "area": "Mobile Optimization",
                "priority": "Medium",
                "summary": "Mobile platform hints were detected; include fill rate, overdraw, thermal, battery, and target FPS review.",
            }
        )
    yaml = scan["sceneAndPrefabYaml"]
    if yaml["rendererCount"] > 0 and yaml["lodGroupCount"] == 0:
        findings.append(
            {
                "area": "LOD",
                "priority": "Medium",
                "summary": "Renderers were found but no LODGroup components were detected in scanned scenes/prefabs.",
            }
        )
    two_d = scan["2d"]
    if (
        two_d["has2DPackageHints"]
        or two_d["spriteRendererCount"]
        or two_d["tilemapCount"]
        or two_d["spriteAtlasCount"]
        or two_d["rigidbody2DCount"]
        or two_d["light2DCount"]
    ):
        findings.append(
            {
                "area": "2D Optimization",
                "priority": "Medium",
                "summary": "2D packages, sprite renderers, tilemaps, atlases, 2D physics, or 2D lights were detected; include a dedicated 2D optimization audit.",
            }
        )
    if yaml["uniqueMaterialRefs"] > 100 or scan["assets"]["materialCount"] > 100:
        findings.append(
            {
                "area": "Draw Calls",
                "priority": "Medium",
                "summary": "Large material variety may increase SetPass calls and reduce batching.",
            }
        )
    script_totals = dict(scan["scripts"]["totals"])
    gc_totals = dict(scan["scripts"].get("gcTotals", []))
    if script_totals.get("updateMethods", 0) >= 20 or script_totals.get("findObjectCalls", 0) or script_totals.get("gameObjectFind", 0):
        findings.append(
            {
                "area": "CPU/Scripts",
                "priority": "Medium",
                "summary": "Script patterns indicate possible per-frame CPU or lookup overhead; confirm with Profiler before refactoring.",
            }
        )
    if gc_totals.get("newInCode", 0) >= 20 or gc_totals.get("toListOrArray", 0) or gc_totals.get("waitForSeconds", 0):
        findings.append(
            {
                "area": "GC Allocations",
                "priority": "Medium",
                "summary": "Managed allocation patterns were detected; inspect hot paths with Profiler allocation recording.",
            }
        )
    if scan["assets"]["resourcesAssetCount"] > 0:
        findings.append(
            {
                "area": "Memory/Loading",
                "priority": "Medium",
                "summary": f"{scan['assets']['resourcesAssetCount']} assets are under Resources folders; review load lifetime and build size impact.",
            }
        )
    if scan["buildSize"]["largeAssets"] or scan["buildSize"]["streamingAssets"]:
        findings.append(
            {
                "area": "Build Size",
                "priority": "Medium",
                "summary": "Large assets or StreamingAssets were detected; review build size, compression, and loading strategy.",
            }
        )
    if scan["sceneArchitecture"]["sceneCount"] <= 1 and (
        scan["sceneArchitecture"]["rendererCount"] >= 500
        or scan["sceneArchitecture"]["canvasCount"] >= 20
        or scan["sceneArchitecture"]["lightCount"] >= 20
    ):
        findings.append(
            {
                "area": "Scene Architecture",
                "priority": "Medium",
                "summary": "A large single-scene structure may benefit from loading boundary or additive scene review.",
            }
        )
    if (
        scan["importSettings"]["textures"]
        or scan["importSettings"]["meshes"]
        or scan["importSettings"]["animations"]
    ):
        findings.append(
            {
                "area": "Asset Import Settings",
                "priority": "Medium",
                "summary": "Importer settings contain runtime or build-size optimization candidates.",
            }
        )
    if scan["audio"] and any(item["flags"] for item in scan["audio"]):
        findings.append(
            {
                "area": "Audio",
                "priority": "Medium",
                "summary": "Audio assets have import or size flags worth checking for streaming/compression settings.",
            }
        )
    if scan["networking"]["frameworks"] or scan["networking"]["totals"]:
        findings.append(
            {
                "area": "Networking",
                "priority": "Medium",
                "summary": "Networking framework or RPC/sync patterns were detected; review bandwidth, tick rate, and sync frequency.",
            }
        )
    if scan["addressables"]["exists"]:
        findings.append(
            {
                "area": "Addressables",
                "priority": "Medium",
                "summary": f"Addressables data was detected with {scan['addressables']['groupCount']} possible group assets; run Addressables Analyze for duplicates and bundle layout.",
            }
        )
    if scan["shaders"]["totals"]:
        findings.append(
            {
                "area": "Shader Audit",
                "priority": "Medium",
                "summary": "Shader files include transparency, multi-pass, keyword, or variant risk markers.",
            }
        )
    components = dict(yaml.get("componentCounts", []))
    if components.get("Light", 0) >= 20 or components.get("ReflectionProbe", 0) >= 10:
        findings.append(
            {
                "area": "Lighting/Shadows",
                "priority": "Medium",
                "summary": "Many light/probe components were detected; review realtime shadows, baking, and probe density.",
            }
        )
    if components.get("Rigidbody", 0) + components.get("Rigidbody2D", 0) >= 50 or components.get("MeshCollider", 0) >= 10:
        findings.append(
            {
                "area": "Physics",
                "priority": "Medium",
                "summary": "Physics component counts suggest collision matrix, collider type, and fixed timestep review may be useful.",
            }
        )
    if components.get("Canvas", 0) >= 10 or components.get("GraphicRaycaster", 0) >= 10:
        findings.append(
            {
                "area": "UI",
                "priority": "Medium",
                "summary": "Multiple Canvas or GraphicRaycaster components may create UI rebuild or raycast overhead.",
            }
        )
    ui = scan["uiAudit"]
    if ui["imageCount"] >= 50 or ui["maskCount"] >= 10 or ui["layoutGroupCount"] >= 20 or ui["contentSizeFitterCount"] >= 10:
        findings.append(
            {
                "area": "UI Overdraw",
                "priority": "Medium",
                "summary": "UI image, mask, or layout component counts suggest overdraw or rebuild risk.",
            }
        )
    if components.get("Animator", 0) + components.get("ParticleSystem", 0) + components.get("VisualEffect", 0) >= 50:
        findings.append(
            {
                "area": "Animation/VFX",
                "priority": "Medium",
                "summary": "Animation and VFX component volume suggests culling, bounds, and max particle count review.",
            }
        )
    if (
        scan["animation"]["animatorCount"] >= 50
        or scan["animation"]["controllerAssets"]
        or scan["animation"]["animationAssets"]
        or scan["animation"]["spriteSkinCount"] >= 20
    ):
        findings.append(
            {
                "area": "Animation Import/Controllers",
                "priority": "Medium",
                "summary": "Animation assets, controllers, Animator, or SpriteSkin usage should be reviewed for compression, culling, and controller complexity.",
            }
        )
    if scan["terrain"]["terrainComponentCount"] or scan["terrain"]["terrainLayerCount"]:
        findings.append(
            {
                "area": "Terrain",
                "priority": "Medium",
                "summary": "Terrain assets or Terrain components were detected; review layer count, detail density, grass/tree rendering, and terrain LOD.",
            }
        )
    if scan["pipeline"]["hasURP"] or scan["pipeline"]["hasHDRP"]:
        findings.append(
            {
                "area": "URP/HDRP",
                "priority": "Medium",
                "summary": f"{scan['pipeline']['renderPipeline']} detected; include pipeline-specific render feature, shadow, decal, and post-processing review.",
            }
        )
    if scan["platformProfiles"]:
        findings.append(
            {
                "area": "Platform Profiles",
                "priority": "Low",
                "summary": "Platform-specific optimization profiles were generated for target-budget planning.",
            }
        )
    if scan["autoFixCandidates"]:
        findings.append(
            {
                "area": "Auto-Fix Candidates",
                "priority": "Medium",
                "summary": f"{len(scan['autoFixCandidates'])} potential batch-edit candidates were detected; require user approval before applying.",
            }
        )
    scene_names = " ".join(scan["assets"]["scenes"]).lower()
    if any(token in scene_names for token in ["indoor", "room", "city", "building", "dungeon", "corridor"]):
        findings.append(
            {
                "area": "Occlusion Culling",
                "priority": "Medium",
                "summary": "Scene names suggest enclosed or dense spaces that may benefit from occlusion culling validation.",
            }
        )
    return findings


def scan_project(root: Path) -> dict[str, Any]:
    assets = root / "Assets"
    if not assets.exists():
        raise SystemExit(f"Not a Unity project root: missing Assets/ under {root}")
    asset_scan = scan_assets(root, assets)
    yaml_files = asset_scan["scenes"] + asset_scan["samplePrefabs"]
    settings = detect_project_settings(root)
    settings["projectRoot"] = root.as_posix()
    yaml_scan = scan_yaml_references(root, yaml_files)
    scan = {
        "projectRoot": root.as_posix(),
        "settings": settings,
        "assets": asset_scan,
        "textures": scan_textures(root, assets),
        "audio": scan_audio(root, assets),
        "scripts": scan_scripts(root, assets),
        "buildSize": scan_build_size(root, assets, asset_scan),
        "networking": scan_networking(root, assets, settings.get("packages", {})),
        "addressables": scan_addressables(root),
        "shaders": scan_shaders(root, assets),
        "sceneAndPrefabYaml": yaml_scan,
    }
    scan["importSettings"] = scan_import_settings(root, assets)
    scan["sceneArchitecture"] = scan_scene_architecture(root, assets, yaml_scan, asset_scan)
    scan["animation"] = scan_animation(root, assets, yaml_scan)
    scan["uiAudit"] = scan_ui_audit(yaml_scan)
    scan["terrain"] = scan_terrain(root, assets, yaml_scan)
    scan["2d"] = scan_2d(root, assets, yaml_scan, settings)
    scan["pipeline"] = analyze_pipeline_and_mobile(settings)
    scan["platformProfiles"] = build_platform_profiles(settings, scan["pipeline"], scan["2d"])
    scan["autoFixCandidates"] = scan["importSettings"]["autoFixCandidates"]
    scan["findings"] = build_findings(scan)
    return scan


def main() -> int:
    parser = argparse.ArgumentParser(description="Static Unity optimization scanner")
    parser.add_argument("project_root", help="Unity project root containing Assets/")
    parser.add_argument("--out", help="Write JSON output to this path")
    args = parser.parse_args()

    root = Path(args.project_root).expanduser().resolve()
    scan = scan_project(root)
    output = json.dumps(scan, indent=2, ensure_ascii=False)
    if args.out:
        out = Path(args.out).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(output + os.linesep, encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
