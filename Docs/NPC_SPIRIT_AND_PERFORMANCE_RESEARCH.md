# NPC, Spirit Art and Runtime Performance Research

## Mission scope
Build a distinctive, believable population and supernatural bestiary for TIDEMARK / Accra Streets, then make the crowd scale without turning browser or Unreal builds into a slideshow. No paid model credits or paid asset packs are part of this plan.

## Existing implementation audit
- The browser scene creates 54 resident anchors and uses instanced batches for torso, head, hair, arms, legs, shoes and accessories. This is a useful draw-call foundation, but shared capsule/sphere body parts still produce generic crowd silhouettes. Material colour variation is not model variety.
- The procedural vendor model is skinned and exported as GLB/FBX; Sasabonsam has a humanoid skeleton and Idle, Walk, Attack and Flinch clips.
- Sasabonsam is currently one creature identity. More spirits should not be created by simply tinting it.
- Browser code already has dynamic pixel-ratio scaling, mobile shadow fallback, optional desktop SSAO/bloom, frame-time sampling and render statistics. These are foundations, not proof of 60 FPS.
- Latest coastal district export/validation and corrected UAL1 rig audit passed.

## Character art direction

### Civilian NPCs: silhouette-first, not palette-only
Build authored body archetypes and modular clothing/accessories. Keep coherent TIDEMARK material response but avoid making every resident look alike.

1. Everyday civilian — varied proportions, natural shoulders/hips, face shape, hairline and gait; cotton, denim, knit and worn footwear.
2. Market/service worker — practical apron, layered pockets, work shoes, head-covering options and believable hand-held props.
3. Student/creative — backpacks, headphones, notebooks, experimental layering and asymmetrical garments.
4. Mechanic/transport worker — coveralls, reflective wear, oil-stained fabric, tool pouches and robust footwear.
5. Coastal worker — weathered outer layers, sun protection, rope/fabric details and salt wear.
6. Visitor/professional — wider fashion and architectural-cultural influences; avoid one uniform regional stereotype.

Each archetype needs a distinct silhouette, not only a different shirt colour. Keep facial proportions natural; avoid oversized eyes, plastic skin, waxy roughness, perfectly clean clothing and identical hair caps.

### Spirit bestiary: distinct material and motion grammar
- Sasabonsam — existing arboreal predator; preserve bark, root, keratin and moss material language. Improve locomotion with weight, anticipation, contact and recovery; no floating foot sliding.
- Tide/brine apparition — translucent layered membranes, salt crust, wet mineral surfaces, slow buoyant drift and delayed tendril response. Do not make the whole body emissive.
- Wind/dust presence — narrow torn silhouette, cloth-like ribbons, particulate wake and abrupt directional changes. Keep a restrained particle budget.
- Threshold/copper guardian — asymmetrical carved/oxidised surfaces, heavy grounded movement and precise head/hand gestures; emissive accents only at focal points.

Spirit concepts are original game creatures inspired by coastal atmosphere and folklore research, not claims of canonical depictions. Keep names and visual motifs distinct from protected contemporary character IP.

## Free source research and licensing
- Quaternius Universal Base Characters: official page lists humanoid rigs, animation-friendly topology, FBX/OBJ/Blend/glTF, 11.5k triangles and CC0. The official page also says only a portion of the kit is completely free; do not assume all source files or all six characters are free. Verify the exact downloadable tier and files before committing them. https://quaternius.com/packs/universalbasecharacters.html
- MakeHuman / MPFB: core graphics assets are stated to be CC0 and may be used/modified without attribution; source code has separate GPL/AGPL terms. This is a strong realistic-human base candidate, but its pipeline must be tested in Blender and UE 5.8 before adoption. https://www.makehumancommunity.org/about/license.html
- Quaternius UAL2: previously audited as CC0, with 43 keyed clips and 16 valid IK retarget chain endpoints for the hero rig. Use it as an animation source, not as a replacement for custom NPC modelling.
- Rokoko free walk/run pack: previously audited; 9 of 16 clips had strong overlap with the hero skeleton. Use only after rig-specific retarget review.
- Do not import assets with unclear licenses, scrape marketplace previews, or check in a downloaded pack until the exact asset license is verified.

## Character production gates
1. Model in Blender with clean real-world scale, silhouette readability at 10–30 metres, coherent facial planes, separate material regions and no disconnected floating parts.
2. Humanoids: one consistent UE mannequin-compatible skeleton family; validate pelvis/spine/neck/head, clavicles, upper/lower arms, hands, thighs/calves/feet. Retarget with IK Rig/IK Retargeter. Finger chains are optional only when the source has them.
3. Spirits: bespoke skeletons are acceptable; keep deformation zones deliberate and add secondary motion through curves/Control Rig or runtime components rather than dozens of simulated bones.
4. Deliver LOD0/LOD1/LOD2, sensible screen-size transitions, simplified collision, packed textures and no render-only cameras/floors in runtime files.
5. Validate GLB/FBX import, material slots, skeleton, animation tracks, bounds, collision and texture references. Review front/side/back and in-motion before calling production-ready.
6. The existing instanced crowd fallback is for distance/low-end rendering, not final hero/NPC visuals.

## Runtime performance research

### Unreal Engine 5.8 desktop
- Profile first with Unreal Insights and stat commands; separate Game Thread, Render Thread, RHI and GPU costs. Use stat unit, stat gpu, stat anim, stat scenerendering and trace captures where supported.
- Use Nanite selectively for static environment meshes, not as a blanket solution for skinned characters. Use LODs for skeletal meshes and foliage.
- Use Lumen and Virtual Shadow Maps only where target GPU headroom supports them; compare baked/static lighting and conventional shadow maps for cheaper tiers.
- Enable Animation Budget Allocator for crowds only after testing the actual UE 5.8 plugin/API setup. It throttles skeletal mesh animation work based on significance and budget; it does not reduce AI/pathfinding costs by itself.
- Use significance tiers: player/near conversational NPC full updates; nearby visible NPCs reduced update frequency; distant residents low-rate schedule/state updates; off-screen crowds simplified or pooled.
- Avoid per-NPC Tick for schedule checks. Use a shared timer/manager and staggered updates. Do not replicate every skeletal bone or transform every frame.

### Android / constrained devices
- Establish a real target device matrix. Galaxy A42 is a useful lower/mid-tier reference, not a guarantee for all Android devices.
- Use mobile forward rendering, conservative dynamic shadows, baked lighting, reduced material layers, smaller texture pools, mesh LODs, instancing and limited transparent particles.
- Do not assume desktop Lumen is available or performant on mobile. Keep a mobile-specific lighting path.
- Set separate budgets for characters, shadows, post effects, particles, texture memory and draw calls. Reduce expensive features in a controlled order when frame time rises.

### Browser preview
- Three.js/WebGL is separate from Unreal. Nanite/Lumen settings do not carry over.
- Keep instancing for repeated low-detail crowd silhouettes, but replace near-field residents with a small pool of real rigged models and fade/swap by distance to avoid 54 expensive independent skeletal rigs.
- Use Meshopt-compressed GLB, texture atlases, shared materials, LODs, frustum/distance culling and asynchronous asset loading. Avoid per-frame allocations and repeated geometry/material creation.
- Keep player and close conversational NPCs at full animation quality. Update distant crowd motion at lower cadence and interpolate. Use deterministic schedule state rather than ticking every resident at full rate.
- Dynamic resolution should react to sustained frame-time pressure with hysteresis. Do not use a fabricated initial FPS value; show a warming-up state until measured samples exist.
- Optional SSAO, bloom, planar reflections and volumetric effects must be disabled on mobile and enabled on desktop only when sustained frame-time headroom is demonstrated.

## Acceptance gates
- Browser: 60-second warm-up + 120-second representative run; record average, p90 and p99 frame time, 1% low, draw calls, triangles, texture count and memory; repeat on desktop and Android. 60 FPS is a target, not a pass unless measured.
- Unreal: packaged Development build on target hardware; capture Unreal Insights and GPU timings in the same crowd/traffic/weather scenario.
- Compare baseline and optimized builds with identical camera path, NPC count, resolution, weather and quality tier.
- Pass only when p90 frame time and p99 stutters improve without unacceptable visual/animation regressions.
- Keep a regression report artifact per run; no smooth or 60 FPS claim from static code checks alone.

## Immediate implementation order
1. Keep existing 54 residents as distant instanced fallback; do not inflate live skeletal mesh count.
2. Introduce genuinely different rigged near-field NPC archetypes and a model registry with validated skeleton/LOD metadata.
3. Add at least two new spirit silhouettes beyond Sasabonsam, each with its own rig/motion grammar and restrained VFX.
4. Replace near-field crowd placeholders through pooled actor/model swaps; preserve schedules, conversations and identity state independently of render meshes.
5. Instrument browser and UE 5.8 builds, profile on target hardware, then tune based on the bottleneck.


## Engine documentation cross-checks

- Unreal Insights is the primary frame-by-frame telemetry source; pair it with stat commands for quick on-device triage. Android captures should be correlated with device-side Perfetto traces where possible. https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-in-unreal-engine
- Epic's profiling overview explicitly separates CPU, GPU, memory and bandwidth costs; optimize the measured bottleneck rather than lowering every quality setting together. https://dev.epicgames.com/documentation/unreal-engine/introduction-to-performance-profiling-and-configuration-in-unreal-engine
- Skeletal Mesh LODs can reduce geometry and even bone counts; per-platform default LODs help scale the same character across PC and memory-constrained devices. https://dev.epicgames.com/documentation/en-us/unreal-engine/per-platform-lods
- Nanite can support skeletal meshes, but its current limitations include no Morph Target deformation support. Therefore, do not blindly enable Nanite on face-morph NPCs or assume it replaces skeletal LODs. Use it selectively and profile. https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine
- Mobile Forward is the compatibility-oriented baseline and suits precomputed lighting; Mobile Deferred can be more efficient for some dynamic-light/material-heavy scenes. Choose by measured device and lighting mix, not a universal rule. https://dev.epicgames.com/documentation/en-us/unreal-engine/mobile-rendering-and-shading-modes-for-unreal-engine

## Implemented in this pass

- Added Tools/blender/generate_npc_variants.py. It derives three separately exportable rigged NPC models from the validated project humanoid base: Market Courier, Night Mechanic and Campus Creative. It authors Idle, Walk and Run actions for each rig and keeps distinct outfit/accessory palettes.
- Updated the browser crowd registry to stream those three models. Resident identity, schedules and conversation state remain in the existing game data; the model is a replaceable presentation layer. Material variation now covers actual Skin-prefixed materials and hair materials, not only shirts and trousers.
- Added Tools/blender/generate_tidemark_spirits.py for two original 3D spirit silhouettes: Tide Wraith (salt/brine membranes, sea-glass focal points and trailing tendrils) and Copper Guardian (heavy asymmetrical shell plates, oxidised metal and mineral stone).
- The browser loads the new spirits only when night is active and the player approaches their encounter areas. This avoids downloading and retaining those models during ordinary daytime exploration.
- Added adaptive crowd detail selection: mobile uses two nearby rigged residents normally and falls to one under sustained frame-time pressure; desktop uses six, then four, then two as p90/smoothed frame time worsens.
- The performance HUD now shows WARMING UP until real frame samples exist. Static audit checks crowd instancing, distance gating, adaptive detail budget, mobile shadow/post-FX policy, Meshopt loading, render telemetry and the actual NPC/spirit asset paths.
- CI now checks the three NPC GLBs for valid GLB headers, a humanoid skin, JOINTS/WEIGHTS and Idle/Walk/Run clips; it checks the spirit GLBs for real mesh/material content. These are export gates, not a substitute for UE 5.8 import, visual review or device profiling.
