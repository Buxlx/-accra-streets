"""Import the free KinemIQ CC0 animation pack and retarget it onto Accra Streets.

This is an Unreal Editor Python script for UE 5.8. It only switches the live
locomotion config after every retargeted clip has been created and verified
against the Streetwear skeleton. Any failure leaves the previous Ara3D
locomotion config untouched.
"""
import hashlib
import os
import shutil
import urllib.request
import zipfile

import unreal

KINEMIQ_URL = (
    "https://github.com/Kinemiq/free-game-animations/releases/download/v1.0/"
    "KinemIQ_Free_Animations_CC0_FBX.zip"
)
KINEMIQ_SHA256 = "4ecea37e2117a762c8d2be10c7e0f06d9c7c9005af0f9caa64c8ce5d424efb0e"
EXPECTED_CLIPS = 35
UAL2_URL = "https://github.com/Buxlx/-accra-streets/releases/download/ual2-cc0-fbx-v1/ual2-unreal-fbx.zip"
UAL2_SHA256 = "79c127db95b479b10a0127f0f7c480f46f4335be161c4b13728d60086290767f"
EXPECTED_UAL2_CLIPS = 43
EXPECTED_TOTAL_CLIPS = EXPECTED_CLIPS + EXPECTED_UAL2_CLIPS
SOURCE_DIR = "/Game/Accra/Animations/KinemIQ/Source"
UAL2_SOURCE_DIR = "/Game/Accra/Animations/QuaterniusUAL2/Source"
RETARGETED_DIR = "/Game/Accra/Animations/KinemIQ/Retargeted"
RIG_DIR = "/Game/Accra/Animations/KinemIQ/Rigs"
SOURCE_MESH_PATH = SOURCE_DIR + "/KinemIQ_Mannequin"
TARGET_MESH_PATH = "/Game/Accra/Characters/Accra_Player_Streetwear_High"
SOURCE_RIG_PATH = RIG_DIR + "/IKR_KinemIQ"
TARGET_RIG_PATH = RIG_DIR + "/IKR_AccraStreetwear"
RETARGETER_PATH = RIG_DIR + "/RTG_KinemIQ_To_Accra"
CONFIG_SECTION = "AccraStreets.Locomotion"


def _log(message):
    unreal.log("[Accra Streets][KinemIQ] " + str(message))


def _warn(message):
    unreal.log_warning("[Accra Streets][KinemIQ] " + str(message))


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download_and_extract(project_root):
    cache_dir = os.path.join(
        project_root, "Saved", "AccraStreets", "AnimationSources", "KinemIQ"
    )
    os.makedirs(cache_dir, exist_ok=True)
    archive = os.path.join(cache_dir, "KinemIQ_Free_Animations_CC0_FBX.zip")
    if not os.path.isfile(archive) or _sha256(archive) != KINEMIQ_SHA256:
        temporary = archive + ".download"
        request = urllib.request.Request(
            KINEMIQ_URL,
            headers={"User-Agent": "AccraStreets-UE5.8-AnimationImporter/1.0"},
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            with open(temporary, "wb") as destination:
                shutil.copyfileobj(response, destination)
        if _sha256(temporary) != KINEMIQ_SHA256:
            os.remove(temporary)
            raise RuntimeError("KinemIQ archive SHA-256 did not match the official CC0 release")
        os.replace(temporary, archive)

    extraction = os.path.join(cache_dir, "FBX")

    def scan_extracted_fbx():
        found_files = []
        found_mannequin = None
        if os.path.isdir(extraction):
            for directory, _, names in os.walk(extraction):
                for name in names:
                    if not name.lower().endswith(".fbx") or name.startswith("._"):
                        continue
                    full_path = os.path.join(directory, name)
                    if "mannequin" in name.lower():
                        found_mannequin = full_path
                    else:
                        found_files.append(full_path)
        found_files.sort()
        return found_mannequin, found_files

    mannequin, fbx_files = scan_extracted_fbx()
    if not mannequin or len(fbx_files) != EXPECTED_CLIPS:
        if os.path.isdir(extraction):
            shutil.rmtree(extraction)
        os.makedirs(extraction, exist_ok=True)
        with zipfile.ZipFile(archive, "r") as package:
            bad_member = package.testzip()
            if bad_member:
                raise RuntimeError("KinemIQ ZIP integrity check failed: " + bad_member)
            root = os.path.realpath(extraction) + os.sep
            for member in package.infolist():
                destination = os.path.realpath(os.path.join(extraction, member.filename))
                if not destination.startswith(root):
                    raise RuntimeError("Unsafe path in KinemIQ archive: " + member.filename)
            package.extractall(extraction)
        mannequin, fbx_files = scan_extracted_fbx()

    if not mannequin:
        raise RuntimeError("KinemIQ mannequin FBX was not found in the official archive")
    if len(fbx_files) != EXPECTED_CLIPS:
        raise RuntimeError(
            "Expected 35 KinemIQ animation FBXs, found " + str(len(fbx_files))
        )
    return mannequin, fbx_files



def _download_ual2_fbx(project_root):
    """Fetch the verified CC0 UAL2 FBX conversion, without storing it in source control."""
    cache_dir = os.path.join(
        project_root, "Saved", "AccraStreets", "AnimationSources", "QuaterniusUAL2"
    )
    os.makedirs(cache_dir, exist_ok=True)
    archive = os.path.join(cache_dir, "ual2-unreal-fbx.zip")
    if not os.path.isfile(archive) or _sha256(archive) != UAL2_SHA256:
        temporary = archive + ".download"
        request = urllib.request.Request(
            UAL2_URL,
            headers={"User-Agent": "AccraStreets-UE5.8-AnimationImporter/1.0"},
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            with open(temporary, "wb") as destination:
                shutil.copyfileobj(response, destination)
        if _sha256(temporary) != UAL2_SHA256:
            os.remove(temporary)
            raise RuntimeError("Quaternius UAL2 converted FBX pack SHA-256 mismatch")
        os.replace(temporary, archive)

    extraction = os.path.join(cache_dir, "FBX")
    def scan():
        found = []
        if os.path.isdir(extraction):
            for directory, _, names in os.walk(extraction):
                for name in names:
                    if name.lower().endswith(".fbx") and not name.startswith("._"):
                        found.append(os.path.join(directory, name))
        return sorted(found)

    files = scan()
    license_path = os.path.join(extraction, "License.txt")
    manifest_path = os.path.join(extraction, "manifest.json")
    if len(files) != EXPECTED_UAL2_CLIPS or not os.path.isfile(license_path) or not os.path.isfile(manifest_path):
        if os.path.isdir(extraction):
            shutil.rmtree(extraction)
        os.makedirs(extraction, exist_ok=True)
        with zipfile.ZipFile(archive, "r") as package:
            bad_member = package.testzip()
            if bad_member:
                raise RuntimeError("Quaternius UAL2 FBX ZIP integrity check failed: " + bad_member)
            root = os.path.realpath(extraction) + os.sep
            for member in package.infolist():
                destination = os.path.realpath(os.path.join(extraction, member.filename))
                if not destination.startswith(root):
                    raise RuntimeError("Unsafe path in UAL2 FBX archive: " + member.filename)
            package.extractall(extraction)
        files = scan()

    if len(files) != EXPECTED_UAL2_CLIPS:
        raise RuntimeError(
            "Expected 43 Quaternius UAL2 animation FBXs, found " + str(len(files))
        )
    with open(license_path, "r", encoding="utf-8", errors="replace") as license_file:
        if "CC0" not in license_file.read():
            raise RuntimeError("Quaternius UAL2 archive does not contain its CC0 license")
    return files


def _import_asset(source_path, destination_path, destination_name, import_options, asset_tools):
    if unreal.EditorAssetLibrary.does_asset_exist(destination_path):
        return unreal.load_asset(destination_path)

    task = unreal.AssetImportTask()
    task.filename = source_path
    task.destination_path = os.path.dirname(destination_path)
    task.destination_name = destination_name
    task.automated = True
    task.replace_existing = False
    task.save = True
    task.options = import_options
    asset_tools.import_asset_tasks([task])
    imported = unreal.load_asset(destination_path)
    if not imported:
        for object_path in getattr(task, "imported_object_paths", []):
            imported = unreal.load_asset(object_path)
            if imported:
                break
    return imported


def _import_source_mesh(mannequin_path, asset_tools):
    options = unreal.FbxImportUI()
    options.import_mesh = True
    options.import_as_skeletal = True
    options.import_animations = False
    options.import_materials = False
    options.import_textures = False
    options.create_physics_asset = False
    mesh = _import_asset(
        mannequin_path,
        SOURCE_MESH_PATH,
        "KinemIQ_Mannequin",
        options,
        asset_tools,
    )
    if not mesh or mesh.get_class().get_name() != "SkeletalMesh":
        raise RuntimeError("KinemIQ mannequin did not import as a SkeletalMesh")
    skeleton = mesh.get_editor_property("skeleton")
    if not skeleton:
        raise RuntimeError("KinemIQ mannequin has no source Skeleton")
    return mesh, skeleton


def _import_source_animations(animation_files, source_skeleton, asset_tools):
    options = unreal.FbxImportUI()
    options.import_mesh = False
    options.import_as_skeletal = True
    options.import_animations = True
    options.skeleton = source_skeleton
    options.import_materials = False
    options.import_textures = False

    for source_path in animation_files:
        name = os.path.splitext(os.path.basename(source_path))[0]
        destination = SOURCE_DIR + "/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(destination):
            continue
        imported = _import_asset(
            source_path, destination, name, options, asset_tools
        )
        if not imported:
            raise RuntimeError("Failed to import KinemIQ animation: " + name)

    sequences = []
    for object_path in unreal.EditorAssetLibrary.list_assets(
        SOURCE_DIR, recursive=True, include_folder=False
    ):
        asset = unreal.load_asset(object_path)
        if asset and asset.get_class().get_name() == "AnimSequence":
            sequences.append(object_path)
    if len(sequences) != EXPECTED_CLIPS:
        raise RuntimeError(
            "Expected 35 imported source AnimSequences, found " + str(len(sequences))
        )
    return sorted(sequences)



def _import_ual2_source_animations(animation_files, source_skeleton, asset_tools):
    options = unreal.FbxImportUI()
    options.import_mesh = False
    options.import_as_skeletal = True
    options.import_animations = True
    options.skeleton = source_skeleton
    options.import_materials = False
    options.import_textures = False

    for source_path in animation_files:
        original_name = os.path.splitext(os.path.basename(source_path))[0]
        name = "UAL2_" + original_name
        destination = UAL2_SOURCE_DIR + "/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(destination):
            continue
        imported = _import_asset(
            source_path, destination, name, options, asset_tools
        )
        if not imported:
            raise RuntimeError("Failed to import Quaternius UAL2 animation: " + original_name)

    sequences = []
    for object_path in unreal.EditorAssetLibrary.list_assets(
        UAL2_SOURCE_DIR, recursive=True, include_folder=False
    ):
        asset = unreal.load_asset(object_path)
        if asset and asset.get_class().get_name() == "AnimSequence":
            sequences.append(object_path)
    if len(sequences) != EXPECTED_UAL2_CLIPS:
        raise RuntimeError(
            "Expected 43 imported UAL2 source AnimSequences, found " + str(len(sequences))
        )
    return sorted(sequences)


def _create_ik_rig(package_path, asset_name, skeletal_mesh, source_side):
    object_path = package_path + "/" + asset_name
    rig = unreal.load_asset(object_path)
    if not rig:
        factory = unreal.IKRigDefinitionFactory()
        rig = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            asset_name=asset_name,
            package_path=package_path,
            asset_class=unreal.IKRigDefinition,
            factory=factory,
        )
    if not rig:
        raise RuntimeError("Could not create IK Rig asset: " + object_path)

    controller = unreal.IKRigController.get_controller(rig)
    if not controller.set_skeletal_mesh(skeletal_mesh):
        raise RuntimeError("IK Rig rejected skeletal mesh: " + skeletal_mesh.get_name())
    generated = False
    try:
        generated = bool(controller.apply_auto_generated_retarget_definition())
    except Exception as exc:
        _warn("Automatic IK chain generation unavailable for " + asset_name + ": " + str(exc))

    # Keep a deterministic shared chain vocabulary even when UE auto-detects
    # some of the humanoid chains; add only the missing manual chains.
    _add_manual_retarget_chains(controller, source_side)

    if not controller.get_retarget_root():
        controller.set_retarget_root("pelvis" if source_side else "Hips")

    unreal.EditorAssetLibrary.save_loaded_asset(rig)
    return rig


def _add_manual_retarget_chains(controller, source_side):
    if source_side:
        chains = [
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
        if not controller.set_retarget_root("pelvis"):
            raise RuntimeError("KinemIQ source skeleton is missing the pelvis retarget root")
    else:
        chains = [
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
        if not controller.set_retarget_root("Hips"):
            raise RuntimeError("Accra target skeleton is missing the Hips retarget root")

    try:
        existing = {
            chain.chain_name
            for chain in controller.get_retarget_chains()
        }
    except Exception:
        existing = set()

    for chain_name, start_bone, end_bone in chains:
        if chain_name not in existing:
            controller.add_retarget_chain(chain_name, "", "", "")
        if not controller.set_retarget_chain_start_bone(chain_name, start_bone):
            raise RuntimeError("Could not set " + chain_name + " start bone to " + start_bone)
        if not controller.set_retarget_chain_end_bone(chain_name, end_bone):
            raise RuntimeError("Could not set " + chain_name + " end bone to " + end_bone)


def _create_retargeter(asset_tools, source_rig, target_rig, source_mesh, target_mesh):
    retargeter = unreal.load_asset(RETARGETER_PATH)
    if not retargeter:
        retargeter = asset_tools.create_asset(
            asset_name="RTG_KinemIQ_To_Accra",
            package_path=RIG_DIR,
            asset_class=unreal.IKRetargeter,
            factory=unreal.IKRetargetFactory(),
        )
    if not retargeter:
        raise RuntimeError("Could not create KinemIQ-to-Accra IK Retargeter")

    controller = unreal.IKRetargeterController.get_controller(retargeter)
    controller.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, source_rig)
    controller.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, target_rig)
    controller.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, source_mesh)
    controller.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, target_mesh)
    controller.add_default_ops()
    controller.auto_map_chains(unreal.AutoMapChainType.EXACT, True)
    controller.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
    unreal.EditorAssetLibrary.save_loaded_asset(retargeter)
    return retargeter


def _retarget_all(source_paths, source_mesh, target_mesh, retargeter):
    asset_subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    source_assets = [
        asset_subsystem.find_asset_data(path)
        for path in source_paths
    ]
    source_assets = [asset for asset in source_assets if asset.is_valid()]
    if len(source_assets) != EXPECTED_TOTAL_CLIPS:
        raise RuntimeError(
            "Could not resolve all 78 source animation AssetData records; found "
            + str(len(source_assets))
        )

    inputs = unreal.IKRetargetBatchOperationInputs()
    inputs.set_editor_property("assets_to_retarget", source_assets)
    inputs.set_editor_property("source_mesh", source_mesh)
    inputs.set_editor_property("target_mesh", target_mesh)
    inputs.set_editor_property("ik_retarget_asset", retargeter)
    inputs.set_editor_property("target_path", RETARGETED_DIR)
    inputs.set_editor_property("suffix", "_Accra")
    inputs.set_editor_property("b_use_source_path", False)
    inputs.set_editor_property("b_include_referenced_assets", False)
    inputs.set_editor_property("b_overwrite_existing_files", True)

    results = unreal.IKRetargetBatchOperation.run_batch_retarget(inputs)
    if not results or len(results) != EXPECTED_TOTAL_CLIPS:
        raise RuntimeError(
            "IK batch retarget produced " + str(len(results) if results else 0)
            + " of 78 expected animation sequences"
        )

    sequences = {}
    for object_path in unreal.EditorAssetLibrary.list_assets(
        RETARGETED_DIR, recursive=True, include_folder=False
    ):
        asset = unreal.load_asset(object_path)
        if not asset or asset.get_class().get_name() != "AnimSequence":
            continue
        if asset.get_editor_property("skeleton") != target_mesh.get_editor_property("skeleton"):
            raise RuntimeError("Retargeted sequence uses the wrong target Skeleton: " + object_path)
        sequences[asset.get_name().lower()] = asset.get_path_name()

    if len(sequences) != EXPECTED_TOTAL_CLIPS:
        raise RuntimeError(
            "Retargeted folder must contain exactly 78 target AnimSequences; found "
            + str(len(sequences))
        )
    return sequences


def _write_locomotion_config(project_root, sequences):
    def find_sequence(fragment):
        matches = [
            path for name, path in sequences.items()
            if fragment in name
        ]
        if len(matches) != 1:
            raise RuntimeError(
                "Expected one retargeted sequence matching " + fragment
                + ", found " + str(len(matches))
            )
        return matches[0]

    chosen = {
        "IdleSequence": find_sequence("idle_relaxed"),
        "WalkSequence": find_sequence("walk_forwards"),
        "RunSequence": find_sequence("run_jog_forwards"),
        "SprintSequence": find_sequence("run_sprint"),
        "JumpTakeoffSequence": find_sequence("jump_take_off"),
        "JumpAirSequence": find_sequence("jump_in_the_air"),
        "JumpLandSequence": find_sequence("jump_landing"),
    }

    config_path = os.path.join(project_root, "Config", "DefaultGame.ini")
    existing = ""
    if os.path.isfile(config_path):
        with open(config_path, "r", encoding="utf-8") as config_file:
            existing = config_file.read()

    kept_lines = []
    skipping_section = False
    for line in existing.splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            skipping_section = stripped == "[" + CONFIG_SECTION + "]"
        if not skipping_section:
            kept_lines.append(line)

    kept_lines.extend(["", "[" + CONFIG_SECTION + "]"])
    kept_lines.extend(key + "=" + value for key, value in chosen.items())
    with open(config_path, "w", encoding="utf-8") as config_file:
        config_file.write("\n".join(kept_lines).rstrip() + "\n")
    return chosen


def import_and_retarget(project_root, target_skeleton=None):
    """Return True only after all 35 retargeted clips and config paths verify."""
    try:
        asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
        for folder in (SOURCE_DIR, UAL2_SOURCE_DIR, RETARGETED_DIR, RIG_DIR):
            unreal.EditorAssetLibrary.make_directory(folder)

        mannequin_fbx, animation_files = _download_and_extract(project_root)
        source_mesh, source_skeleton = _import_source_mesh(mannequin_fbx, asset_tools)
        source_paths = _import_source_animations(
            animation_files, source_skeleton, asset_tools
        )
        ual2_files = _download_ual2_fbx(project_root)
        ual2_paths = _import_ual2_source_animations(
            ual2_files, source_skeleton, asset_tools
        )
        # UAL2 uses the same 65-bone Quaternius/Manny source rig family.
        # Its optional head_leaf bone is absent, so the shared source skeleton
        # retains that extra bone at reference pose while importing the tracks.
        source_paths.extend(ual2_paths)

        target_mesh = unreal.load_asset(TARGET_MESH_PATH)
        if not target_mesh:
            raise RuntimeError("Streetwear target SkeletalMesh is missing")
        target_skeleton_asset = target_mesh.get_editor_property("skeleton")
        if target_skeleton and target_skeleton_asset != target_skeleton:
            raise RuntimeError("Streetwear target mesh and shared Skeleton do not match")

        source_rig = _create_ik_rig(
            RIG_DIR, "IKR_KinemIQ", source_mesh, True
        )
        target_rig = _create_ik_rig(
            RIG_DIR, "IKR_AccraStreetwear", target_mesh, False
        )
        retargeter = _create_retargeter(
            asset_tools, source_rig, target_rig, source_mesh, target_mesh
        )
        sequences = _retarget_all(
            source_paths, source_mesh, target_mesh, retargeter
        )
        # Persist every target sequence before changing the runtime config.
        for object_path in unreal.EditorAssetLibrary.list_assets(
            RETARGETED_DIR, recursive=True, include_folder=False
        ):
            asset = unreal.load_asset(object_path)
            if asset and asset.get_class().get_name() == "AnimSequence":
                if not unreal.EditorAssetLibrary.save_loaded_asset(asset):
                    raise RuntimeError("Could not save retargeted animation: " + object_path)
        chosen = _write_locomotion_config(project_root, sequences)
        _log("Verified, saved and registered 78 CC0 retargeted sequences (35 KinemIQ + 43 Quaternius UAL2).")
        _log("Runtime base locomotion uses KinemIQ; Quaternius UAL2 interaction, combat, parkour and idle clips are also imported: " + str(chosen))
        return True
    except Exception as exc:
        _warn("CC0 import/retarget pilot did not replace existing locomotion: " + str(exc))
        return False
