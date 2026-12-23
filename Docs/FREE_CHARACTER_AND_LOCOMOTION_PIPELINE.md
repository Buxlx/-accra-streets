# Accra Streets — Free Character & Locomotion Pipeline Research

Research date: 2026-12-23
Target: Unreal Engine 5.8 + Three.js browser preview; PC and Android-class mobile hardware.
Budget constraint: free tools and assets first; verify the licence of every downloaded asset.

## Recommended production stack

| Need | Preferred source/tool | Why | Important limitation |
|---|---|---|---|
| Hero / named story characters | Epic MetaHuman | High-end skin, face, hair and body rig; integrated UE workflow | Best native UE path; browser needs a separately optimised export/LOD workflow. Verify current export compatibility and licence before pipeline automation. |
| Procedural NPC base meshes | MakeHuman + MPFB for Blender | Free/open-source authoring; core graphical assets are CC0, including closed-source game use | Base appearance needs art direction, clothing, hair, texturing and optimisation to avoid generic mannequin results. |
| Auto-rigging | Reallusion AccuRIG | Free humanoid auto-rigging for suitable A/T-pose meshes | Validate skeleton mapping, finger bones, skin weights and export on each source mesh. |
| First-pass motion library | Adobe Mixamo | Free humanoid auto-rig and royalty-free animation use in commercial games per Adobe FAQ | Humanoid only; retargeting and animation cleanup still needed. Save downloaded assets locally. |
| Extra locomotion coverage | Blender Moveset Free extension | 55 procedural humanoid actions including walk/run/sprint, backward, sidestep, jumps, landings and dodge; exports baked actions | Check add-on and per-output terms/version; quality is a starting point, not a substitute for authored motion polish. |
| Community scans / special NPCs | Sketchfab downloadable models | Large library; useful for distinctive scanned people, creatures and props | Check each asset's exact licence. Prefer CC0; CC BY needs attribution; avoid NC/ND for editable commercial game assets. |
| Supplementary static assets | Mint CC0 library | GLB with embedded PBR textures and CC0 rights | Many humans are static meshes around 20k triangles; they need rigging and are not automatically game-ready. Generated custom models require paid credits. |

## Source links and licence references

- MetaHuman licence: https://www.metahuman.com/license
- Epic digital-human workflow: https://www.unrealengine.com/explainers/digital-humans/how-do-you-create-a-digital-human
- MakeHuman asset licence: https://static.makehumancommunity.org/about/license.html
- MPFB free/CC0 FAQ: https://static.makehumancommunity.org/mpfb/faq/is_it_really_free.html
- AccuRIG: https://actorcore.reallusion.com/static-page/auto-rig/pre_page/accurig/accurig.html
- AccuRIG free vs advanced comparison: https://www.reallusion.com/auto-rig/accurig/default.html
- Adobe Mixamo FAQ/licence: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html
- Blender Moveset Free: https://extensions.blender.org/add-ons/moveset/
- Sketchfab licence filter guide: https://www.sketchfab.com/blogs/community/refine-downloadable-model-searches-with-new-license-filters/
- Sketchfab Download API licensing: https://sketchfab.com/developers/download-api/guidelines
- Mint CC0 realistic humans: https://mint.gg/free-3d-realistic-human-models

## Locomotion design requirements

1. Drive animation selection/blending from actual velocity, acceleration, direction and grounded state, not only a binary walk/run switch.
2. Separate acceleration, braking, reversal and air-control tuning. The character should build speed, carry momentum, plant on stops and turn without skating.
3. Use distinct idle, start, walk, jog, sprint, backward, left/right strafe, pivot, jump take-off, rise, fall, soft/hard landing and dodge clips.
4. Use animation cross-fades and stride-rate matching; avoid changing playback rate so far that foot cadence becomes visibly unnatural.
5. Keep jump physics and animation coordinated: coyote time, jump buffering, variable jump height, gravity, apex pose, falling pose and landing recovery.
6. Add foot placement/IK and pelvis compensation on uneven terrain in the native Unreal pipeline. In the browser, use a light-weight foot-grounding approximation only if it does not destabilise the current physics.
7. Camera feedback should be restrained: spring follow, small acceleration/landing response, collision-aware boom and no excessive shake.
8. Preserve a deterministic collision/movement authority. Root motion should be reserved for authored special actions unless it can be reconciled with collision and network prediction.

## Unreal implementation direction

- Use a locomotion Blend Space driven by speed and movement direction; use an Animation Blueprint state machine for grounded/airborne transitions.
- Use Stride Warping / Pose Warping where supported by the selected UE 5.8 setup to reduce foot sliding across variable speeds.
- Use root motion selectively for attacks, dodges and authored traversal; keep ordinary locomotion driven by Character Movement for predictable collision and future multiplayer.
- Add foot IK, turn-in-place and start/stop animations after the core locomotion graph is stable.

Epic documentation:
- Locomotion and blending: https://dev.epicgames.com/documentation/unreal-engine/locomotion-based-blending-in-unreal-engine
- Pose Warping / stride warping: https://dev.epicgames.com/documentation/unreal-engine/pose-warping-in-unreal-engine
- Character Movement Component: https://dev.epicgames.com/documentation/en-us/unreal-engine/movement-components
- Root Motion: https://dev.epicgames.com/documentation/en-us/unreal-engine/root-motion-in-unreal-engine

## Browser/mobile performance rules

- Keep one high-quality hero rig; use reduced skeletons and texture sizes for distant NPCs.
- Use LODs, texture atlases/material consolidation, compressed GLB assets and animation clip reuse.
- Avoid loading many unique 4K character textures or many independent high-bone-count rigs on mobile.
- Validate on a real mid-range Android phone, not only desktop emulation.
- Keep the Three.js preview's GLB pipeline separate from MetaHuman's native UE assets; do not assume every MetaHuman export can be used directly in the browser.

## Current implementation note

The browser preview now has a first HUD/locomotion refinement pass:
- More legible interaction panel and clearer touch-control surfaces.
- Movement state/speed and sprint-energy readout.
- Higher walk/sprint target speeds, smoother ground acceleration/braking, slightly stronger jump arc and refined camera follow.

This is a first tuning pass only. It is not proof that every animation clip, foot plant, jump landing or Android performance case has passed QA. Further work must use the browser smoke tests and device checks before claiming completion.


## Ara3D baseline assessment (important)

The existing browser preview already uses **Ara3D**, pinned in code to `ara3d@0.30.0`. Do not replace it blindly.

Current Ara3D documentation describes a free/open-source Three.js character generator with 78 presets, 261 animations, CC0 MakeHuman-derived characters, CMU motion-capture-derived animation data, facial expressions and lip-sync; its library is MIT-licensed. It can also rig user-supplied GLB models and retarget Mixamo/mocap clips. This makes it a strong baseline, not a low-quality placeholder.

Official references:
- https://www.npmjs.com/package/ara3d
- https://ara3dgen.com/developers/
- https://ara3dgen.com/docs/library/
- https://ara3dgen.com/docs/rigging/
- https://github.com/olatunde85/3d-gen

### What can actually exceed Ara3D?

- **MetaHuman** is the clearest step up for close-up hero and named story characters in Unreal: higher-end digital-human skin/face/hair workflows. It is not a direct browser replacement; maintain a separately optimised GLB/browser representation.
- **Scanned human assets** from Sketchfab and curated libraries can offer more individual realism than procedural Ara presets, but the quality, skeleton, texture budget and licence vary per asset. Paprika3D lists a curated subset of rigged/animated GLB characters under CC BY 4.0; attribution is mandatory.
- **MakeHuman/MPFB** is not a fidelity upgrade over Ara's underlying character source; it is a way to author and customise additional bodies locally.
- **AccuRIG + Mixamo** are pipeline complements for rigging and motion, not higher-fidelity character generators.
- **Mint CC0** is useful for fast static supplementary assets, but its listed realistic humans are generally ~20k triangles and unrigged; it is not a hero-character upgrade.

Decision: retain Ara3D for the scalable browser crowd and existing playable pipeline; prototype a MetaHuman hero in UE 5.8 and a small curated scanned-character set for close-up NPC/story roles. Compare actual exports in-game before adopting. Do not claim a provider is better based on marketing screenshots alone.


### Additional Three.js-ready character source

- Paprika3D character catalogue: https://paprika3d.com/docs/models/characters
- Paprika3D rigged characters: https://paprika3d.com/docs/models/rigged-characters
- Paprika3D animated characters: https://paprika3d.com/docs/models/animated-characters

Paprika3D documents a large GLB catalogue with meshopt compression, explicit triangle/file-size/author/licence metadata and a curated subset of animated/rigged characters. The catalogue is predominantly CC BY 4.0, so keep a per-asset attribution manifest and do not bulk-import without checking each model's author and licence. It is a practical source for a small number of distinctive close-up residents and special characters, not an automatic wholesale replacement for Ara's shared crowd rigs.

### Locomotion API finding

Ara's `locomotion()` blends idle, walk and run based on metres per second. Its documented default blend thresholds are approximately 1.5 m/s for walk and 3.7 m/s for run, with speed changes smoothed over about 0.25 seconds. The library also exposes dedicated jump-start, in-air jump, jump-land, fall, dodge and stumble clips. The game should use the locomotion controller for grounded travel and explicit one-shot/looping clips for airborne/landing states; avoid simply increasing run playback rate indefinitely. Reference: https://ara3dgen.com/docs/library/ and https://ara3dgen.com/docs/animations/.


## Free browser locomotion implementation — 2026-12-23

The latest browser pass keeps the existing Ara3D character pipeline and improves the playable controller without introducing paid assets or generation credits:

- Sprint is now a forward-moving action rather than a speed toggle while standing or strafing.
- Sprint requires a small stamina reserve to start, drains at a controlled rate, and has a short recovery delay before stamina regenerates.
- Stamina regenerates more slowly while moving and faster while resting, avoiding instant refill exploits while making the resource usable.
- Movement HUD now distinguishes jumping, falling, sprinting, fast run, jog and walk; the stamina caption reports recovery state and percentage.
- Jump input buffering is slightly more forgiving and coyote time is extended modestly, without changing the collision authority.
- Three accidental literal backslash-n sequences in the HUD stylesheet were converted to real line breaks so the following selectors parse normally.

These are code-level improvements, not a claim that the game has passed full human playtesting. The current repository workflow lookup returned no push-triggered runs for the implementation commit, so browser/mobile QA still needs a live run and device validation.
