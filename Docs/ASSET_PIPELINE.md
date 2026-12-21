# Accra Streets — Asset Production Pipeline

## Folder contract

Use this structure under Content:

- `Content/Accra/Environment/Buildings`
- `Content/Accra/Environment/StreetProps`
- `Content/Accra/Environment/Vegetation`
- `Content/Accra/Vehicles`
- `Content/Accra/Characters`
- `Content/Accra/Materials`
- `Content/Accra/Textures`
- `Content/Accra/Audio`
- `Content/Accra/Maps`
- `Content/Accra/UI`

Keep source files outside the runtime Content folder in `SourceArt/` or a separate source-control asset store. Do not commit generated caches, DerivedDataCache, Intermediate, Saved, or local editor files.

## Asset tiers and texture budgets

| Tier | Examples | Texture target | Geometry target |
|---|---|---:|---|
| Hero | player, signature vehicle, close-up kiosk | 4K; selective 8K only when justified | high detail, Nanite where suitable |
| District | building fronts, large props, road modules | 2K–4K | modular, reusable |
| Street dressing | crates, bins, signs, tools, plants | 1K–2K | efficient meshes and atlases |
| Background | distant roofs, skyline, far traffic | 512–1K or impostors | aggressive LOD/HLOD |

Do not make every texture 8K. Use 4K for hero surfaces and 2K/1K for most environment assets; reserve 8K for a measured close-up need. Use packed ORM maps where appropriate, tileable materials, trim sheets, decals and virtual texturing to reduce memory duplication.

## Import requirements

Every mesh delivery should include:
- FBX or GLB source plus the approved Unreal import format.
- Real-world dimensions in centimetres and a stated pivot convention.
- Clean naming, UVs, normals/tangents and collision plan.
- PBR base colour, normal, roughness and metallic data; ORM packing documented.
- LODs or a verified Nanite suitability decision.
- Texture resolution, compression settings and source licence.
- A preview render and a short note describing intended placement.

Naming: `SM_[District]_[Asset]_[Variant]`, `M_[Surface]`, `MI_[Surface]_[Variant]`, `T_[Asset]_[Map]`, `BP_[Actor]`.

## First environment asset batch

1. Hero roadside provision kiosk: modular counter, shutter, grille, cooler, shelves and layered plaster/metal materials.
2. Trotro minibus: accurate proportions, believable interior, separate wheels/glass/lights, custom fictional livery.
3. Shopfront kit: doors, windows, security grilles, awnings, balcony rails and roof-edge pieces.
4. Road kit: asphalt, patched asphalt, kerb, open drain, drain cover, shoulder dust and puddle decals.
5. Street dressing: crates, bins, tyre stacks, stools, poles, cable bundles, sign frames and market shade cloth.
6. Vegetation: tropical almond, palms, bougainvillea and roadside grasses with wind-ready materials.

## Unreal rendering baseline

High-end desktop target:
- Lumen dynamic global illumination and reflections.
- Virtual Shadow Maps.
- TSR anti-aliasing/upscaling.
- Nanite for suitable static high-detail meshes.
- Texture streaming and profiling from the first district block.

Scalability:
- Create High, Medium and Low profiles rather than forcing cinematic settings globally.
- Provide non-Nanite mesh/LOD paths where needed.
- Reduce shadow resolution, foliage density, view distance, reflections and post effects on lower tiers.
- Mobile is a separate rendering target and must be profiled on real devices; do not promise Lumen/Nanite mobile parity.

## Plugins and tools

Use engine-supported tools when available:
- PCG Framework for procedural placement of vegetation and street dressing.
- Chaos Vehicles for drivable vehicle physics.
- Control Rig and IK Rig/Retargeter for character rigging and animation.
- Modeling Tools Editor Mode for blockout and mesh cleanup.
- World Partition and HLOD for streaming larger districts.
- Fab/Quixel assets only after checking licence, source quality and style fit.

Treat third-party plugins as optional dependencies. Do not enable a plugin in the project descriptor until its availability and target engine version are confirmed.

## Validation checklist

- Import at correct scale and pivot.
- Check material response in direct sun, shade, overcast and wet conditions.
- Inspect UV seams, texture mip behaviour and compression.
- Check collision and navigation impact.
- Profile GPU, CPU and memory in a representative street block.
- Review at gameplay distance and close-up distance.
- Confirm source licence and keep attribution/receipt metadata where required.
