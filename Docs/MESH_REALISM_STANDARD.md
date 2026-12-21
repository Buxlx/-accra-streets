# Mesh Realism Standard — Coastal Neo-Realism

## Silhouette and construction
Avoid repeated primitives as final hero geometry. Every close-range asset needs a recognisable silhouette, real thickness on visible edges, bevels where physically plausible, separate moving parts where they move, and believable construction logic. Model fasteners, seams, panel gaps, handles, hinges, vents and wear only where visible at gameplay distance.

## Surface response
Use PBR values that match material type. Rough plaster is not glossy plastic; glass has thickness/reflection response; painted metal has edge wear; rubber stays dark and rough; wet surfaces are localised rather than making every surface shiny. Use tileables, trim sheets, decals and packed ORM maps to avoid unique oversized textures everywhere.

## Environmental storytelling
Use varied rooflines, repairs, stains, sun bleaching, patched asphalt, drain grates, dust accumulation, shop clutter, improvised shade, utility cables and tropical vegetation. Avoid repeating the same storefront, window rhythm, prop cluster or colourway across a block.

## Variation budget
For each modular kit, author multiple silhouettes and material families, then combine them with seeded placement. Avoid obvious mirrored duplicates. Add rare landmarks and memorable hero props to break visual repetition.

## Performance targets
Profile representative gameplay on target hardware. Use LODs/HLODs, instancing, material atlases and culling. Keep collision simpler than render geometry. Crowd rigs and animation update rates scale with distance. High-end settings are not the default for mobile.
