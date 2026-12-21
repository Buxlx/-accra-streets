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
