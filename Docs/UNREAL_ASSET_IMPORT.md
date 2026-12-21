# Import the generated Accra Streets assets into Unreal Engine 5.6

The Blender workflow creates the FBX files as a GitHub Actions artifact. They are not committed as binary files.

## Generate and retrieve the meshes

1. Open the [asset-generation workflow](https://github.com/Buxlx/-accra-streets/actions/workflows/generate-coastal-assets.yml).
2. Open a successful run and download its `accra-streets-generated-assets` artifact.
3. Extract the artifact's `Exports/` directory into the repository root so the FBX files are at `Exports/Accra_Coastal_Block.fbx`, `Exports/Accra_Trotro_Hero.fbx`, and `Exports/Accra_Street_Dressing.fbx`.

## Build the first in-engine street block

1. Open `AccraStreets.uproject` in Unreal Engine 5.6.
2. Enable the **Python Editor Script Plugin** and restart the editor if requested.
3. Open **Tools → Execute Python Script**.
4. Run `Tools/unreal/import_and_build_block.py`.
5. The script imports the three FBX sets into `/Game/Accra`, creates `/Game/Accra/Maps/L_Accra_Street_Block`, places the district block, trotro and street-dressing set, adds coastal daylight and sky fill, and saves the level.

## Important quality boundary

This is the first asset-backed in-engine assembly pass, not a finished open world. The procedural FBX sets are combined for a simple first import and will need review in the editor for scale, collision, material fidelity, lighting, draw calls and LODs. The street-dressing set is a combined kit mesh in this first pass; production placement should split reusable props into individual meshes. The generated assets still need to pass the hosted Blender export workflow before they can be imported.
