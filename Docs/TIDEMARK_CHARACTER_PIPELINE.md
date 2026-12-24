# TIDEMARK character production pipeline

## Production approach

The player characters use a hybrid pipeline. Free tools generate and rig useful human bases; Blender owns TIDEMARK silhouette design, garment construction, material authoring, retopology, export and quality control. No generated prototype is allowed to overwrite the shipped player characters automatically.

### Human generation: MPFB 2

MPFB is a free/open human creator for Blender 4.2+. It provides parametric bodies, shape targets and built-in rigs, including the game_engine skeleton. It is the base-mesh and rigging stage, not the final art direction. The add-on code is GPL-3.0-or-later; MPFB core mesh, rig and target assets are CC0.

The workflow installs MPFB as a Blender extension using its manifest and Blender's extension package commands. It must not import src/mpfb as a loose top-level Python package; MPFB calls bpy.utils.extension_path_user() and requires its real extension module identity.

### Core character assets: MakeHuman system pack

The build downloads the official MakeHuman system asset pack and installs it into MPFB's user data directory. It supplies CC0 skin, eye, eyebrow, eyelash, teeth, hair and clothing assets. The pilot uses an African male skin preset, afro hair mesh, facial assets and a worksuit garment as a rigged clothing foundation. A second official CC0 Shirts 01 pack supplies the fisherman sweater outer layer; both archives are validated and installed at build time rather than copied into the game repository.

The asset pack is downloaded at build time rather than copied into the game repository. The workflow verifies the archive and required skin/hair assets before generation.

### TIDEMARK finish: Blender

TIDEMARK art direction is not delegated to MPFB presets. Blender authors:
- A narrow rust-red repair harness with salt-thread seams.
- A reclaimed sea-glass clasp and compact waist salvage pouch with copper hardware.
- Paired coastal-repair boots with shaped toe boxes, separate rubber outsoles and copper lace eyelets.
- UVs and packed tileable base-colour textures for indigo cloth, rust webbing, metal, sea-glass, hair, thread, boot leather and rubber.

The material textures are actual generated image assets connected to Principled BSDF Base Color, packed into the .blend and embedded in the GLB. Before FBX export, the generated albedo maps are also written to the matching `TIDEMARK_MPFb_Prototype.fbm/` companion folder so FBX Video nodes have valid relative media paths as well as embedded content. The artifact ships that folder beside the FBX. Procedural Noise/Bump nodes alone are not considered exportable material maps. The automated gate requires material-specific base-colour texture links and confirms the FBX round-trip can resolve the embedded or companion image files.

The worksuit remains the under-layer and the CC0 fisherman sweater is the outer layer. The imported garments are real fitted clothing geometry, but they are not final bespoke multi-panel TIDEMARK tailoring; that still needs a dedicated garment sculpt/retopo stage and visual fitting review.

### Animation

The prototype exports six separate in-place actions:
- TIDEMARK_Idle — subtle breathing and posture shift.
- TIDEMARK_Walk — alternating leg and arm cycle.
- TIDEMARK_Run — stronger alternating stride and forward lean.
- TIDEMARK_JumpStart — crouch and take-off anticipation.
- TIDEMARK_JumpAir — airborne tucked-leg posture.
- TIDEMARK_JumpLand — impact crouch and recovery.

These are first-pass procedural cycles for rig/export verification, not motion-captured final animation. They need foot-plant cleanup, root-motion policy, fall/reaction clips, facial controls, and retargeting/integration with the game's animation state machine.

## Automated experimental pilot

Files:
- Tools/blender/generate_mpfb_tidemark.py
- .github/workflows/tidemark-mpfb-pilot.yml
- Output folder: Exports/Experimental/TIDEMARK-MPFB/

The workflow:
1. Installs Blender 4.5.18 LTS from public mirrors with a pinned SHA-256 check.
2. Installs Mesa/EGL runtime libraries for headless preview rendering.
3. Installs MPFB as a real Blender extension.
4. Downloads and validates the official CC0 MakeHuman system asset pack.
5. Creates an African human base with a 53-bone game_engine rig, face assets, afro hair and worksuit.
6. Adds the rig-weighted TIDEMARK accessories, boots and packed material maps.
7. Saves the .blend source, exports a browser .glb and Unreal interchange .fbx, and renders a .png inspection image.
8. Validates the GLB header, 50+ joint rig, skinned nodes, named accessories, weighted mesh primitives, packed images, material-specific base-colour textures and all six separate animation clips. It validates the binary FBX and the three named animation takes.
9. Re-imports the FBX into a clean Blender scene and checks the retained source deform-bone names, weighted meshes, all six animation actions, packed TIDEMARK maps and connected textured materials. Blender control/leaf bones may be omitted by the interchange exporter; source deform-bone retention is the acceptance rule.
10. Uploads generated files even when validation fails, so a failed pipeline can be diagnosed without promoting its artifact.

The texture-corrected prototype has generated with a 53-bone source rig, 19,158 body vertices, 24 character objects and 14 embedded GLB images. Its first FBX round-trip correctly exposed that Blender control/leaf bones are not all preserved as deform bones; the validator now compares the imported skeleton against the exact source deform-bone set instead of demanding every source control bone. The clean FBX re-import gate must still pass before the export is accepted.

## Acceptance gates before replacing shipped characters

1. Distinct face and body silhouette; no generic template repetition.
2. Bespoke TIDEMARK garment construction and footwear verified in neutral and coastal lighting.
3. Clean deforming topology, named skeleton, facial controls and reviewed Idle/Walk/Run/Jump/Fall/Land clips.
4. GLB triangle, packed texture and download budgets validated for mobile.
5. FBX imported and inspected in Unreal Engine 5.8; export alone is not import verification.
6. Browser selector and in-world character visually inspected; no miniature proxy flash, failed preload or locomotion mismatch.
7. Existing four player archetypes and crowd assets remain available until all replacement gates pass.

## Optional specialist mesh generation

- TRELLIS.2 (MIT) is a candidate for accessories, creature anatomy and unusual shapes. Its official repository documents a Linux/NVIDIA setup requiring at least 24 GB VRAM, so it is not assumed available on the CPU-only GitHub runner.
- Stable Fast 3D is a lighter image-to-mesh option with approximately 6 GB VRAM documented and a Community License. Treat its output as a prop/accessory source, not a finished rigged person.
- Hunyuan3D-2 has non-commercial licensing constraints; it is not a default for a potentially commercial game.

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
