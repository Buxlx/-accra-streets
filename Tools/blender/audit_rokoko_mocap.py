"""Audit free Rokoko FBX motion against the current Accra Streets hero rig.

Run: blender --background --python-exit-code 1 --python Tools/blender/audit_rokoko_mocap.py
This is an inspection-only pilot: it never overwrites project source assets.
"""
import bpy
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROKOKO_DIR = Path(os.environ.get(
    "ROKOKO_DIR",
    str(ROOT / "Content" / "Animations" / "Rokoko" / "WalkRun")
))
HERO_FBX = ROOT / "Content" / "Characters" / "Accra_Player_Streetwear_High.fbx"
OUT_DIR = ROOT / "Exports" / "Experimental" / "Rokoko"
OUT_DIR.mkdir(parents=True, exist_ok=True)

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
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    active_action = (
        armature.animation_data.action.name
        if armature.animation_data and armature.animation_data.action else None
    )
    return {
        "name": armature.name,
        "bones": [bone.name for bone in armature.data.bones],
        "bone_count": len(armature.data.bones),
        "mesh_count": len(meshes),
        "mesh_objects": [{"name": obj.name, "vertices": len(obj.data.vertices)} for obj in meshes],
        "active_action": active_action,
    }

if not HERO_FBX.is_file():
    raise RuntimeError("Hero character FBX missing: " + str(HERO_FBX))
if not ROKOKO_DIR.is_dir():
    raise RuntimeError("Rokoko pilot directory missing: " + str(ROKOKO_DIR))

clear_scene()
import_fbx(HERO_FBX, use_anim=False)
target = rig_info()
if not target or target["bone_count"] < 30:
    raise RuntimeError("Could not read the current hero skeleton from FBX")
target_names = {normalized(name) for name in target["bones"]}

results = []
for path in sorted(ROKOKO_DIR.rglob("*.fbx")):
    if path.name.startswith("._"):
        continue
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
            "pose_bone_curve_count": sum("pose.bones" in curve.data_path for curve in curves),
            "key_count": sum(len(curve.keyframe_points) for curve in curves),
        })
    source_names = {normalized(name) for name in source["bones"]} if source else set()
    common = sorted(source_names & target_names)
    results.append({
        "file": path.name,
        "file_bytes": path.stat().st_size,
        "source_rig": source,
        "action_count": len(action_records),
        "armature_active_action": source["active_action"] if source else None,
        "pose_actions": [record["name"] for record in action_records if record["pose_bone_curve_count"] > 0],
        "actions": action_records,
        "common_normalized_bone_names": common,
        "common_bone_count": len(common),
        "target_bone_coverage": round(len(common) / max(1, len(target_names)), 4),
        "source_bone_coverage": round(len(common) / max(1, len(source_names)), 4),
        "has_keyed_motion": any(record["key_count"] > 0 for record in action_records),
        "high_overlap_retarget_candidate": len(common) >= 50 and len(action_records) == 1
            and any(record["key_count"] > 0 for record in action_records),
    })

report = {
    "pilot": "Rokoko free 16 walk/run mocap FBX",
    "source_url": "https://www.rokoko.com/resources/rokoko-mocap-16-free-walk-and-run-cycle-animations",
    "hero_fbx": str(HERO_FBX.relative_to(ROOT)),
    "target_rig": target,
    "clip_count": len(results),
    "clips": results,
    "summary": {
        "clips_with_keyed_motion": sum(item["has_keyed_motion"] for item in results),
        "clips_with_50_plus_common_bones": sum(item["common_bone_count"] >= 50 for item in results),
        "best_rig_overlap": max((item["target_bone_coverage"] for item in results), default=0),
        "high_overlap_retarget_candidates": sum(item["high_overlap_retarget_candidate"] for item in results),
    },
}
out_path = OUT_DIR / "rokoko_mocap_audit.json"
out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
print("ROKOKO_AUDIT_SUMMARY", json.dumps(report["summary"], sort_keys=True))
for item in results:
    print(
        "ROKOKO_CLIP",
        item["file"],
        "actions=", item["action_count"],
        "keyed=", item["has_keyed_motion"],
        "common_bones=", item["common_bone_count"],
        "target_coverage=", item["target_bone_coverage"],
        "high_overlap_candidate=", item["high_overlap_retarget_candidate"],
    )
if len(results) != 16:
    raise RuntimeError("Expected 16 Rokoko FBX clips, found " + str(len(results)))
if report["summary"]["clips_with_keyed_motion"] < 10:
    raise RuntimeError("Too few Rokoko FBX clips contain keyed motion")
