# Native Unreal preview

This is a real Unreal Engine 5.6 C++ runtime scene, separate from the browser prototype. It generates a playable Accra-inspired coastal street block from native Unreal actors and engine meshes when the game starts.

## Create the map

1. Open `AccraStreets.uproject` in Unreal Engine **5.6** and allow the C++ project to compile.
2. Wait for the editor to finish loading. The project enables Unreal's Python Editor plugin.
3. In Unreal Editor, choose **Tools → Execute Python Script**.
4. Run `Tools/unreal/create_native_preview_map.py` from the repository.
5. Open `/Game/Accra/Maps/L_AccraCoastalPreview` if it is not already open, then press **Play**.

The script creates and saves the actual `.umap` inside the Unreal project. The native game mode spawns the C++ world builder at runtime and uses the placed PlayerStart.

## Included in this native preview

- Third-person C++ player pawn with four imported high-detail skeletal avatar presets (Streetwear, Campus, Workshop and Football), spring-arm camera, sprint stamina and movement.
- Press 1–4 to switch the four native skeletal player presets.
- A wide coastal street, sidewalks, road markings, storefront blocks and readable shop signs.
- Palm trees, parked vehicle blockouts, street poles and warm point lighting.
- Directional sunlight, skylight and coastal height fog.
- The existing Unreal project character, interaction, avatar variation, surface-footstep and rideable-vehicle code remains part of the project.

## Important scope note

This is a native Unreal **greybox / vertical-slice foundation**, not a packaged executable and not yet a photorealistic finished city. The street architecture and character are generated from Unreal's built-in primitive meshes. Imported high-quality environment, vehicle and character assets still need to be added. Unreal Engine 5.6 is required to compile and run it; repository automation cannot run the Unreal Editor or produce a verified Windows build on its own.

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
| F | Strike a nearby spirit |
| G | Bind a weakened spirit (below 30% health) |
| Q | Dodge with brief invulnerability |
| N | Toggle day/night (folklore encounters activate at night) |
| 1–4 | Switch Streetwear, Campus, Workshop and Football skeletal avatars |
| F (while seated) | Exit a vehicle when seated |

Native gameplay now includes a courier pickup and trotro-stop delivery loop, player cash/XP, night-gated folklore encounters, strike/dodge/bind combat, following spirit allies and collectible essence. The browser still has deeper mission chains, persistent relationship memory, territory reactions, bounty contracts and companion bond ranks that are not yet fully ported to Unreal.
