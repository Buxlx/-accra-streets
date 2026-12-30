"""Audit KinemIQ's 35 CC0 FBX animations against the live Accra Streets hero rig."""
import bpy
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = Path(os.environ.get("KINEMIQ_DIR", "/tmp/kinemiq/extracted"))
HERO_FBX = ROOT / "Content" / "Characters" / "Accra_Player_Streetwear_High.fbx"
OUT_DIR = ROOT / "Exports" / "Experimental" / "KinemIQ"
OUT_DIR.mkdir(parents=True, exist_ok=True)
EXPECTED_CLIPS = int(os.environ.get("KINEMIQ_EXPECTED_CLIPS", "35"))

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

def normalized(name):
    name = name.lower().replace("mixamorig:", "").replace("mixamorig", "")
    return re.sub(r"[^a-z0-9]", "", name)

def import_fbx(path, use_anim=True):
    bpy.ops.import_scene.fbx(
        filepath=str(path),
        use_anim=use_anim,
        automatic_bone_orientation=False,
        ignore_leaf_bones=False,
        force_connect_children=False,
    )

def rig_info():
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if not armatures:
        return None
    armature = max(armatures, key=lambda obj: len(obj.data.bones))
    return {
        "name": armature.name,
        "bones": [bone.name for bone in armature.data.bones],
        "bone_count": len(armature.data.bones),
    }

if not HERO_FBX.is_file():
    raise RuntimeError("Hero character FBX missing: " + str(HERO_FBX))
if not ASSET_DIR.is_dir():
    raise RuntimeError("KinemIQ asset directory missing: " + str(ASSET_DIR))

clear_scene()
import_fbx(HERO_FBX, use_anim=False)
target = rig_info()
if not target or target["bone_count"] < 30:
    raise RuntimeError("Could not read the current hero skeleton from FBX")
target_names = {normalized(name) for name in target["bones"]}

clip_files = [
    path for path in sorted(ASSET_DIR.rglob("*.fbx"))
    if not path.name.startswith("._")
    and "mannequin" not in path.stem.lower()
]
results = []
for path in clip_files:
    clear_scene()
    actions_before = set(bpy.data.actions)
    import_fbx(path, use_anim=True)
    source = rig_info()
    new_actions = [action for action in bpy.data.actions if action not in actions_before]
    action_records = []
    for action in new_actions:
        curves = list(action.fcurves)
        keyed_frames = [
            point.co.x
            for curve in curves
            for point in curve.keyframe_points
        ]
        action_records.append({
            "name": action.name,
            "frame_start": min(keyed_frames) if keyed_frames else None,
            "frame_end": max(keyed_frames) if keyed_frames else None,
            "fcurve_count": len(curves),
            "key_count": sum(len(curve.keyframe_points) for curve in curves),
        })
    source_names = {normalized(name) for name in source["bones"]} if source else set()
    common = sorted(source_names & target_names)
    results.append({
        "file": str(path.relative_to(ASSET_DIR)),
        "file_bytes": path.stat().st_size,
        "source_rig": source,
        "action_count": len(action_records),
        "actions": action_records,
        "common_normalized_bone_names": common,
        "common_bone_count": len(common),
        "target_bone_coverage": round(len(common) / max(1, len(target_names)), 4),
        "source_bone_coverage": round(len(common) / max(1, len(source_names)), 4),
        "has_keyed_motion": any(record["key_count"] > 0 for record in action_records),
    })

report = {
    "pilot": "KinemIQ 35 free CC0 humanoid game animations",
    "source_url": "https://github.com/Kinemiq/free-game-animations",
    "hero_fbx": str(HERO_FBX.relative_to(ROOT)),
    "target_rig": target,
    "clip_count": len(results),
    "clips": results,
    "summary": {
        "clips_with_keyed_motion": sum(item["has_keyed_motion"] for item in results),
        "clips_with_50_plus_common_bones": sum(item["common_bone_count"] >= 50 for item in results),
        "best_rig_overlap": max((item["target_bone_coverage"] for item in results), default=0),
        "mean_rig_overlap": round(
            sum(item["target_bone_coverage"] for item in results) / max(1, len(results)), 4
        ),
    },
}
out_path = OUT_DIR / "kinemiq_mocap_audit.json"
out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
print("KINEMIQ_AUDIT_SUMMARY", json.dumps(report["summary"], sort_keys=True))
print("TARGET_SKELETON_BONES", target["bone_count"])
for item in results:
    print(
        "KINEMIQ_CLIP",
        item["file"],
        "actions=", item["action_count"],
        "keyed=", item["has_keyed_motion"],
        "common_bones=", item["common_bone_count"],
        "target_coverage=", item["target_bone_coverage"],
    )
if len(results) != EXPECTED_CLIPS:
    raise RuntimeError(
        "Expected " + str(EXPECTED_CLIPS) + " KinemIQ clips, found " + str(len(results))
    )
if report["summary"]["clips_with_keyed_motion"] != EXPECTED_CLIPS:
    raise RuntimeError("One or more KinemIQ FBX files contain no keyed animation")
