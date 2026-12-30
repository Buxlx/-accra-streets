# Native Unreal preview

This is a native Unreal Engine 5.8 C++ playable greybox. It is separate from the browser prototype and generates an Accra-inspired coastal street block using Unreal actors and engine meshes.

## First launch on Windows

1. Download the complete branch ZIP and extract it to a normal writable folder. Do not launch from inside the ZIP.
2. Confirm Unreal Engine **5.8** is installed, plus Visual Studio 2022 with the **Game development with C++** workload and a Windows 10/11 SDK. Unreal must be able to compile a C++ Editor target.
3. Double-click `Tools/unreal/launch_native_preview_windows.bat`.
4. The launcher compiles the Editor target, opens Unreal Editor, creates and saves the playable map first, then attempts to import the optional high-detail player FBX presets.
5. When Unreal Editor opens, open `/Game/Accra/Maps/L_AccraCoastalPreview` if it is not already selected and press **Play**.

The launcher now stays attached to the editor process and writes a diagnostic log to `Saved/Logs/AccraStreetsNativePreview.log`. If the editor exits or the setup script fails, inspect that log; the command window also reports the build or launch error instead of silently closing.

If Unreal is installed somewhere other than `C:\\Program Files\\Epic Games\\UE_5.8`, set the Windows environment variable `ACCRA_UE_ROOT` to the UE 5.8 installation folder before launching.

## What is actually in the download

The repository contains the C++ game source, editor target, configuration, Blender source generators, browser preview, browser-ready GLB character assets, and four high-detail Unreal FBX character source files under `Content/Characters`. The tracked repository is approximately 141 MB before ZIP compression; most of that size is real character geometry and texture data, not empty placeholder files.

Unreal-generated `.uasset`, `.umap`, `Binaries`, `Intermediate`, and Visual Studio solution files are intentionally not committed. They are machine- and engine-generated outputs. The first-run script creates `L_AccraCoastalPreview.umap` locally. It now saves the map and PlayerStart **before** importing the optional FBX files, so a bad or missing avatar import cannot prevent the native greybox map from being created. The C++ character has a procedural fallback body.

When an internet connection is available, the setup also downloads the official 35-animation KinemIQ CC0 pack, verifies its SHA-256, imports the source mannequin and animations, and uses Unreal's IK Rig/IK Retargeter to transfer them to the Streetwear skeleton. It registers idle, walk, jog, sprint and jump phases only after all 35 retargeted sequences are saved and checked. This download is free; the source pack is cached under `Saved/AccraStreets/AnimationSources` rather than copied into the public repository. If the download or retarget step fails, the earlier Ara3D locomotion import remains the fallback and map creation continues.

## Included in the native preview

- Third-person C++ player pawn, spring-arm camera, sprint stamina and movement.
- Four staged high-detail player presets: Streetwear, Campus, Workshop and Football. Press 1–4 to switch when their FBX assets import successfully.
- A wide coastal street, sidewalks, road markings, storefront blocks and shop signs.
- Palm trees, parked vehicle blockouts, street poles and warm point lighting.
- Directional sunlight, skylight, coastal height fog and moving tropical rain.
- Native HUD with health/stamina bars, cash, XP, essence, ally count, courier objective and interaction prompts.
- Courier pickup and delivery loop, night-gated folklore encounters, strike/dodge/bind combat, following spirit allies and collectible essence.

## Current limitations

This is a native Unreal **greybox / vertical-slice foundation**, not a packaged executable or finished photorealistic city. The player source meshes are included, but Unreal must import them locally. Buildings, vehicles and folklore spirits are currently procedural blockouts. High-quality scanned environment and vehicle assets still need integration. The native build and editor playtest have not yet been independently verified on a Windows machine with Unreal Engine 5.8.

## Native preview controls

| Input | Action |
| --- | --- |
| W / A / S / D | Move |
| Mouse | Rotate camera |
| Space | Jump |
| Left Shift | Sprint (uses stamina) |
| V | Toggle first-person / third-person camera |
| Left Ctrl | Crouch |
| E | Talk to a local, accept/deliver courier parcel, interact |
| F | Strike a nearby spirit (also exits a vehicle when seated) |
| G | Bind a weakened spirit (below 30% health) |
| Q | Dodge with brief invulnerability |
| N | Toggle day/night |
| R | Toggle moving tropical rain |
| 1–4 | Switch Streetwear, Campus, Workshop and Football skeletal avatars |

## Android native preview (Galaxy A42 / Android 12)

The Unreal project now includes an Android ARM64 packaging target and touch input for the native C++ pawn. The intended first device profile is a landscape Android 12 phone such as the Galaxy A42.

### Required workstation setup

1. Install Unreal Engine **5.8** with Android support enabled in the Epic Games Launcher.
2. In Unreal's Android settings, install the engine-matched Android SDK, NDK and JDK using the Turnkey setup flow. Do not substitute a random system NDK; Unreal 5.8 expects its supported toolchain.
3. Install Visual Studio 2022 with the C++ game-development workload and Windows SDK.
4. Extract the project ZIP to a writable Windows folder and run `Tools/unreal/build_android_preview_windows.bat`.
5. The script first runs Unreal Turnkey to verify the matching Android SDK, NDK and JDK. It stops with a specific setup message if they are missing. It then builds the editor target and runs the map/avatar import script, before cooking and packaging the Android ARM64 Development build into `Build/Android`.
6. Copy the resulting APK to the phone and install it. Android may ask you to allow installation from the file manager used to open it.

### Native phone controls

- Built-in Unreal virtual joysticks: left stick moves; right stick rotates the camera.
- Nine native HUD pads at the upper-right edge: **E** interact, **F** strike, **G** bind, **Q** dodge, **JUMP**, **SPRINT**, **N** day/night, **R** rain, and **V** camera mode.
- The action pads are scaled for phone screens and trigger on a short tap, so dragging the camera does not activate them. The jump and sprint pads remain held until release.
- Landscape orientation is selected for the game viewport.

### Important build status

The Android target, touch handlers and packaging script are committed as source. An APK has **not** yet been produced or tested on a physical Android device in this environment. Packaging still requires the matching Unreal 5.8 Android SDK/NDK/JDK installed on the Windows build machine. The Galaxy A42 is the target device, not a claim of measured frame rate or verified compatibility.
