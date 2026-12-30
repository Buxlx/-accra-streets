# Accra Streets — Animation, Mesh Variety & Physicality

## Movement coverage
Every human player preset and NPC needs idle, relaxed walk, hurried walk, jog, sprint, exhausted sprint, start/stop, pivot, turn-in-place, jump, land, stumble recovery, crouch, vault, mantle, ladder climb, sit/stand, vehicle enter/exit, phone use, pickup, handover, greeting, flinch, laugh, frustration and celebration. Context variants include carrying a load, wet-ground caution, hot-day fatigue, stairs, slopes and uneven road surfaces.

## Rig families
Use one canonical human skeleton family for compatible human presets. Robots, quadrupeds and stylised creatures receive separate rig families and animation profiles. Never retarget incompatible proportions blindly. IK Rig/Retargeter is for compatible skeletons; Control Rig handles foot grounding, hand placement and head/eye look-at.

## Unreal animation architecture
- Animation Blueprints: locomotion state machines and blend spaces.
- Linked Anim Layers: outfit/tool overlays without duplicating the base graph.
- Motion Warping: authored vaults, mantles, door entries and vehicle seats.
- Control Rig and IK: foot placement, hand contact and look-at corrections.
- Animation curves/gameplay tags: footsteps, dust, puddle ripples, camera response and interaction windows.
- Replicate high-level movement state and montage events; do not replicate every bone transform for ordinary locomotion.

## Variety without chaos
Blend 3–5 idle variants with deterministic per-NPC seeds and long cooldowns. Choose variants on state entry, never randomly every frame. Drive gait from speed, acceleration, turn rate, carried load and surface type. Give characters subtle stride-length, cadence, shoulder-sway and head-motion offsets. Use distance-based animation budgets: full updates nearby, reduced updates mid-distance, cheap poses far away.

## Free animation-source research and pilot results

- **KinemIQ Free Game Animations (35 CC0 clips):** the official FBX release contains 35 keyed clips on a 66-bone UE Manny-style source rig. The direct bone-name overlap with the Streetwear target is not a retarget compatibility score: the source uses names such as `pelvis` and `spine_01`, while the target uses `Hips` and `Spine`. The importer therefore uses explicit IK Rig chains and the UE IK Retargeter instead of assigning the source sequences directly.
- **Quaternius Universal Animation Library 2 Standard (CC0):** the free Standard archive was hash-verified, then Blender 4.5.18 inspected all 43 named actions. All 43 contain keyed motion; the GLB has a 65-bone humanoid rig and 650 F-curves per action (1,387,750 keyed values total). Sixteen source/target IK chain endpoint pairs were checked against the actual source and Streetwear bone names. The Unreal-ready animation-only FBX conversion, including the original CC0 licence and manifest, is published at [the UAL2 CC0 FBX release](https://github.com/Buxlx/-accra-streets/releases/tag/ual2-cc0-fbx-v1). The native setup downloads this pinned 43-clip pack and retargets it alongside KinemIQ; it does not put the third-party source archive in the repository.
- **Rokoko's free 16-file walk/run pack:** the official publisher describes full-body mocap recordings for game use. A Blender audit verified 16 keyed FBX files and identified two rig layouts: seven files use a 61-bone Rokoko rig with different naming, while nine Mixamo-layout files have 53 normalized bone names in common with the Streetwear rig. All require a proper import/retarget review; the seven Rokoko-layout files need their own IK Rig mapping. They are not silently forced onto the hero skeleton. Source: [Rokoko free mocap pack](https://www.rokoko.com/resources/rokoko-mocap-16-free-walk-and-run-cycle-animations).
- **Selection rule:** prefer real mocap for natural gait after a visual in-editor comparison; use the CC0 Quaternius/KinemIQ set for broad gameplay coverage. Clip counts and keyed curves prove that motion data exists, not that every movement is high quality. No paid credits or paid asset pack are required for these pilots.

## Runtime implementation committed
- `AAccraStreetNpcCharacter` provides a reusable replicated NPC base with AI possession and configurable visual/animation setup.
- `UAccraAvatarVariationComponent` supports configured skeletal-mesh/AnimBP style definitions, seeded material selection and weighted socket accessories.
- Appearance selection is routed to the owning server and the selected variant ID/seed replicate to clients.
- The player character exposes stamina fraction and sprint state for Animation Blueprints, and supports crouch as well as sprint.
- The native setup first imports the generated Streetwear FBX locomotion takes as a safe fallback. It then downloads and hash-verifies the official KinemIQ 35-animation CC0 FBX release and the Quaternius UAL2 Standard 43-animation CC0 FBX conversion. Both source sets are imported onto the shared Quaternius/Manny source skeleton, then batch-retargeted through the UE IK Retargeter onto the Streetwear skeleton. The source and target rigs use explicit, manually verified chain endpoints. The setup only replaces Config/DefaultGame.ini locomotion paths after all 78 target sequences have been created, saved and verified against the target Skeleton. Base idle/walk/jog/sprint remain KinemIQ; the UAL2 clips expand the available idle, combat, parkour, farming, carry and interaction set. The source archives are cached under Saved/ and are not duplicated into the public repository.
- Separate Blender audits compared free motion sources against the actual 69-bone Streetwear rig. Rokoko's 16-file pack has keyed motion in all 16 files; nine use a Mixamo-style rig with 53 normalized names in common and seven use a different 61-bone Rokoko rig. These are retarget candidates, not direct same-skeleton assignments. KinemIQ has 35 keyed CC0 animations on a 66-bone UE Manny-style rig; Quaternius UAL2 Standard has 43 keyed CC0 animations on a 65-bone rig from the same naming family. The UAL2 source/target chain endpoints are verified in CI. Audit workflows download official sources temporarily and publish JSON reports only.
- UAccraLocomotionAnimationComponent loads the verified retargeted sequence references and switches in-place idle/walk/jog/sprint sequences from measured character speed for both the player and NPCs. It also runs takeoff, airborne and landing one-shots from CharacterMovement falling state, then returns to the correct locomotion tier. CharacterMovement remains responsible for translation; the animation clips do not apply root motion.
- If the FBX import or a named take is unavailable, the component leaves the existing fallback animation path active rather than disabling the character.
- The current native runtime uses speed-based sequence selection, not a finished Animation Blueprint blend-space/state-machine graph. Additional start/stop, jump, turn, interaction, foot-IK and contextual layers remain separate animation work; do not describe those as complete.

## Mesh variety matrix
For each clothing and prop family target 3 silhouette variants, 4 material/colour variants, 2 wear states and 2 accessory combinations. Reuse UV layouts and material instances. Character customisation layers: body archetype within rig-safe bounds; head/hair; top/bottom/footwear/outerwear; accessories; parameterised colours and roughness; animation profile.

## Secondary motion
Use lightweight cloth only on hero pieces; bones or baked motion for crowds. Restrained hair motion. Vehicle suspension, wheel rotation, steering, brake dive and door motion are separate animation channels. Market parasols, hanging fabric, cables, palm fronds and loose signs respond to wind with bounded motion. Foot IK and contact FX adapt to kerbs, puddles and stairs.

## Surface-aware footstep response
- `UAccraFootstepSurfaceComponent` traces from left/right foot sockets on Animation Notify calls, reads the hit Physical Material, and broadcasts a Blueprint event with surface type, impact position and normal.
- Project surface types are reserved for asphalt, concrete, laterite, puddle, grass, metal and wood.
- Bind the delegate to surface-specific sound, Niagara dust/splash and camera response. Use separate audio variations and pitch/volume randomisation, but keep the footstep timing driven by the animation.
- Assign Physical Material assets to road, sidewalk, laterite, puddle and vegetation materials in Unreal. The C++ hook does not create those assets or audio clips.

## Mesh quality gates
Real-world centimetre scale, consistent pivots, clean normals, UVs, no accidental internal faces, sensible material slots, LODs or measured Nanite suitability, collision plan, and close-up plus gameplay-distance review.
