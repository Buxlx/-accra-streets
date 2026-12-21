# Import Accra Streets assets into Unreal Engine 5.6

## Generate and retrieve meshes

1. Open the [asset-generation workflow](https://github.com/Buxlx/-accra-streets/actions/workflows/generate-coastal-assets.yml).
2. Open a successful run and download the `accra-coastal-block` artifact.
3. The ZIP contains the FBX, GLB and PNG files at its top level. The `Accra_Gameplay_Street_Preview.png` file is a Blender composition render that assembles the exported district and trotro meshes for a street-level review; it is not captured from Unreal gameplay. Create an `Exports/` folder in the repository root and extract/copy the files into it. The importer expects:
   - `Exports/Accra_Coastal_Block.fbx`
   - `Exports/Accra_Trotro_Hero.fbx`
   - `Exports/Accra_Street_Dressing.fbx`

## Build the first in-engine street block

1. Open `AccraStreets.uproject` in Unreal Engine 5.6.
2. Enable the **Python Editor Script Plugin** and restart the editor if requested.
3. Open **Tools → Execute Python Script**.
4. Run `Tools/unreal/import_and_build_block.py`.
5. The script imports the three FBX sets into `/Game/Accra`, creates `/Game/Accra/Maps/L_Accra_Street_Block`, places the district block, trotro and street-dressing set, adds coastal daylight and sky fill, and saves the level.

## Make the trotro boardable

1. After importing the trotro FBX, create a Blueprint child of `AAccraRideableVehicle`.
2. Assign the imported trotro Static Mesh to the inherited `InteractionMesh` component.
3. Inspect and adjust `DriverSeatPoint` and `DriverExitPoint` against the imported model (the C++ defaults are approximate metre-to-centimetre positions).
4. Place the Blueprint in the street level. Its prompt is "Enter trotro"; E/controller interaction boards it; F exits.
5. The server owns the single-seat occupant and replicates occupancy. This is not a drivable Chaos vehicle.

## Save system foundation

The C++ `UAccraPlayerSaveGame` data model and `UAccraSaveGameLibrary` Blueprint function library are in `Source/AccraStreets/`. The player character also has server-authoritative sprint stamina/crouch state and an E/controller interaction action that rechecks interface targets on the server; the NPC base supports a "Talk" interaction event, and `AAccraWorldInteractableActor` provides prompt/range/line-of-sight configuration for interactive props, and ambient traffic has a server-driven spline follower with seeded speeds and obstacle braking. The replicated GameState owns the world-event director and world clock; bind clock delegates to environment lighting, weather, NPC schedules and surprise eligibility. Avatar mesh/material/accessory variation is provided by `UAccraAvatarVariationComponent`. `AAccraStreetNpcCharacter` hosts routine and awareness components; configure its AI/nav/mesh/animation assets in Unreal.

- Call `LoadOrCreatePlayerSave` with a stable slot name when a profile is opened.
- Update profile, avatar, inventory, mission, discovery, relationship and vehicle fields from trusted gameplay code.
- Call `SavePlayerData` after checkpoints and significant progression changes rather than every frame.
- Schema version is stored with the save; future incompatible fields require explicit migration code.

This is local SaveGame persistence. It is not an online database, cloud save or multiplayer authority service. Do not trust a client to award currency or inventory in an online release.

## Current validation boundary

The hosted Blender 4.2.5 workflow has successfully generated and validated GLB/FBX exports and preview PNGs. The generated preview renders are asset-kit previews, not screenshots of running Unreal gameplay.

The Unreal import/level script, C++ source and SaveGame helpers have **not** been compiled or executed inside Unreal Editor in this environment. After import, review scale, pivot, material fidelity, collision, lighting, draw calls and LODs in-editor. The first pass combines each authored set into a static mesh; production placement should split reusable props into individual assets. Animation Blueprint integration, NPC simulation, online persistence and mobile performance still require implementation and target-device testing.
