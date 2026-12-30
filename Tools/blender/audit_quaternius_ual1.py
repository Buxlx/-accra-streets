"""Audit Quaternius Universal Animation Library 1 Standard Unreal FBX (CC0).

The archive is downloaded to a temporary CI folder. No source asset is committed.
"""
import bpy
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = Path(os.environ.get("UAL1_DIR", "/tmp/ual1/extracted"))
HERO_FBX = ROOT / "Content" / "Characters" / "Accra_Player_Streetwear_High.fbx"
OUT_DIR = ROOT / "Exports" / "Experimental" / "QuaterniusUAL1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

fbx_candidates = [
    path for path in PACK_DIR.rglob("AL_Standard.fbx")
    if "unreal" in str(path.parent).lower()
]
if len(fbx_candidates) != 1:
    raise RuntimeError(
        "Expected exactly one official UAL1 Unreal Engine AL_Standard.fbx, found "
        + repr([str(path) for path in fbx_candidates])
    )
source_fbx = fbx_candidates[0]
license_candidates = list(PACK_DIR.rglob("License.txt")) + list(PACK_DIR.rglob("LICENSE.txt"))
if not license_candidates:
    raise RuntimeError("UAL1 archive is missing its CC0 License.txt")
license_text = license_candidates[0].read_text(encoding="utf-8", errors="replace")
if "CC0 1.0" not in license_text and "CC0" not in license_text:
    raise RuntimeError("UAL1 archive license does not identify CC0")


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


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


SOURCE_CHAINS = [
    ("Spine", "spine_01", "spine_03"),
    ("Neck", "neck_01", "Head"),
    ("LeftArm", "clavicle_l", "hand_l"),
    ("RightArm", "clavicle_r", "hand_r"),
    ("LeftLeg", "thigh_l", "ball_l"),
    ("RightLeg", "thigh_r", "ball_r"),
    ("LeftThumb", "thumb_01_l", "thumb_04_leaf_l"),
    ("RightThumb", "thumb_01_r", "thumb_04_leaf_r"),
    ("LeftIndex", "index_01_l", "index_04_leaf_l"),
    ("RightIndex", "index_01_r", "index_04_leaf_r"),
    ("LeftMiddle", "middle_01_l", "middle_04_leaf_l"),
    ("RightMiddle", "middle_01_r", "middle_04_leaf_r"),
    ("LeftRing", "ring_01_l", "ring_04_leaf_l"),
    ("RightRing", "ring_01_r", "ring_04_leaf_r"),
    ("LeftPinky", "pinky_01_l", "pinky_04_leaf_l"),
    ("RightPinky", "pinky_01_r", "pinky_04_leaf_r"),
]
TARGET_CHAINS = [
    ("Spine", "Spine", "Spine2"),
    ("Neck", "Neck", "Head"),
    ("LeftArm", "LeftShoulder", "LeftHand"),
    ("RightArm", "RightShoulder", "RightHand"),
    ("LeftLeg", "LeftUpLeg", "LeftToeBase"),
    ("RightLeg", "RightUpLeg", "RightToeBase"),
    ("LeftThumb", "LeftHandThumb1", "LeftHandThumb4"),
    ("RightThumb", "RightHandThumb1", "RightHandThumb4"),
    ("LeftIndex", "LeftHandIndex1", "LeftHandIndex4"),
    ("RightIndex", "RightHandIndex1", "RightHandIndex4"),
    ("LeftMiddle", "LeftHandMiddle1", "LeftHandMiddle4"),
    ("RightMiddle", "RightHandMiddle1", "RightHandMiddle4"),
    ("LeftRing", "LeftHandRing1", "LeftHandRing4"),
    ("RightRing", "RightHandRing1", "RightHandRing4"),
    ("LeftPinky", "LeftHandPinky1", "LeftHandPinky4"),
    ("RightPinky", "RightHandPinky1", "RightHandPinky4"),
]


def action_info(action):
    curves = list(action.fcurves)
    points = [point.co.x for curve in curves for point in curve.keyframe_points]
    return {
        "name": action.name,
        "frame_start": min(points) if points else None,
        "frame_end": max(points) if points else None,
        "fcurve_count": len(curves),
        "key_count": sum(len(curve.keyframe_points) for curve in curves),
        "animated_channels": sorted({curve.data_path.split(".")[0] for curve in curves}),
        "has_root_bone_tracks": any("root" in curve.data_path.lower() for curve in curves),
    }


if not HERO_FBX.is_file():
    raise RuntimeError("Streetwear hero FBX is missing")
clear_scene()
bpy.ops.import_scene.fbx(
    filepath=str(HERO_FBX),
    use_anim=False,
    automatic_bone_orientation=False,
    ignore_leaf_bones=False,
)
target = rig_info()
if not target or target["bone_count"] < 30:
    raise RuntimeError("Could not load the hero target rig")

clear_scene()
bpy.ops.import_scene.fbx(
    filepath=str(source_fbx),
    use_anim=True,
    automatic_bone_orientation=False,
    ignore_leaf_bones=False,
)
source = rig_info()
actions = [action_info(action) for action in bpy.data.actions]
if not source or source["bone_count"] < 30:
    raise RuntimeError("UAL1 Unreal FBX does not contain a humanoid armature")
print("UAL1_IMPORTED_ACTION_COUNT", len(actions))
print("UAL1_IMPORTED_ACTION_NAMES", json.dumps([item["name"] for item in actions]))
if len(actions) < 40:
    raise RuntimeError(
        "UAL1 Standard Unreal FBX must expose at least 40 named actions; found "
        + str(len(actions))
    )
if any(item["key_count"] <= 0 for item in actions):
    raise RuntimeError("One or more UAL1 actions have no keyed motion")

source_names = set(source["bones"])
target_names = set(target["bones"])
missing_source_endpoints = [
    (name, start, end) for name, start, end in SOURCE_CHAINS
    if start not in source_names or end not in source_names
]
missing_target_endpoints = [
    (name, start, end) for name, start, end in TARGET_CHAINS
    if start not in target_names or end not in target_names
]
if missing_source_endpoints or missing_target_endpoints:
    raise RuntimeError(
        "IK Retargeter chain endpoint validation failed: source="
        + repr(missing_source_endpoints) + " target=" + repr(missing_target_endpoints)
    )

report = {
    "pack": "Quaternius Universal Animation Library 1 Standard",
    "source": "https://quaternius.itch.io/universal-animation-library",
    "license": "CC0 1.0 (verified from archive License.txt)",
    "source_fbx": str(source_fbx.relative_to(PACK_DIR)),
    "source_fbx_bytes": source_fbx.stat().st_size,
    "source_fbx_sha256": hashlib.sha256(source_fbx.read_bytes()).hexdigest(),
    "target_rig": target,
    "source_rig": source,
    "ik_retarget_chain_validation": {
        "source_chain_count": len(SOURCE_CHAINS),
        "target_chain_count": len(TARGET_CHAINS),
        "missing_source_endpoints": missing_source_endpoints,
        "missing_target_endpoints": missing_target_endpoints,
        "source_only_extra_bones": sorted(source_names - target_names),
        "target_only_extra_bones": sorted(target_names - source_names),
    },
    "clip_count": len(actions),
    "clips": actions,
    "summary": {
        "keyed_clips": sum(item["key_count"] > 0 for item in actions),
        "clips_with_root_tracks": sum(item["has_root_bone_tracks"] for item in actions),
        "total_fcurves": sum(item["fcurve_count"] for item in actions),
        "total_keys": sum(item["key_count"] for item in actions),
    },
}
out = OUT_DIR / "quaternius_ual1_audit.json"
out.write_text(json.dumps(report, indent=2), encoding="utf-8")
print("UAL1_AUDIT_SUMMARY", json.dumps(report["summary"], sort_keys=True))
print("UAL1_SOURCE_RIG_BONES", source["bone_count"])
print("UAL1_TARGET_RIG_BONES", target["bone_count"])
print("UAL1_SOURCE_BONE_NAMES", json.dumps(source["bones"]))
print("UAL1_TARGET_BONE_NAMES", json.dumps(target["bones"]))
for item in actions:
    print("UAL1_CLIP", item["name"], "keys=", item["key_count"], "curves=", item["fcurve_count"])
