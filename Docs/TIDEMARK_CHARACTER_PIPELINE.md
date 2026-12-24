# TIDEMARK character production pipeline

## Production approach

The player characters use a hybrid pipeline. Free tools generate and rig useful human bases; Blender owns the TIDEMARK silhouette, garment construction, materials, retopology, export and quality control. No generated prototype is allowed to overwrite shipped player characters automatically.

### Human generation: MPFB 2

MPFB is a free/open human creator for Blender 4.2+. It provides parametric bodies, shape targets and built-in rigs, including the game_engine skeleton. It is the base-mesh and rigging stage, not the final art direction. The add-on code is GPL-3.0-or-later; MPFB core mesh, rig and target assets are CC0.

The workflow installs MPFB as a Blender extension using its manifest and Blender's extension package commands. It must not import src/mpfb as a loose top-level Python package; MPFB calls bpy.utils.extension_path_user() and requires its real extension module identity.

### Core character assets: MakeHuman system pack

The build downloads the official MakeHuman system asset pack and installs it into MPFB's user data directory. It supplies CC0 skin, eye, eyebrow, eyelash, teeth, hair and clothing assets. The pilot uses an African male skin preset, afro hair mesh, facial assets and a worksuit garment as a rigged clothing foundation.

The asset pack is about 267 MB, so it is downloaded at build time rather than copied into the game repository. The workflow verifies the zip and checks for the specific skin and hair files before generation.

### TIDEMARK finish: Blender

TIDEMARK art direction is not delegated to MPFB presets. Blender is the authoring authority for distinct silhouettes, asymmetrical coastal-repair tailoring, salt-worn textile surfaces, oxidised-copper hardware, sea-glass details, facial refinement, retopology, UVs, PBR maps, skin weighting and animation polish.

The current experimental archetype uses a narrow, body-conforming diagonal repair harness with salt-thread seams, a reclaimed sea-glass clasp, and a small hip salvage pouch with copper hardware. All add-on pieces receive rig weights. The base garment is still a worksuit foundation, so this is not yet final TIDEMARK tailoring.

## Automated experimental pilot

Files:
- Tools/blender/generate_mpfb_tidemark.py
- .github/workflows/tidemark-mpfb-pilot.yml
- Output folder: Exports/Experimental/TIDEMARK-MPFB/

The workflow:
1. Installs Blender 4.5 LTS and MPFB as a proper Blender extension.
2. Installs Mesa/EGL runtime libraries for headless preview rendering.
3. Downloads and validates the official CC0 MakeHuman system asset pack.
4. Creates an African human base with skin, game-engine rig, face assets, afro hair and worksuit.
5. Adds the TIDEMARK repair harness, seams, sea-glass fastener and salvage pouch.
6. Saves a .blend source, exports a browser .glb and Unreal interchange .fbx, and renders a .png inspection image.
7. Validates GLB header, full 50+ joint rig, skinned nodes, JOINTS/WEIGHTS, mesh count, TIDEMARK materials, and exclusion of render-only objects; validates binary FBX header before artifact upload.

The current generated test character has 53 bones, 19,158 base-body vertices and seven imported MPFB asset pieces in its initial successful build. That first build's GLB had 12 meshes and 11 weighted primitives; it predated the latest harness and export-only-selection refinements. Always inspect the newest run artifact, not the earlier proof artifact.

The export deliberately has no locomotion clips yet. A successful FBX export is not equivalent to a successful import in Unreal Engine 5.8. The current character is a pipeline prototype, not a production-ready player replacement.

### Optional specialist mesh generation

- TRELLIS.2 (MIT) is a candidate for accessories, creature anatomy and unusual shapes. Its official repository documents a Linux/NVIDIA setup requiring at least 24 GB VRAM, so it is not assumed available in the CPU-only GitHub runner.
- Stable Fast 3D is a lighter image-to-mesh option with approximately 6 GB VRAM documented and a Community License. Treat its output as a prop/accessory source, not a finished rigged person.
- Hunyuan3D-2 has non-commercial licensing constraints; it is not a default for a potentially commercial game.

## Acceptance gates before replacing shipped characters

1. Distinct face and body silhouette; no generic template repetition.
2. TIDEMARK materials and tailored silhouette visible in neutral and coastal lighting.
3. Clean deforming topology, named skeleton, usable facial controls and idle/walk/run/jump clips.
4. GLB triangle/texture budgets and mobile performance validated.
5. FBX imported and inspected in Unreal Engine 5.8; export alone is not import verification.
6. Browser selector and in-world character visually inspected; no miniature proxy flash or failed preload.
7. Existing four player archetypes and crowd assets remain available until all replacement gates pass.

## References

- MPFB: https://github.com/makehumancommunity/mpfb2
- MPFB script API samples: https://github.com/makehumancommunity/mpfb2/tree/master/script_samples
- Blender extension CLI: https://docs.blender.org/manual/en/4.5/advanced/command_line/extension_arguments.html
- MakeHuman system assets: https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html
- MakeHuman asset pack overview and license: https://static.makehumancommunity.org/assets/assetpacks.html
- CharMorph: https://github.com/Upliner/CharMorph
- TRELLIS.2: https://github.com/microsoft/trellis.2
- Stable Fast 3D: https://github.com/Stability-AI/stable-fast-3d
- Blender sculpt/retopology: https://studio.blender.org/training/blender-fundamentals-45-lts/sculpting_introduction/
