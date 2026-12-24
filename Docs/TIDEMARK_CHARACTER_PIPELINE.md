# TIDEMARK character production pipeline

## Production approach

The player characters use a hybrid pipeline. Free tools generate and rig useful human bases; Blender owns the TIDEMARK silhouette, garment construction, materials, retopology, export and quality control. No generated prototype is allowed to overwrite the shipped player characters automatically.

### Human generation: MPFB 2.0.18

MPFB is a free/open human creator for Blender 4.2+. It provides parametric bodies, shape targets and built-in rigs, including the game_engine skeleton. It is the base-mesh and rigging stage, not the final art direction. The add-on code is GPL-3.0-or-later; MPFB core mesh, rig and target assets are CC0.

The workflow installs MPFB as a Blender extension using its manifest and Blender's extension package commands. It must not import src/mpfb as a loose top-level Python package; MPFB calls bpy.utils.extension_path_user() and requires its real extension module identity.

### Core character assets: MakeHuman system pack

The build downloads the official MakeHuman system asset pack and installs it into MPFB's user data directory. It supplies CC0 skin, eye, eyebrow, eyelash, teeth, hair and clothing assets. The pilot uses the African male skin preset, an afro hair mesh, facial assets and a worksuit garment as a rigged clothing foundation.

The asset pack is about 267 MB, so it is downloaded at build time rather than copied into the game repository. The workflow verifies the zip and checks for the specific required African skin and hair files before generation.

### TIDEMARK finish: Blender

TIDEMARK art direction is not delegated to MPFB presets. Blender is the authoring authority for custom silhouettes, asymmetrical coastal-repair tailoring, salt-worn textile surfaces, oxidised-copper seam details, sea-glass hardware, hair styling, facial refinement, retopology, UVs, PBR maps, skin weighting and animation polish.

The isolated pilot adds a layered, shaped repair sling to the MPFB garment base, with an oxidised seam and reclaimed sea-glass fastener. It also renders a neutral preview image for visual inspection. The render stage is not included in the exported GLB.

### Optional specialist mesh generation

- TRELLIS.2 (MIT) is a candidate for accessories, creature anatomy and unusual shapes. Its official repository documents a Linux/NVIDIA setup requiring at least 24 GB VRAM, so it is not assumed available in the CPU-only GitHub runner.
- Stable Fast 3D is a lighter image-to-mesh option with approximately 6 GB VRAM documented and a Community License. Treat its output as a prop/accessory source, not a finished rigged person.
- Hunyuan3D-2 has non-commercial licensing constraints; it is not a default for a potentially commercial game.

## Automated experimental pilot

Files:
- Tools/blender/generate_mpfb_tidemark.py
- .github/workflows/tidemark-mpfb-pilot.yml
- Output folder: Exports/Experimental/TIDEMARK-MPFB/

The workflow:
1. Installs Blender 4.5 LTS and MPFB as a proper Blender extension.
2. Downloads and validates the official CC0 MakeHuman system asset pack.
3. Creates an African human base with skin, game-engine rig, face assets, hair and a garment.
4. Adds the TIDEMARK repair-sling finish, saves a .blend, exports a skinned .glb, and renders a .png inspection image.
5. Validates the GLB header, skeleton size, skinned nodes, JOINTS/WEIGHTS attributes, mesh count and materials before uploading the artifact.

This is a pipeline proof and one experimental archetype, not a final hero model. The current export intentionally has no locomotion clips. Do not replace the existing four player archetypes or crowd characters until distinct facial/body sculpting, animation retargeting, mobile budgets, browser playback and Unreal Engine 5.8 import are inspected and pass.

## Acceptance gates before replacing shipped characters

1. Distinct face and body silhouette; no generic template repetition.
2. TIDEMARK materials visible in neutral and coastal lighting: salt-worn textiles, real skin texture, oxidised copper and sea-glass details.
3. Clean deforming topology, named skeleton, usable facial controls and required locomotion clips.
4. GLB budget and mobile texture/triangle budgets validated.
5. FBX opened and checked in Unreal Engine 5.8; export alone is not import verification.
6. Browser selector and in-world character visually inspected; no miniature proxy flash or failed preload.
7. Existing playable models remain available until all replacement gates pass.

## References

- MPFB: https://github.com/makehumancommunity/mpfb2
- MPFB script API samples: https://github.com/makehumancommunity/mpfb2/tree/master/script_samples
- Blender extension CLI: https://docs.blender.org/manual/en/4.5/advanced/command_line/extension_arguments.html
- MakeHuman system assets: https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html
- MakeHuman asset pack overview and license: https://static.makehumancommunity.org/assets/assetpacks.html
- CharMorph: https://github.com/Upliner/CharMorph
- TRELLIS.2: https://github.com/microsoft/TRELLIS.2
- Stable Fast 3D: https://github.com/Stability-AI/stable-fast-3d
- Blender sculpt/retopology: https://studio.blender.org/training/blender-fundamentals-45-lts/sculpting_introduction/
