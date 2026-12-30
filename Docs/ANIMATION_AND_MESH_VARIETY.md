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

## Runtime implementation committed
- `AAccraStreetNpcCharacter` provides a reusable replicated NPC base with AI possession and configurable visual/animation setup.
- `UAccraAvatarVariationComponent` supports configured skeletal-mesh/AnimBP style definitions, seeded material selection and weighted socket accessories.
- Appearance selection is routed to the owning server and the selected variant ID/seed replicate to clients.
- The player character exposes stamina fraction and sprint state for Animation Blueprints, and supports crouch as well as sprint.
- The native setup first imports the generated Streetwear FBX locomotion takes as a safe fallback. It then downloads the official KinemIQ 35-animation CC0 FBX release, verifies its SHA-256, imports its UE Manny-style source rig, creates source/target IK Rigs and an IK Retargeter, and batch-retargets the full pack onto the Streetwear skeleton. It only replaces Config/DefaultGame.ini locomotion paths after all 35 target sequences have been created and verified against the target Skeleton. The chosen runtime set is relaxed idle, forward walk, jog and sprint. The source pack is cached under Saved/ and is not duplicated into the public repository.
- A separate audit compared free motion sources against the actual 69-bone Streetwear rig. Rokoko's free 16-clip pack has keyed motion in all 16 files, but only 9 Mixamo clips directly overlap 53/69 target bones; the other 7 use a different naming/layout and are not force-imported. KinemIQ's CC0 pack has 35 keyed animations on a 66-bone UE Manny-style rig, so it is handled through UE's IK Retargeter rather than direct skeleton assignment. The audit workflows download official sources temporarily and publish only JSON reports.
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
