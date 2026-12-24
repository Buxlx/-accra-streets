# TIDEMARK character production pipeline

## Why the pipeline is hybrid

Ara3D remains an optional fast archetype/animation baseline. It is not the art-direction authority and must not constrain final character designs.

### Human base generation: MPFB 2.0.18

MPFB is the primary free/open human-base candidate. It runs inside Blender 4.2+, exposes parametric body controls, supports automatic rigs including Rigify, procedural skin/eye materials, asset libraries and (in 2.0.18) asymmetry targets. Its core assets are CC0; source code is GPLv3. Its base mesh is only a starting point, not the final TIDEMARK look.

### Art direction and final assembly: Blender

Blender is the authoring authority for custom silhouettes, facial sculpt passes, asymmetric tailoring, layered garments, hair, hand-authored surface breakup, accessories, retopology, UVs, PBR maps, weight painting and animation polish. Use the official sculpt → retopology → bake workflow rather than shipping raw sculpt topology.

### AI-assisted mesh generation: optional specialist tools

- TRELLIS.2 (MIT) is a strong candidate for image-to-3D accessories, creature anatomy and complex material assets. It requires Linux and a >=24 GB NVIDIA GPU according to its official repo, so it is not assumed available in the CPU-only GitHub runner.
- Stable Fast 3D is a lighter image-to-mesh option (about 6 GB VRAM documented), with gated model access and a Community License. It is suitable for props/accessories, not a finished rigged human.
- Hunyuan3D 2.1 has a community license with territory and distribution conditions; do not make it a default until those conditions are reviewed for the exact use case.

## Experimental pilot

The script at Tools/blender/generate_mpfb_tidemark.py and workflow at .github/workflows/tidemark-mpfb-pilot.yml create an isolated MPFB-generated human with TIDEMARK skin material and an asymmetric repair sash, then export an editable .blend and skinned .glb. It is deliberately isolated under Exports/Experimental/ and never overwrites the four shipped player assets.

The pilot is a pipeline test, not a final hero model. It must pass the Blender run and GLB skin/mesh validation before being considered usable. It has no locomotion clips yet, so it must not be wired into the live player selector until animation retargeting and browser/Unreal checks pass.

## Acceptance gates before replacing shipped characters

1. Distinct face and body silhouette; no generic template repetition.
2. TIDEMARK material grammar visible in neutral lighting: salt-worn textiles, mineral skin breakup, oxidised copper and sea-glass details.
3. Clean deforming topology, named skeleton, facial controls and required locomotion clips.
4. GLB budget and mobile texture/triangle budgets validated.
5. FBX opened and checked in Unreal Engine 5.8; export alone is not import verification.
6. Browser selector and in-world character both visually inspected; no miniature proxy flash or failed preload.

## Tool references

- MPFB: https://github.com/makehumancommunity/mpfb2
- MPFB script API samples: https://github.com/makehumancommunity/mpfb2/tree/master/script_samples
- CharMorph: https://github.com/Upliner/CharMorph
- TRELLIS.2: https://github.com/microsoft/trellis.2
- Stable Fast 3D: https://github.com/Stability-AI/stable-fast-3d
- Blender sculpt/retopology: https://studio.blender.org/training/blender-fundamentals-45-lts/sculpting_introduction/
