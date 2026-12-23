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


## Reassessment: replacing Ara3D as the quality ceiling (2026-12-23)

Ara3D should not be treated as the final visual target. It remains a useful procedural fallback, but it is not the best route to high-fidelity close-up humans. The research supports a two-tier character pipeline:

### Character quality

1. **Unreal hero characters: MetaHuman.** This is the strongest free high-fidelity option for the native Unreal 5.8 build. Epic states MetaHuman is included under the standard Unreal license and can be used in other engines/software. MetaHumans arrive with body and face rigs, share a retarget-friendly rig, and support LODs. High-end strand hair and full fidelity still need expensive hardware; use scalable LODs and groom/card hair for lower-end targets. The browser version should use a separately optimized export, not a full MetaHuman groom/face rig.
2. **Procedural custom/NPC characters: MakeHuman + MPFB2 in Blender.** MPFB is a free/open-source human generator with parametric body editing, automatic rigs, IK/FK, procedural skin/eye materials and an asset library. It gives a more controllable base for a diverse cast than relying on a single procedural character preset system. It still needs deliberate art direction, clothing, hair, face variation, texture work and LOD baking to reach a polished game standard.
3. **Curated scanned/artist-made humans:** use only assets whose individual license permits the intended use. Avoid assuming that a platform's "free" label means every model is CC0 or that a model is rigged.

### Motion and animation providers

- **KinemIQ free pack:** 35 CC0 humanoid clips (including sprint, crouch, jump take-off/air/landing, hit reactions and get-up) on a shared 66-bone humanoid rig, with GLB and FBX exports. The broader 460-clip library is mixed-license: 175 CC0, 170 CC BY 4.0 and 115 CC BY 3.0. Do not label all 460 clips CC0; preserve attribution for the CC BY clips.
- **Quaternius Universal Animation Library:** 120+ CC0 animations, eight-direction locomotion, sprint, crawl, swim, sit and combat/emotes; includes root-motion and in-place exports. The page distinguishes a free portion from the full source kit, so only use the clearly free download unless the license/price changes.
- **Rokoko free mocap:** the 263-asset pack is explicitly offered for games/commercial use and exports to Mixamo, Unreal Engine and HumanIK skeletons at 30 FPS. Its 16 free walk/run clips are a focused, higher-value locomotion starting point. Rokoko Studio Starter is free, but AI video/text motion export allowances are limited; do not plan around unlimited paid features.
- **Vinish.Dev motion source:** the two GLB mannequins include 36 clips on a 65-bone Mixamo-named rig; the model is CC BY 4.0 and requires credit. The source is a mannequin, not a replacement hero character. Its clean common rig makes it a practical free retargeting source for compatible existing avatars.

### Implemented browser motion upgrade

The browser preview now attempts to load the Vinish.Dev rigged motion source and retarget compatible clips onto the selected player avatar using Three.js SkeletonUtils.retargetClip. It checks for a compatible humanoid bone map and refuses to apply clips when fewer than 20 target bones match, preserving the existing authored clips rather than corrupting an incompatible rig. Supported clips include Jump, Walk Backward, Sneak, Wave, Talk, Punch, Kick, Block, Hit Reaction, Pick Up and Dance when present in the source.

The authored locomotion state now blends Idle, Walk and Run by speed instead of snapping between a single clip. Jump uses a one-shot clip when the compatible retarget is available. The controller also has a lower jump impulse and stronger gravity for a shorter, more grounded jump arc, softer horizontal braking, and turn response that eases as speed rises. These are code changes; they still require a live browser test to confirm the external GLB loads with the host's CORS policy and that the current player skeleton passes the runtime compatibility check.

### Production decision

- Native UE: MetaHuman for the hero; MPFB2/MakeHuman and curated licensed assets for the NPC roster; Rokoko/Quaternius/KinemIQ motion retargeted with UE IK Retargeter.
- Browser: optimized GLB exports with baked PBR textures, reduced bone counts, mesh LODs and shared skeletons; use the free motion sources above and keep the crowd budget low.
- Keep Ara3D only as a fallback while the new character pipeline is built and validated. Do not call it the quality target.


### Research references and required credits

- MetaHuman license: https://www.metahuman.com/license
- MPFB2 project and feature overview: https://static.makehumancommunity.org/mpfb/about.html
- KinemIQ 35-clip CC0 repository and license: https://github.com/Kinemiq/free-game-animations
- KinemIQ full 460-clip library and per-source license breakdown: https://kinemiq.itch.io/free-game-animations
- Quaternius Universal Animation Library: https://quaternius.com/packs/universalanimationlibrary.html
- Rokoko 263 free mocap pack: https://www.rokoko.com/resources/download-263-rokoko-motion-capture-assets
- Rokoko 16 free walk/run cycles: https://www.rokoko.com/resources/rokoko-mocap-16-free-walk-and-run-cycle-animations
- Vinish.Dev character animation source: https://vinish.dev/free-3d-models/character-animations

The currently integrated browser motion source requires this credit in the game's credits/about screen: **"Mannequin Man" by vinish.dev (https://vinish.dev/free-3d-models/), CC BY 4.0.** The mannequin is used as a motion source only; it is not presented as the final player character.


### UE 5.8-specific MetaHuman notes

MetaHuman Creator is now native to Unreal Engine 5.6+, so the old browser Creator is not the route to start with; Epic retired the web app on 5 November 2026. For this project, use the MetaHuman Creator plugin and Core Data inside the existing Unreal Engine 5.8 installation. UE 5.8 also has MetaHuman 5.8 improvements and the MetaHuman Crowds workflow, but the latter should be profiled carefully before using it on lower-end hardware. MetaHuman Creator has substantial hardware requirements, so author the hero on the strongest available machine and ship lower-cost LODs/materials for the game.

- UE 5.8 MetaHuman Creator prerequisites: https://dev.epicgames.com/documentation/metahuman/getting-started-with-metahuman-creator
- MetaHuman 5.8 release: https://www.metahuman.com/news/metahuman-5-8-is-now-available
- MetaHuman Creator web retirement notice: https://dev.epicgames.com/documentation/ar-ar/metahuman/metahuman-creator-overview?application_version=5.0-5.5


## Environmental realism providers and integration plan — 2026-12-23

The target is a believable coastal Accra neighbourhood, not a generic European city kit or a uniformly stylised tropical scene. Keep the procedural district layout and local street logic, then replace the weakest repeated surfaces, vegetation and close-up props with curated source assets.

### Provider shortlist (free-first; verify each downloaded pack)

| Provider | Best use in Accra Streets | Licence / limitation | Integration decision |
|---|---|---|---|
| [Poly Haven](https://polyhaven.com/) | Photoreal PBR asphalt, concrete, plaster, painted metal, roof materials; coastal/overcast/sunset HDRIs; scanned rocks and props | Site states its models, textures and HDRIs are CC0; no attribution required. High-resolution downloads can be too heavy for mobile without resizing/compression. | **Primary quality source** for hero surfaces, selected props and lighting references. |
| [ambientCG](https://ambientcg.com/) | PBR surfaces for weathered plaster, paving, asphalt, sand, soil, rust, concrete and roof tiles; HDRIs | Assets are CC0, including commercial use. Pick sensible 1K/2K variants for mobile; do not ship source 8K maps by default. | **Primary surface library**; bake/tile carefully and compress for web. |
| [Quaternius](https://quaternius.com/) | Trees, shrubs, rocks, grass and environmental set dressing | Individual packs state their licence; the 60+ Ultimate Stylized Nature pack is CC0, while the larger Nature MegaKit page says only a portion is completely free. The look is stylised, not photoreal. | Use free CC0 items for distant silhouettes, prototypes and foliage variety; do not make the stylised pack the close-up visual target. |
| [Kenney](https://kenney.nl/assets) | Modular road pieces, street furniture, signs, barriers, utility props and simple vegetation | Individual asset packs include licence files; many are CC0. Some bundles are paid even though many individual packs are free. | Use selected free CC0 packs for collision-safe utility props and blockout, then art-direct materials to match the district. |
| [Sketchfab downloadable models](https://sketchfab.com/features/free-3d-models) | Distinctive market goods, kiosks, fishing/coastal objects, street clutter, rare hero props and scanned details | Each model has its own licence and author; filter for downloadable CC0 or CC BY, reject NC/ND for the commercial/editable pipeline, and retain required attribution. | Curated asset-by-asset only; never bulk import based on thumbnail quality. |
| [Paprika3D](https://paprika3d.com/docs/models) | GLB props and selected rigged/animated models for the browser build | Catalogue metadata includes file size, triangle count, author and licence; many items are CC BY 4.0, so attribution is mandatory. | Useful secondary GLB source; select only assets that pass rig, visual and licence checks. |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Road hierarchy, block footprints, intersections and geographic plausibility | ODbL attribution and share-alike obligations apply to database use; it is not a ready-made 3D asset pack and does not grant rights to every photographed building/logo. | Reference geometry only if needed; preserve attribution and assess ODbL obligations before distributing derived databases. |

### Visual direction for the district

- **Architecture:** keep the existing mixed-use compound/shopfront system, but make material response and facade wear less repetitive: faded paint, salt and humidity staining near the coast, patched render, exposed blockwork, varied louvre windows, security grilles, shade canopies, rooftop tanks, wiring and practical drainage.
- **Ground:** use scanned PBR sets for asphalt, concrete paving, sandy verges, compacted soil, painted kerbs and weathered plaster. Add localised roughness variation and wetness rather than applying a global glossy filter.
- **Vegetation:** mix coconut palms with broadleaf shade trees, scrub and planted courtyards. Palms should not be the only tree type. Use wind-driven crown motion, restrained leaf density and distance-based LODs.
- **Coastal atmosphere:** use a high-quality overcast/bright-sun HDRI as a lighting reference, a warm humid haze, distant sea/sky colour, wind variation and a proper rain-to-dry transition. Avoid heavy permanent fog.
- **Street life:** favour practical Accra details—market shade, crates, water containers, utility poles, cables, drains, kiosks, trotro stop furniture, shop shutters and lived-in balconies—over generic western street props.
- **Sound layer (next pass):** gather separately licensed CC0/CC BY ambience for coastal wind, distant traffic, market murmur, birds, rain on metal roofs and trotro engines. Store author, source URL and licence for every non-CC0 clip.

### Browser and Unreal delivery rules

1. Download the source asset once, keep its original licence/readme and record it in an asset manifest before editing.
2. For Three.js, prefer GLB with embedded, compressed textures; use Meshopt/Draco where supported, KTX2/Basis textures, shared materials, instancing, and distance-based LOD. Avoid runtime-loading large HDR/8K maps on mobile.
3. For Unreal 5.8, import the source mesh/FBX and PBR maps into a separate environment source folder; create Nanite/high-detail variants only for appropriate static meshes, with conventional LOD/collision for mobile and moving objects.
4. Use simple collision proxies for buildings, curbs, drains and props. Visual mesh detail must never become a reason to weaken player collision.
5. Never hotlink third-party assets at runtime as a substitute for shipping them. External providers are research and download sources, not guaranteed uptime dependencies.
6. Keep CC0 assets and attribution-required assets separated in the manifest. CC BY assets need author, title, source link, licence version and a note of modifications.

### Implemented in the browser preview in this pass

- Added eight low-poly curved-frond coastal palms and 42 instanced scrub clumps to break up the repeated spherical tree crowns and bare district edges.
- Added a rain-responsive road sheen and 14 shallow puddle overlays. Wetness fades in and dries gradually rather than switching the surface instantly.
- Added a low-density moving humidity/dust layer that is reduced during rain and at night.
- Extended the environment debug state to report vegetation, wetness, puddles and haze counts.
- Protected the wet-road, puddle, haze and instanced scrub objects from the static-environment batching pass.

These are a first procedural atmosphere pass, not a final photoreal asset import. No paid credits or paid downloads were used. The next asset import should prioritise 2K Poly Haven/ambientCG road and plaster materials plus a small, hand-picked set of real coastal vegetation and Accra-specific props. Do not claim provider assets have been imported until the actual files are committed and the browser/Unreal builds are tested.

### Environmental QA gates

- Confirm clear weather has no visible wet-road sheen; rain produces a controlled sheen/puddle response; clearing rain dries the surfaces without a hard pop.
- Confirm palms and foliage sway subtly, not like flexible rubber; check silhouettes against the sky and avoid blocking narrow walkways.
- Check for z-fighting on road patches, puddles and the wet-road overlay.
- Compare AUTO/BALANCED/PERFORMANCE on desktop and a real mid-range Android device; monitor draw calls, triangles, texture memory, frame time and loading time.
- Test the same environment assets in the browser and Unreal 5.8; do not assume identical material response across engines.
- Keep the debug report and screenshots with the commit; no QA pass is complete until the live preview has actually loaded and these checks have been run.


### First curated material and lighting candidates

- [Asphalt 01 — Poly Haven](https://polyhaven.com/a/asphalt_01): worn, dirty coarse road aggregate; use 1K/2K diffuse, normal (GL) and roughness maps first. CC0.
- [Concrete Wall 008 — Poly Haven](https://polyhaven.com/a/concrete_wall_008): chipped, stained bare plaster/cement; good candidate for compound walls and service alleys. CC0.
- [Worn Asphalt — Poly Haven](https://polyhaven.com/a/worn_asphalt): coarse outdoor asphalt with leaf litter and fine road debris; useful for verge/parking patches, not necessarily the main carriageway. CC0.
- [Urban Street 01 — Poly Haven](https://polyhaven.com/a/urban_street_01): use as a soft-overcast lighting/reference HDRI only. It depicts London, so do not copy its buildings, cars or street identity into Accra Streets. CC0.
- [Ultimate Stylized Nature Pack — Quaternius](https://quaternius.com/packs/ultimatestylizednature.html): 60+ free CC0 nature assets with texture/normal maps; suitable for distant silhouettes and prototype variation, but visibly stylised.
- [Stylized Nature MegaKit — Quaternius](https://quaternius.com/packs/stylizednaturemegakit.html): 116 listed models, but only a portion is completely free; never assume the whole MegaKit download is free.

These are researched candidates, not files already committed to the game. A later import must include the selected resolution, map set, source licence and measured file size in the asset manifest.


## NPC voice, conversation and persistent-memory pipeline — 2026-12-23

### Provider research and selection

| Provider / project | What it provides | Licence / cost posture | Decision for Accra Streets |
|---|---|---|---|
| [Chasm](https://github.com/chasmlol/chasm) | Local-first agentic NPC backend: LLM dialogue, per-character TTS, STT, witness events, personal journals, relationships, world state, actions and save-aware memory. HTTP API includes `POST /api/game/v1/turn`; NDJSON can carry speech deltas and audio chunks. | Repository is AGPL-3.0 and explicitly experimental. Local models avoid per-turn cloud API charges, but need local model downloads and sufficient CPU/GPU/RAM. | **Primary optional browser AI provider.** A thin adapter now targets its documented local endpoint. It is opt-in and disabled until the player starts Chasm and loads a compatible Accra Streets profile. |
| [GladeCore](https://docs.gladecore.com/files/FAQ) | On-device Unreal NPC conversations, data-asset personas/lore, local LLM and optional speech I/O. One model instance can serve many NPCs sequentially. | Documentation describes offline/no-per-call-cost use; verify plugin distribution and licence before shipping. Model redistribution has separate licence obligations. | **Native UE 5.8 candidate**, not yet integrated. Evaluate the plugin/API and packaged build before selecting it over a project-owned runtime. |
| [Vox](https://github.com/eleven-am/vox) | Self-hosted STT/TTS service with VAD, turn detection, WebRTC/WebSocket/gRPC, streaming, interruption/barge-in and model adapters. | Open-source local runtime; each selected speech model has its own licence and hardware requirements. | Strong **voice transport alternative** if Chasm's bundled audio pipeline is too heavy or unsuitable. |
| [llmrtc](https://github.com/llmrtc/llmrtc) | TypeScript real-time voice/vision SDK, WebRTC, multi-provider LLMs, streaming STT/TTS and tool calls; includes local LM Studio/Ollama, Faster Whisper and Piper options. | Open-source SDK; selected providers/models may still have separate fees/licences. Requires a Node 20+ backend and native WebRTC dependencies. | **Alternative web voice gateway**, not a dependency for the static preview. |
| [Hugging Face speech-to-speech](https://github.com/huggingface/speech-to-speech) | Modular VAD, streaming STT, LLM and TTS with local and hosted backends, including Faster Whisper, Parakeet, Qwen3-TTS and Kokoro. | Open-source project; model licences vary by model. | Good **research and native/server pipeline** if we later own the speech service. |
| [Mnemos](https://github.com/anthony-maio/mnemos) | Neuroscience-inspired memory modules: surprisal filtering, mutable/reconsolidated RAG, affective retrieval, consolidation and associative activation. | Open-source Python library; storage options include SQLite and Qdrant. | **Memory design reference**. Do not add a Python/vector database dependency to every browser client; implement compact local memory first. |

Research references: Chasm's API/architecture and save-aware personal journals are described in its repository and bridge guide; the bridge guide specifies the one-call streaming turn contract and speech endpoints. GladeCore documents its local model and shared inference instance. Vox and llmrtc document streaming voice, VAD and interruption support. Mnemos describes memory consolidation and affective retrieval. See the linked project documentation above.

### What was implemented in the browser build

1. **Free-form player dialogue.** A resident conversation now accepts typed messages, not only fixed dialogue choices. It classifies common intent groups (gratitude, apology, hostility, family, work, weather, neighbourhood, folklore, memory, personal questions and help) and responds using that resident's role, interests, goals, relationship and emotional state.
2. **Voice input.** When the local Chasm brain is enabled, push-to-talk captures microphone PCM in the browser, encodes 16 kHz mono WAV and sends it to the loopback Chasm turn endpoint for its configured STT model. Recording stops on the second press or after 12 seconds. Without Chasm, the control falls back to browser Web Speech recognition with an English (Ghana) locale hint; browser/OS support varies. Typing remains available.
3. **NPC speech output.** A player-controlled voice toggle uses browser speech synthesis. It selects an available English voice and varies rate/pitch by resident. This is a free fallback, **not** a cloned, individually recorded voice; voice inventory and accent quality are controlled by the device/browser.
4. **Optional local generative brain.** The conversation panel can check `http://127.0.0.1:7341/health` and, when Chasm is running, send turns to `/api/game/v1/turn`. The request includes stable resident ID, role/persona, current district, day/night, player reputation/health, quest states and recent witnessed events. NDJSON speech deltas and audio chunks are consumed incrementally. If the local service is absent or errors, the built-in dialogue continues to work.
5. **Persistent personal memory.** Player statements, NPC replies, topic recurrence, relationship changes and world events are stored in each resident's existing local save record. The browser fallback retrieves relevant recent memories with a small relevance/importance/recency score instead of blindly replaying the last three events. Existing emotional reflection and social relationship graphs remain active.
6. **Debug telemetry.** `window.__ACCRA_DEBUG__.npcDialogueState()` reports local-brain connection, voice/mic capability, active resident, topic history and last player/NPC exchange.

### Memory model: keep the NPC's own perspective

The target design is not a global chat transcript shared by every resident. Every resident has a separate identity and memory boundary:

- **Episodic memory:** what this particular resident witnessed, heard or did, with time, location, importance and emotional effect.
- **Semantic beliefs:** cautious/trusting impressions, remembered facts, rumours and knowledge about the player/world. Beliefs can be revised; an old impression must not become an unquestionable fact.
- **Relationship memory:** player trust plus resident-to-resident friendship, colleague and rivalry links.
- **Affective state:** fear, anger, stress, curiosity, respect and confidence influence dialogue and proximity behaviour.
- **Intent and routine:** needs, schedules and goals determine what the resident is trying to do when not speaking.
- **Consolidation:** repeated low-value events should be compressed into a stable summary; unusual, consequential or emotionally salient events remain as individual episodes. Memory must have a cap and a decay/relevance policy.
- **Witness filtering:** only residents close enough and with line-of-sight/awareness should store an event. A resident cannot know a private conversation or an event that happened across the district.
- **Save continuity:** memory and relationships must be saved with player progress and restored with the same save branch. Future backend save/load integration must prevent discarded timelines from leaking memories.

### Interaction realism rules

- NPC dialogue must be grounded in current game state, personal knowledge, their job, time of day, mood and relationship. Never invent completed quests, inventory transfers or world changes.
- LLM-generated actions must be parsed into a strict allowlist and validated against range, collision, quest state, inventory, cooldown and authority before execution. A dialogue model must never directly mutate arbitrary game state.
- NPCs should interrupt, pause, resume and leave conversations when a threat, customer, work task or urgent need occurs. Use deterministic behavior trees/utility scoring for movement and safety; use the LLM for dialogue and high-level intent, not frame-by-frame movement.
- Voice should use sentence streaming, voice activity detection, end-of-turn detection and barge-in. Stop playback when the player interrupts, leaves range, starts combat or closes the conversation.
- Give each NPC a distinct voice only from licensed synthetic voices or recordings with explicit performer consent. Do not clone real people without permission.
- Keep captions on by default, offer a text-only path, and never make voice required for a quest.
- Do not send raw microphone recordings to a remote provider by default. The local Chasm microphone path sends captured WAV only to 127.0.0.1. The optional browser Web Speech fallback may use browser-vendor speech services depending on the browser/OS; review that platform's privacy behaviour before using it. Browser speech synthesis is device-local.

### Important implementation limits

- The built-in browser responder is a deterministic, memory-aware fallback—not an LLM and not unrestricted natural-language understanding. It handles the listed intent classes and keeps the game playable offline, but it cannot reliably answer arbitrary questions.
- The Chasm text and local-microphone adapters are implemented but have **not** been runtime-tested against a running Chasm service. It requires the player/developer to install and start Chasm, download/select compatible local models, create/load a game profile containing these 54 residents and their lore, and permit browser access to the loopback API (CORS/secure-context policy may require configuration).
- Chasm is AGPL-3.0 and experimental. Before bundling or distributing it with the game, review its licence obligations and profile/model licences. Keep it an optional external service unless those obligations are deliberately accepted.
- Browser SpeechRecognition availability, microphone permission, English-Ghana support and speech voice selection vary by browser and operating system. Do not promise a particular accent or cloned voice.
- No paid voice provider, hosted LLM or generation credits are used by this implementation.

### Next integration gates

1. Build and test an Accra Streets Chasm profile for all 54 named residents, including unique character cards, local lore, voice mapping and action allowlists.
2. Test the loopback CORS/health/turn contract in the actual hosted preview and a local development server. Confirm one typed turn, one spoken turn, audio interruption, reconnect and fallback.
3. Add a microphone-permission and device test matrix for Chrome/Edge desktop and Android Chrome; confirm caption timing and keyboard/touch access.
4. Test memory isolation: resident A must not recall resident B's private conversation; witness radius and line-of-sight must gate observations; save/load must restore the right memories.
5. Add an action validator before enabling generated actions. No model-proposed inventory, quest, combat or movement action should execute until the deterministic game layer validates it.
6. For Unreal 5.8, prototype GladeCore versus a project-owned local runtime; test packaged Windows and target hardware, model RAM/VRAM, response latency, STT language support and licence requirements before choosing.


## Animation realism research and implementation — 2026-12-23

### Research conclusions

- Three.js AnimationMixer supports concurrent actions, effective weights, time scaling and cross-fades. Its animation system is appropriate for a browser locomotion state machine, provided the game drives weights from measured movement rather than arbitrary button states.
  - https://threejs.org/manual/en/animation-system.html
  - https://threejs.org/docs/pages/AnimationMixer.html
- Unreal Engine 5.8 IK Retargeter transfers animation across different skeletons and proportions. Pelvis Motion, pose alignment and IK goals are important for preserving stride and foot/hand contacts.
  - https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8
  - https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-ik-rig
- A larger clip library alone does not guarantee natural animation. The runtime must blend idle/walk/run by actual speed, scale cycle rate to travel speed, and layer restrained body response for turning, acceleration, braking and airborne motion.

### Implications for Accra Streets

1. Player locomotion should be driven by measured velocity and grounded state. Idle/walk/run transitions need smooth weights; backward movement and jump/fall/land actions remain distinct.
2. The animation layer must tolerate different GLB skeleton naming conventions. Bone-name normalization is necessary for procedural secondary motion to work on Mixamo-prefixed rigs as well as unprefixed rigs.
3. NPCs must not all walk in place. Their idle/walk/run blend must follow each resident's actual velocity, with near residents receiving detailed skinned animation and distant residents retaining the inexpensive instanced representation.
4. Keep the detailed animation budget limited to the existing nearby crowd cap. Do not create one high-cost full-body simulation for every resident.
5. The same animation source assets can be evaluated for Unreal 5.8, but browser retargeting and Unreal IK Retargeter assets are separate pipelines; do not claim that a browser GLB is already configured as a UE retargeted animation set.

### Implemented in Preview/index.html

- Nearby streamed NPCs now prepare idle, walk and run actions together and blend their effective weights using each resident's live velocity. Stationary residents settle into idle; walkers and runners transition without the previous one-clip-for-everyone behaviour.
- NPC walk/run playback rate is adjusted against movement speed.
- Player gait phase now scales continuously with horizontal speed rather than using only a binary sprint flag.
- Player procedural pose lookup now normalizes Mixamo-style bone prefixes, so the existing shoulder, spine, hips and head response can work with more common GLB naming variants.
- Player upper-body response now includes smoothed turn lean and braking anticipation, layered over the authored animation pose.
- No new paid asset generation or paid animation downloads were used.

### Verification still required

- Confirm the actual four player GLBs contain the expected idle/walk/run/jump clips and that the free motion retargeter maps enough bones on each preset. A matching bone count is not proof of correct joint orientation.
- Run the browser smoke suite for idle → walk → sprint → stop, backward movement, jump → fall → land, and NPC idle/walk/run transitions.
- Inspect feet for sliding, foot penetration, floating, knee popping and root-motion double translation on desktop and Android.
- Validate representative rigs in Unreal Engine 5.8 with IK Rig/IK Retargeter, pelvis motion and foot IK. No UE project asset has been created or verified by this browser-only pass.


### Additional free motion-capture asset research

- **KinemIQ / Universal Animation Library export:** the 35-clip CC0 pack includes a 66-bone, 30 FPS humanoid rig and GLB + FBX archives. It is the preferred next browser/native shared baseline because it covers locomotion, jump phases, dodge/roll and basic combat on one skeleton. Sources: https://github.com/Kinemiq/free-game-animations and https://huggingface.co/datasets/Kinemiq/free-game-animations
- **Rokoko free mocap:** 16 walk/run cycles, 10 everyday idles, 13 fight clips and other free packs are available as 30 FPS FBX with Mixamo skeleton variants. These are strong quality candidates for more varied walk styles and combat, but every downloaded file must retain its source/credit and commercial-use terms. Sources: https://www.rokoko.com/resources/rokoko-mocap-16-free-walk-and-run-cycle-animations and https://www.rokoko.com/resources/rokoko-mocap-10-free-everyday-idle-animations
- **Adobe Mixamo:** Adobe's FAQ states the service and its character/animation use are free for personal, commercial and non-profit projects; its library is humanoid-only. Source: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html

The KinemIQ archive was identified and its CC0 licence and advertised file contents were checked, but the archive bytes could not be retrieved into the repository in this execution environment. Therefore it has **not** been imported into the game and no runtime dependency or placeholder asset path was added. The controller changes above use existing bundled clips and the current free motion fallback. The KinemIQ GLB archive (2.22 MB) is a concrete candidate for the next actual asset import; after retrieval, inspect its archive manifest and per-clip names before mapping it to player actions. For Unreal 5.8, prefer its FBX archive and build IK Rig/IK Retargeter assets against the chosen hero skeleton.
