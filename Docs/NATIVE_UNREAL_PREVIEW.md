# Native Unreal preview

This is a real Unreal Engine 5.8 C++ runtime scene, separate from the browser prototype. It generates a playable Accra-inspired coastal street block from native Unreal actors and engine meshes when the game starts.

## First launch on Windows

1. Extract the complete repository ZIP to a normal writable folder (not inside the ZIP).
2. Double-click `Tools/unreal/launch_native_preview_windows.bat`. It defaults to Unreal Engine 5.8 at `C:\\Program Files\\Epic Games\\UE_5.8`.
3. If Unreal is installed elsewhere, set the Windows environment variable `ACCRA_UE_ROOT` to the Unreal Engine 5.8 installation folder before running the launcher.
4. The launcher builds the C++ Editor target, opens the project, and runs the setup script to import the staged FBX files and generate the map.

The repository intentionally does not include generated Unreal `.uasset`, `.umap`, `Binaries`, `Intermediate`, or Visual Studio solution files. Unreal creates these locally during the first build/setup. The four source FBX character files are included under `Content/Characters`.

## Create the map

1. Open `AccraStreets.uproject` in Unreal Engine **5.8** and allow the C++ project to compile.
2. Wait for the editor to finish loading. The project enables Unreal's Python Editor plugin.
3. In Unreal Editor, choose **Tools → Execute Python Script**.
4. Run `Tools/unreal/create_native_preview_map.py` from the repository.
5. Open `/Game/Accra/Maps/L_AccraCoastalPreview` if it is not already open, then press **Play**.

The script imports the four staged high-detail player FBX files into `/Game/Accra/Characters`, shares the Streetwear skeleton across presets, creates and saves the actual `.umap`, and places the PlayerStart. The native game mode spawns the C++ world builder at runtime.

## Included in this native preview

- Third-person C++ player pawn with four imported high-detail skeletal avatar presets (Streetwear, Campus, Workshop and Football), spring-arm camera, sprint stamina and movement.
- Press 1–4 to switch the four native skeletal player presets.
- A wide coastal street, sidewalks, road markings, storefront blocks and readable shop signs.
- Palm trees, parked vehicle blockouts, street poles and warm point lighting.
- Directional sunlight, skylight, coastal height fog and moving tropical rain.
- A native HUD with health/stamina bars, cash, XP, essence, ally count, courier objective and interaction prompts.
- The existing Unreal project character, interaction, avatar variation, surface-footstep and rideable-vehicle code remains part of the project.

## Important scope note

This is a native Unreal **greybox / vertical-slice foundation**, not a packaged executable and not yet a photorealistic finished city. The player and two local couriers use the staged high-detail skeletal character meshes; buildings, vehicles and folklore spirits are still procedural blockouts. High-quality scanned environment and vehicle assets still need to be integrated. Unreal Engine 5.8 is required to compile and run it; repository automation cannot run the Unreal Editor or produce a verified Windows build on its own.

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
| N | Toggle day/night (folklore encounters activate at night) |
| R | Toggle moving tropical rain |
| 1–4 | Switch Streetwear, Campus, Workshop and Football skeletal avatars |


Native gameplay now includes a courier pickup and trotro-stop delivery loop, player cash/XP, night-gated folklore encounters, strike/dodge/bind combat, following spirit allies and collectible essence. The browser still has deeper mission chains, persistent relationship memory, territory reactions, bounty contracts and companion bond ranks that are not yet fully ported to Unreal.
