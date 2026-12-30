"""Convert Quaternius UAL2 Standard GLB actions into UE animation-only FBX files.

Input GLB and embedded CC0 licence are kept in the temporary source archive.
Each exported FBX contains the same 65-bone source rig plus exactly one action.
"""
import bpy
import hashlib
import json
import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = Path(os.environ.get("UAL2_DIR", "/tmp/ual2/extracted"))
OUT_DIR = Path(os.environ.get("UAL2_FBX_DIR", "/tmp/ual2/ue-fbx"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
ARCHIVE = Path(os.environ.get("UAL2_ARCHIVE", "/tmp/ual2/ual2.zip"))
EXPECTED_ARCHIVE_SHA256 = "ec0e40d6d78fe9aaad59e322f40865a8675c22f0745e291622e54520391a9217"
EXPECTED_ACTIONS = 43

glb_files = list(PACK_DIR.rglob("UAL2_Standard.glb"))
license_files = list(PACK_DIR.rglob("License.txt")) + list(PACK_DIR.rglob("LICENSE.txt"))
if len(glb_files) != 1 or not license_files:
    raise RuntimeError("UAL2 GLB or embedded CC0 license missing")
if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != EXPECTED_ARCHIVE_SHA256:
    raise RuntimeError("UAL2 source archive SHA-256 mismatch")
license_text = license_files[0].read_text(encoding="utf-8", errors="replace")
if "CC0" not in license_text:
    raise RuntimeError("UAL2 embedded license is not CC0")

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

clear_scene()
bpy.ops.import_scene.gltf(filepath=str(glb_files[0]))
armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
if not armatures:
    raise RuntimeError("UAL2 GLB did not import a skeletal armature")
armature = max(armatures, key=lambda obj: len(obj.data.bones))
if len(armature.data.bones) < 60:
    raise RuntimeError("UAL2 source rig has fewer than 60 bones")
actions = sorted(list(bpy.data.actions), key=lambda action: action.name)
if len(actions) != EXPECTED_ACTIONS:
    raise RuntimeError("Expected 43 UAL2 actions, found " + str(len(actions)))

# Keep only the rig selected. No mesh/material data is required in animation FBX.
bpy.ops.object.select_all(action="DESELECT")
armature.select_set(True)
bpy.context.view_layer.objects.active = armature
if not armature.animation_data:
    armature.animation_data_create()

records = []
for action in actions:
    armature.animation_data.action = action
    start = int(action.frame_range[0])
    end = int(action.frame_range[1])
    bpy.context.scene.frame_start = start
    bpy.context.scene.frame_end = max(start + 1, end)
    bpy.context.scene.frame_set(start)
    safe_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in action.name)
    output = OUT_DIR / (safe_name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=str(output),
        use_selection=True,
        object_types={"ARMATURE"},
        apply_unit_scale=True,
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=0.0,
        axis_forward="-Z",
        axis_up="Y",
        armature_nodetype="NULL",
        path_mode="AUTO",
    )
    if not output.is_file() or output.stat().st_size < 10000:
        raise RuntimeError("FBX export failed or is unexpectedly small: " + action.name)
    records.append({
        "name": action.name,
        "file": output.name,
        "bytes": output.stat().st_size,
        "fcurves": len(action.fcurves),
        "key_count": sum(len(curve.keyframe_points) for curve in action.fcurves),
        "frame_start": start,
        "frame_end": end,
    })

if len(records) != EXPECTED_ACTIONS:
    raise RuntimeError("Not all 43 UAL2 actions were exported")
# Copy the actual license file into the deliverable, unchanged.
shutil.copy2(license_files[0], OUT_DIR / "License.txt")
readme = """# Quaternius Universal Animation Library 2 — Unreal FBX conversion

Source: https://quaternius.itch.io/universal-animation-library-2
Original source archive: universal_animation_library_2standard.zip
Original archive SHA-256: """ + EXPECTED_ARCHIVE_SHA256 + """

The source archive's embedded License.txt is included unchanged. The publisher
marks the library CC0 1.0. This conversion contains animation-only FBX files,
one named action per FBX, on the original 65-bone humanoid source rig.
Import the FBX files against the KinemIQ/Quaternius source skeleton in Unreal,
then retarget with the project's IK Retargeter. Keep CharacterMovement in charge
of world translation; choose the non-_RM variants for in-place gameplay where
both variants are present.
"""
(OUT_DIR / "README.md").write_text(readme, encoding="utf-8")
manifest = {
    "source": "Quaternius Universal Animation Library 2 Standard",
    "source_url": "https://quaternius.itch.io/universal-animation-library-2",
    "source_archive_sha256": EXPECTED_ARCHIVE_SHA256,
    "license": "CC0 1.0",
    "source_rig_bones": len(armature.data.bones),
    "actions": records,
}
(OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
zip_path = Path("/tmp/ual2/ual2-unreal-fbx.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as package:
    for path in sorted(OUT_DIR.iterdir()):
        package.write(path, arcname=path.name)
print("UAL2_FBX_CONVERSION", json.dumps({
    "actions": len(records),
    "rig_bones": len(armature.data.bones),
    "fbx_files": sum(1 for path in OUT_DIR.glob("*.fbx")),
    "archive_bytes": zip_path.stat().st_size,
    "archive_sha256": hashlib.sha256(zip_path.read_bytes()).hexdigest(),
}, sort_keys=True))
