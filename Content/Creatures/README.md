# Sasabonsam creature asset

The generated creature follows Accra Streets' Coastal Neo-Realism art direction: a forest-edge predator with layered weathered bark, fibrous roots, leathery hide, muted moss, old keratin, asymmetric root crown and an old scar. It is an original stylised-realistic folklore interpretation, not a glowing toy-like monster.

## Runtime files
- Browser: \`Preview/assets/Accra_Sasabonsam.glb\` — skinned GLB with Idle, Walk, Attack and Flinch clips, Meshopt compressed by the build workflow.
- Unreal: \`Content/Creatures/Accra_Sasabonsam.fbx\` — skeletal mesh source with animation takes.
- \`Accra_Sasabonsam_Preview.png\` — Blender review render.
- \`Tools/blender/generate_sasabonsam.py\` — editable procedural model source.
- \`Tools/unreal/import_sasabonsam.py\` — UE 5.8 import helper.

The model's authored height is approximately 2.9 m including the crown. Keep the existing gameplay capsule as the authoritative collision; decorative bark detail must not become collision. Profile an additional reduced LOD for distant/mobile use before increasing the number of active creatures.
