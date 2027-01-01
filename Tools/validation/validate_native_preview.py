#!/usr/bin/env python3
"""Static integrity checks for the native Unreal preview (not a C++ compile)."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]

def read(path):
    target = ROOT / path
    if not target.is_file():
        raise AssertionError(f"Missing required native preview file: {path}")
    return target.read_text(encoding="utf-8")

project = json.loads(read("AccraStreets.uproject"))
assert project.get("EngineAssociation") == "5.8", "Native preview requires Unreal 5.8"
assert any(p.get("Name") == "PythonScriptPlugin" and p.get("Enabled") for p in project.get("Plugins", [])), "PythonScriptPlugin must be enabled"
assert any(p.get("Name") == "IKRig" and p.get("Enabled") for p in project.get("Plugins", [])), "IKRig must be enabled for humanoid retargeting"

game_mode_h = read("Source/AccraStreets/AccraStreetsGameMode.h")
game_mode_cpp = read("Source/AccraStreets/AccraStreetsGameMode.cpp")
world_h = read("Source/AccraStreets/AccraStreetsPreviewWorld.h")
world_cpp = read("Source/AccraStreets/AccraStreetsPreviewWorld.cpp")
character_h = read("Source/AccraStreets/AccraStreetsCharacter.h")
character_cpp = read("Source/AccraStreets/AccraStreetsCharacter.cpp")
map_script = read("Tools/unreal/create_native_preview_map.py")
asset_workflow = read(".github/workflows/generate-coastal-assets.yml")
player_asset_workflow = read(".github/workflows/tidemark-mpfb-pilot.yml")
launcher = read("Tools/unreal/launch_native_preview_windows.bat")
config = read("Config/DefaultEngine.ini")
input_config = read("Config/DefaultInput.ini")
android_profile = read("Config/DefaultDeviceProfiles.ini")
android_launcher = read("Tools/unreal/build_android_preview_windows.bat")
docs = read("Docs/NATIVE_UNREAL_PREVIEW.md")
spirit_h = read("Source/AccraStreets/AccraFolkloreCreature.h")
spirit_cpp = read("Source/AccraStreets/AccraFolkloreCreature.cpp")
essence_h = read("Source/AccraStreets/AccraSpiritEssence.h")
essence_cpp = read("Source/AccraStreets/AccraSpiritEssence.cpp")

assert "BeginPlay() override" in game_mode_h
assert "SpawnActor<AAccraStreetsPreviewWorld>" in game_mode_cpp, "GameMode must spawn the native world"
for feature in ("BuildStreet", "BuildLighting", "AddBuilding", "AddPalm", "AddStreetLight", "AddVehicle"):
    assert feature in world_h and feature in world_cpp, f"Missing native world feature: {feature}"
for feature in ("PreviewTorso", "PreviewHead", "PreviewLeftArm", "PreviewRightArm", "PreviewLeftLeg", "PreviewRightLeg"):
    assert feature in character_h and feature in character_cpp, f"Missing visible native player part: {feature}"
assert "PlayerStart" in map_script and "save_current_level" in map_script, "Map script must create and save a playable map"
assert "destroy_actor(" not in map_script, "Map bootstrap must never delete existing level actors"
assert 'actor.get_actor_label() == "Accra Streets - Player Spawn"' in map_script, "Map bootstrap must reuse its existing PlayerStart"
assert map_script.count("architecture_source =") == 1, "Residential architecture import/placement block must not be duplicated"
assert "-X theirs" not in asset_workflow and "-X theirs" not in player_asset_workflow, "Generated asset publishing must not silently prefer generated files during conflicts"
assert 'git rebase --abort' in asset_workflow and "Refusing to overwrite project work." in asset_workflow, "Generated district asset conflicts must fail safely"
assert 'git rebase --abort' in player_asset_workflow and "refusing to overwrite them" in player_asset_workflow, "Generated player asset conflicts must fail safely"
assert "/Game/Accra/Maps/L_AccraCoastalPreview" in config
assert "Build.bat" in launcher and "UnrealEditor.exe" in launcher
assert "not a packaged executable" in docs
avatar_setup = read("Tools/unreal/create_native_preview_map.py")
npc_h = read("Source/AccraStreets/AccraStreetNpcCharacter.h")
npc_cpp = read("Source/AccraStreets/AccraStreetNpcCharacter.cpp")
routine_cpp = read("Source/AccraStreets/AccraNpcRoutineComponent.cpp")
locomotion_cpp = read("Source/AccraStreets/AccraLocomotionAnimationComponent.cpp")
locomotion_h = read("Source/AccraStreets/AccraLocomotionAnimationComponent.h")
assert "FbxImportUI" in avatar_setup and "AssetImportTask" in avatar_setup, "Native setup must import the staged skeletal avatars"
assert "animation_options.import_mesh = False" in avatar_setup and "animation_options.import_animations = True" in avatar_setup and "AccraStreets.Locomotion" in avatar_setup, "Native setup must import and register locomotion takes"
kinemiq_import = read("Tools/unreal/import_kinemiq_animations.py")
assert "KinemIQ_Free_Animations_CC0_FBX.zip" in kinemiq_import and "KINEMIQ_SHA256" in kinemiq_import, "Native setup must fetch and hash-verify the official free CC0 animation pack"
assert "IKRetargetBatchOperation.run_batch_retarget" in kinemiq_import and "apply_auto_generated_retarget_definition" in kinemiq_import and "add_retarget_chain" in kinemiq_import, "KinemIQ clips must be retargeted with UE IK Rig, including a manual-chain fallback"
assert "set_retarget_chain_start_bone" in kinemiq_import and "set_retarget_chain_end_bone" in kinemiq_import, "Manual IK chains must pin exact source/target bone endpoints"
assert "len(sequences) != EXPECTED_CLIPS" in kinemiq_import and all(key in kinemiq_import for key in ("SprintSequence", "JumpTakeoffSequence", "JumpAirSequence", "JumpLandSequence")), "KinemIQ must verify the exact full clip set before registering locomotion and jump tiers"
assert "UAL2_SHA256" in kinemiq_import and "EXPECTED_UAL2_CLIPS = 43" in kinemiq_import and "EXPECTED_TOTAL_CLIPS = EXPECTED_CLIPS + EXPECTED_UAL2_CLIPS" in kinemiq_import, "Native setup must pin and verify the 43-clip Quaternius UAL2 CC0 conversion"
assert "_download_ual2_fbx(project_root)" in kinemiq_import and "_import_ual2_source_animations" in kinemiq_import, "Native setup must download and import the verified UAL2 FBX pack"
assert "len(sequences) != EXPECTED_TOTAL_CLIPS" in kinemiq_import and "of 78 expected animation sequences" in kinemiq_import, "Native setup must verify all 78 KinemIQ plus UAL2 retargeted clips before changing live locomotion config"
assert "import_kinemiq_animations.import_and_retarget(ROOT, shared_skeleton)" in avatar_setup, "Native setup must pilot the free CC0 pack after the Ara3D fallback is imported"
assert "PlayAnimation(Sequence, bLooping)" in locomotion_cpp and "GetVelocity().Size2D()" in locomotion_cpp and "HasUsableAnimations" in locomotion_h and "PlaySequence(Mesh, DesiredSequence, true, DesiredState)" in locomotion_cpp, "Native locomotion component must switch idle/walk/run sequences using movement speed"
assert "SprintSequence" in locomotion_h and "SprintSequence" in locomotion_cpp and "Speed >= 720.0f" in locomotion_cpp, "Native locomotion component must use a distinct sprint animation tier"
assert all(key in locomotion_cpp for key in ("JumpTakeoffSequence", "JumpAirSequence", "JumpLandSequence", "IsFalling()", "PlaySequence(Mesh")), "Native locomotion component must play takeoff, air and landing states"
assert "LocomotionAnimation" in character_cpp and "LocomotionAnimation" in npc_cpp, "Player and NPC must use the shared native locomotion component"
assert "shared_skeleton" in avatar_setup, "Native avatar presets must share a skeleton for consistent rig compatibility"
for preset in ("Streetwear_High", "Campus_High", "Workshop_High", "Football_High"):
    assert preset in avatar_setup and preset in character_cpp, f"Missing imported native avatar preset: {preset}"
assert "SetCourierDropoff" in npc_h and "DeliverCourierParcel" in npc_cpp, "Native courier NPC must support parcel delivery"
assert "OnWorldMinuteChanged.AddUniqueDynamic" in npc_cpp and "SetWorldMinuteOfDay" in npc_cpp and "HandleWorldMinuteChanged" in npc_h, "NPC daily routines must receive authoritative world-clock updates"
assert "OnRoutineChanged.AddUniqueDynamic" in npc_cpp and "MoveToScheduledZone" in npc_cpp and "MoveToLocation" in npc_cpp, "NPC schedule changes must trigger real AI navigation"
assert "ProjectPointToNavigation" in npc_cpp and "TryMoveToScheduledZone" in npc_cpp and "SetTimer" in npc_cpp, "NPC navigation must project targets and retry while NavMesh/AI possession initializes"
assert "SetScheduleSeed(static_cast<int32>(GetUniqueID()))" in npc_cpp and "void UAccraNpcRoutineComponent::SetScheduleSeed" in routine_cpp, "NPCs need distinct schedule offsets"
assert all(zone in npc_cpp for zone in ("Home", "Market", "Workshop", "CoastalCafe")), "NPC daily schedule is missing a destination waypoint"
assert "NavMeshBoundsVolume" in map_script and "Accra Streets - NPC Navigation Bounds" in map_script, "Native map must include reusable NPC navigation bounds"
assert "RuntimeGeneration=Dynamic" in config, "Runtime-spawned preview geometry requires dynamic navigation generation"
assert "AcceptCourierParcel" in npc_cpp and "DeliverCourierParcel" in character_cpp, "Native courier progression is not connected"
for feature in ("AttackNearestSpirit", "BindNearestSpirit", "DodgeSpiritAttack", "CollectSpiritEssence", "ToggleDistrictLighting"):
    assert feature in character_h and f"AAccraStreetsCharacter::{feature}" in character_cpp, f"Missing native player feature: {feature}"
for feature in ("SetNightActive", "ReceiveSpiritStrike", "TryBind", "CompanionAttackCooldown"):
    assert feature in spirit_h and feature in spirit_cpp, f"Missing native spirit behaviour: {feature}"
assert "SpawnActor<AAccraSpiritEssence>" in spirit_cpp, "Defeated spirits must release collectible essence"
assert "OnComponentBeginOverlap.AddDynamic" in essence_cpp and "CollectSpiritEssence" in essence_cpp, "Essence must be collectible by player overlap"
assert "ToggleDayNight" in world_h and "StreetGlows.Add" in world_cpp, "Native day/night lighting must switch street lamps"
assert "BuildRain" in world_h and "ToggleRain" in world_h and "UpdateInstanceTransform" in world_cpp, "Native tropical rain must use moving pooled instances"
assert "bMobilePlatform" in world_cpp and "if (!bMobilePlatform)" in world_cpp and "LampMaterial" in world_cpp, "Android streetlights must use static warm lamp geometry instead of movable point lights"
hud_h = read("Source/AccraStreets/AccraStreetsHUD.h")
hud_cpp = read("Source/AccraStreets/AccraStreetsHUD.cpp")
game_mode_cpp = read("Source/AccraStreets/AccraStreetsGameMode.cpp")
assert "DrawHUD" in hud_h and all(item in hud_cpp for item in ("HEALTH", "STAMINA", "COURIER JOB", "ESSENCE")), "Native HUD is missing gameplay status panels"
assert "HUDClass = AAccraStreetsHUD::StaticClass()" in game_mode_cpp, "GameMode must activate the native HUD"
assert "ToggleDistrictRain" in character_h and "EKeys::R" in character_cpp, "Native R key must toggle tropical rain"

assert "[/Script/AndroidRuntimeSettings.AndroidRuntimeSettings]" in config, "Android packaging target settings are missing"
for setting in ("PackageName=com.accra.streets", "bBuildForArm64=True", "Orientation=Landscape"):
    assert setting in config, f"Missing Android build setting: {setting}"
assert "DefaultVirtualJoysticks" in input_config and "bAlwaysShowTouchInterface=True" in input_config, "Android movement/look sticks must be enabled"
assert "[Android DeviceProfile]" in android_profile and "r.MobileContentScaleFactor=0.85" in android_profile and "r.Shadow.Virtual.Enable=0" in android_profile, "Mid-range Android rendering profile is missing"
for feature in ("BindTouch(IE_Pressed", "BindTouch(IE_Released", "HandleTouchPressed", "HandleTouchReleased"):
    assert feature in character_cpp, f"Missing native touch input: {feature}"
touch_release = character_cpp[character_cpp.find("HandleTouchReleased"):]
for action in ("TryInteract()", "AttackNearestSpirit()", "BindNearestSpirit()", "DodgeSpiritAttack()", "HandleJumpPressed()", "HandleJumpReleased()", "StartSprint()", "StopSprint()", "ToggleDistrictLighting()", "ToggleDistrictRain()", "ToggleCameraMode()"):
    assert action in touch_release, f"Missing mobile touch action: {action}"
for label in ("E  INTERACT", "F  STRIKE", "G  BIND", "Q  DODGE", "SPACE  JUMP", "SHIFT  SPRINT", "N  NIGHT", "R  RAIN", "V  CAMERA"):
    assert label in hud_cpp, f"Missing Android HUD action pad: {label}"
assert "Turnkey -command=VerifySdk -platform=Android" in android_launcher, "Android packaging launcher must preflight the Android toolchain"
assert "BuildCookRun" in android_launcher and "-platform=Android" in android_launcher and "-archivedirectory=" in android_launcher, "Android packaging launcher is incomplete"
assert "Galaxy A42" in docs and "Android native preview" in docs and "Nine native HUD pads" in docs, "Android device setup documentation is missing"

assert "SpawnSpirit" in world_cpp, "Native preview must populate the district with folklore creatures"
weather_h = read("Source/AccraStreets/AccraWeatherDirectorComponent.h")
weather_cpp = read("Source/AccraStreets/AccraWeatherDirectorComponent.cpp")
assert "FAccraClimateState" in weather_h and "GetClimateState() const" in weather_h, "Native weather director must expose a Blueprint-readable climate state"
for climate_field in ("RelativeHumidity", "WindIntensity", "CloudCoverage", "FogDensity", "PrecipitationIntensity", "ClimateMonth"):
    assert climate_field in weather_h and climate_field in weather_cpp, f"Native climate state is missing {climate_field}"
for weather_case in ("CoastalMist", "DustHaze", "Rain", "Thunderstorm"):
    assert weather_case in weather_cpp, f"Native climate state is missing weather response {weather_case}"
print("PASS: native Unreal preview project, runtime world, player, folklore combat, spirit binding, essence pickups, day/night, Android touch controls and packaging launcher are wired.")
print("NOTE: this is static integrity validation; Unreal Engine compilation and in-editor playtest are still required.")
