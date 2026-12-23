# Accra Streets

Accra Streets is an Accra-inspired open-world game project. The repository contains an Unreal Engine 5.8 C++ foundation and an actively developed, browser-playable 3D vertical slice in `Preview/`.

## Play the browser preview

**Live GitHub Pages build:** https://buxlx.github.io/-accra-streets/ (the deployment publishes the contents of `Preview/` at the site root; do not append `/Preview/`).

For local development, serve the repository root over HTTP (the preview uses JavaScript modules and Three.js from a CDN):

```bash
python -m http.server 8000
```

Open `http://localhost:8000/Preview/` in a WebGL-capable browser. Click **Enter** after choosing an avatar. A modern desktop browser is recommended.

## What is playable in the preview

- Third-person character movement, jumping, sprinting, camera collision and avatar customisation.
- A procedural Accra-inspired street block with traffic, trotro interactions, pedestrians, day/night lighting and tropical rain.
- A live local radar showing pedestrians, traffic, conquered allies and nearby folklore threats.
- NPC conversations with clickable choices, persistent memories, trust and neighbourhood reputation.
- Courier delivery, coastal supply recovery, a hidden coastal shrine and a multi-creature night-watch contract.
- Night-time folklore encounters featuring Mmoatia, Adze and Sasabonsam.
- Combat, dodge, binding weakened spirits, essence collection and persistent conquered companions.
- Companion commands: follow, hold position and focus attacks. Companions can finish enemies, earn bond XP and rank up.
- The coastal shrine can consume three collected spirit-essence shards to deepen a companion bond.
- Player cash, XP, health, stamina, mission progress, relationships and companion progression persist in browser storage.

## Browser controls

| Key | Action |
| --- | --- |
| WASD | Move |
| Mouse | Look |
| Space | Jump |
| Shift | Sprint |
| N | Toggle night/day |
| R | Toggle tropical rain |
| E | Interact, talk, deliver, collect essence |
| F | Strike a nearby folklore creature |
| G | Bind a weakened creature |
| Q | Dodge |
| H | Toggle companion hold/follow |
| T | Command companions to attack a nearby hostile |
| J | Open the player journal |
| Escape | Close dialogue or journal |

The preview is an evolving vertical slice, not a finished AAA game. Street surfaces, buildings and folklore creatures currently include procedural geometry and materials; visual quality and gameplay systems are being iterated in the browser build. The preview requires internet access for its Three.js CDN imports.

## Native Unreal preview

A native Unreal Engine 5.8 preview now exists alongside the browser build. Open `AccraStreets.uproject`, compile the C++ module, then run `Tools/unreal/create_native_preview_map.py` from **Tools → Execute Python Script**. It imports four high-detail player presets, creates the saved map `/Game/Accra/Maps/L_AccraCoastalPreview`, and sets up a playable street with imported avatars, local courier NPCs, night-gated folklore combat, moving tropical rain and a native gameplay HUD. Press Play. See [Docs/NATIVE_UNREAL_PREVIEW.md](Docs/NATIVE_UNREAL_PREVIEW.md) for exact setup and scope.

## Native Android preview

A native Unreal Engine 5.8 Android ARM64 target is configured for landscape phones, with virtual movement/look sticks and touch action pads for interact, strike, bind and dodge. The first target is Android 12-class hardware such as the Galaxy A42. This is a real Unreal Android packaging path, not a mobile web wrapper.

See [Android native preview setup](Docs/NATIVE_UNREAL_PREVIEW.md#android-native-preview-galaxy-a42--android-12). On a Windows workstation with UE 5.8 and its matching Android SDK/NDK/JDK installed, run `Tools/unreal/build_android_preview_windows.bat` to generate the APK. The repository contains the build configuration and script; a device-tested APK is not yet available.

## Unreal Engine foundation

The repository also retains the Unreal Engine 5.8 project descriptor, C++ runtime module and starter third-person character. Open `AccraStreets.uproject` with Unreal Engine 5.8 to work on that native project. The browser preview is a separate playable implementation and should not be mistaken for a completed Unreal build.

## Project layout

- `Preview/index.html` — browser-playable 3D vertical slice.
- `Source/` and `Config/` — Unreal C++ project foundation and configuration.
- `Database/` — world data and validation inputs.
- `Docs/` — development notes and free asset-source guidance.
- `.github/workflows/` — world-data validation and browser smoke tests.
