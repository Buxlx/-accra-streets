# Free / low-cost asset sources

This project is not blocked on paid generative AI. Use these sources as optional inputs, then curate and restyle them to the Coastal Neo-Realism art direction.

## Recommended sources

- [Poly Haven](https://polyhaven.com/) — CC0 HDRIs, scanned PBR materials and models; no account required. Best for asphalt, concrete, plaster, metal, wood, glass and lighting environments.
- [3D Valley](https://3dvalley.com/library) — a free-account library of CC0 GLB models, PBR textures, HDRIs, animations and audio. Its library search and downloads are free; text/image-to-3D generation, rigging, remeshing, generated textures and prompt-generated animation consume credits. Use it for curated props and animation clips, not paid generation.
- [3D Valley MCP/API](https://3dvalley.com/mcp-server) — optional agent workflow for searching/downloading the CC0 library. Requires a free account and OAuth connection; generation tools are not free.
- [Kenney](https://kenney.nl/assets) — CC0 game-ready asset packs, especially useful for modular props and prototyping. Upgrade materials and replace stylised hero assets before close-up use.
- [Poly Haven public API](https://polyhaven.com/our-api) — free API with no key for CC0 assets. API usage requires a project-specific User-Agent and a visible “Powered by Poly Haven” credit when using the live API in the product.
- [ambientCG](https://ambientcg.com/) — CC0 PBR materials, decals and HDRIs. Prefer 2K for district assets and 4K for hero close-ups.
- [Fab free content](https://www.fab.com/) — filter Price > Free. Check each listing's licence and Unreal compatibility before adding it.
- [Epic free content guide](https://dev.epicgames.com/documentation/unreal-engine/free-epic-games-content-for-unreal-engine) — official guide to free assets in Fab.
- [Mint urban props](https://mint.gg/free-3d-models/collection/urban-streets-and-city-props) — CC0 city props; inspect visual style and geometry before use.
- [Vinish street props](https://vinish.dev/free-3d-models/street-props) — CC BY 4.0 street props; preserve required attribution.
- [Vinish city kit](https://vinish.dev/free-3d-models/city-kit) — CC BY 4.0 road tiles and city props; preserve attribution.
- [CC0 street props pack](https://kkyqr.itch.io/race-track-street-props-low-poly-3d) — public-domain low-poly props; useful for distant/background dressing only, not hero assets.
- [49 CC0 city props and vehicles](https://agentonair.itch.io/49-low-poly-city-props-free-3d-pack) — free CC0 pack; verify each mesh and upgrade materials before close-up use.

## Character base-mesh candidates

- [Innerscene male base mesh](https://www.innerscene.com/tools/library/3d-parts/male-base-mesh-3d-person-rigged-a-pose-380e6d89) — CC0, adult male A-pose, 163-bone rig with skin weights, approximately 109k triangles; a neutral base for retargeting and outfit construction. The source describes no clothing or hair.
- [Innerscene female base mesh](https://www.innerscene.com/tools/library/3d-parts/female-base-mesh-3d-person-rigged-a-pose-dba97ed5) — CC0, adult female A-pose, 163-bone rig with skin weights, approximately 109k triangles; a neutral base for retargeting and outfit construction. The source describes no clothing or hair.

These are candidate sources, not imported project assets yet. Download availability and mesh compatibility must be checked in the production workstation before integrating them. Do not display the base bodies as finished game characters; outfit meshes, hair, skin materials and performance LODs are still required.

## Rules

1. Never bulk-import assets without checking the individual licence and source.
2. Keep a record of asset name, source URL, licence, author and date in `Docs/THIRD_PARTY_ASSETS.md`.
3. Restyle generic assets with project-specific materials, decals, dirt masks and lighting.
4. Do not redistribute source packs or commit downloaded binaries unless the licence permits it.
5. Use CC0 or explicitly compatible assets for commercial game content; CC BY requires attribution.
6. Free assets are ingredients, not a substitute for original hero architecture, characters or vehicles.
