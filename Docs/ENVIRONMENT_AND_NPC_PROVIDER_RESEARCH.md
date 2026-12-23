# Accra Streets — environment and NPC provider research

Updated: 2026-12-23

## Executive decision

Keep the browser preview provider-neutral and local-first. Do not add a hosted weather API, paid sky asset, paid TTS/LLM, or remote runtime dependency to the playable path. The browser scene already owns its sky, fog, rain, wet road, puddles, wind, foliage response, water, lightning and day/night loop. The new work makes those systems climate-aware and makes NPC memory observation depend on plausible perception rather than broadcasting every event to everyone nearby.

The native project already contains an AccraWeatherDirectorComponent and replicated AccraWorldClockComponent with seasonal weighted weather selection. Preserve those as the authority for native world state. The weather director now exposes a Blueprint-readable FAccraClimateState (season/month, relative humidity, wind intensity, cloud coverage, fog density and precipitation intensity) so a level's sky, Niagara, foliage and wet-material controllers can consume the same seasonal/weather state on server and clients. This pass improves the browser implementation and documents native provider candidates; it does not silently replace the native weather foundation with an unverified third-party plugin. For Unreal Engine 5.8, evaluate source-available weather systems in a disposable test project before adopting one. Do not copy a UE 5.7 plugin into the shipping project without a 5.8 build test.

## Provider and architecture research

### Weather / environment

| Candidate | Findings | Decision |
|---|---|---|
| [Sky & Weather for Unreal Engine 5.8](https://deritu.itch.io/sky-and-weather-unreal) | The download page offers the plugin at $0/name-your-own-price; listing states UE 5.8, full C++ source, MIT licence, Niagara integration, day/night, cloud/fog, rain/storm/fog, wind MPC hooks, mobile effect budgets and automated tests. It ships no Niagara rain/splash assets, but includes an instanced-mesh fallback. | Best free UE 5.8 prototype candidate. Validate source, packaged build, mobile limitations and actual weather effects before integration. |
| [Weather Environment System](https://github.com/James-Joslin/WeatherEnvironmentSystem) | Standalone UE 5.7 plugin with world clock, astronomical sun/moon, landscape weather grid, moving fronts, local wind, precipitation and foliage material data. | Strong architecture reference; not yet a UE 5.8 compatibility claim. |
| [UE Global Environmental System](https://github.com/delebash/UE_GlobalEnvironmentalSystem) | Integrates weather, wind, foliage, water and props, but its README says Ultra Dynamic Sky is currently required. | Do not select as the no-cost baseline because the required sky dependency may be paid. Use its material/wind coupling ideas only. |
| [UE-WeatherFX](https://github.com/voidreamer/ue-weatherfx) | Procedural HLSL/material effects for rain drops, streaks and wet surfaces. | Inspect licence and shader integration before reuse; use as a reference for wetness response, not a dependency yet. |
| [Epic Virtual Shadow Maps](https://dev.epicgames.com/documentation/unreal-engine/virtual-shadow-maps-in-unreal-engine) | High-resolution dynamic shadows designed to work with Nanite, Lumen and World Partition, with caching and performance trade-offs. | Use quality tiers and profile on target hardware; do not enable expensive features indiscriminately for mobile. |
| [Epic Nanite Foliage](https://dev.epicgames.com/documentation/unreal-engine/nanite-foliage) | Dense animated foliage pipeline is documented as Experimental. | Do not make this a required shipping path yet. |

### NPC voice, cognition and memory

- Chasm remains the optional local-first candidate already wired to the browser adapter. Its bridge uses a single turn endpoint and supports text/audio input, incremental events and TTS output. It is experimental and AGPL-3.0; review the exact code and model/voice licences before bundling or distributing it. The adapter has not been end-to-end tested against a running Chasm service.
- GladeCore is a candidate Unreal on-device dialogue plugin with local LLM, persona data assets and optional speech input/output. Treat it as a prototype candidate only; verify its actual UE 5.8 build, source availability, licence and packaged runtime behaviour.
- Vox and llmrtc are alternatives for streaming speech, VAD, turn detection and barge-in. They add runtime/service complexity; keep them outside the required game path until a measured need exists.
- Use the deterministic game layer for movement, safety, quest and inventory mutations. A model may propose dialogue or high-level intent, but cannot execute an arbitrary action. Every action must pass an allowlist and authoritative game-state validation.
- Each resident must have a separate episodic memory, beliefs, relationships, emotional state, needs, routine, knowledge boundary and voice style. Consolidate low-value repetitive events; preserve salient experiences. Rumours remain uncertain and revisable.

## Implemented in the browser preview

### Climate-aware environment

- Added a seasonal Accra coastal climate profile for harmattan, major rains, minor rains and the coastal dry lull. It is a seasonal prior based on calendar month, not a live forecast.
- Seasonal humidity, baseline wind, haze and cloud cover now influence the environment.
- Wind gusts now combine slower prevailing variation, faster local gusts and a rain-strength contribution; foliage, water and rain particles continue to respond to the shared wind vector.
- Cloud opacity and haze now follow the climate profile and current rain state.
- Existing rain remains recycled particle geometry; existing wet road and puddle response remains parameter-driven. This avoids allocating thousands of new meshes every frame.

### Resident profiles and privacy

- Added stable resident IDs, temperament, values, voice-style descriptors, social boundaries, knowledge scope and explicit memory policy to the existing 54 resident profiles.
- The optional Chasm turn payload now receives those same persona boundaries plus the resident's current routine activity, alongside that resident's own recent memories. This is still an adapter contract; it has not been end-to-end tested against a live Chasm service.
- Added a provider-neutral accra-streets.npc-manifest.v1 export through window.__ACCRA_DEBUG__.npcProviderManifest(). It includes identity, role, persona, routine, opening dialogue, memory boundary and an empty world-action allowlist. It deliberately does not claim to be a Chasm-native character-card format.
- Added a static, importable 54-resident source manifest at Database/npc-provider-manifest.json. It carries stable keys, the same deterministic persona fields, routine waypoints, per-resident memory policy and an empty world-action list; the runtime debug export remains available for QA.
- World events are no longer indiscriminately copied to every resident within 20 metres. A resident must be within the visual witness range, in a forward awareness cone and have an unobstructed segment to the player; very close events may still be heard within a shorter acoustic radius.
- Closed doors and building/wall colliders block visual witnessing. A debug visibility helper is exposed for regression checks.
- The policy remains: private conversations do not become shared district knowledge. Rumours need an explicit source/propagation event; no omniscient NPC memory.

## Verification gates

1. Verify manifest count equals 54 and every resident has a stable unique key, role, routine, voice descriptor, memory policy and empty action allowlist.
2. Test witness visibility against clear space, a wall blocker, a closed door, an open door and the close-range acoustic exception.
3. Confirm seasonal profiles select the expected month buckets and rain raises wind/cloud response without creating per-frame allocations.
4. Test Chrome/Edge desktop and Android Chrome at low, medium and high device tiers. Track frame time, draw calls, texture memory and input latency while weather is active.
5. For UE 5.8, build the Sky & Weather candidate in a separate sample project, then test Windows packaging, target hardware, roof blocking, wet surfaces, foliage wind, day/night transitions and save/load.
6. Test Chasm with a local profile, local models, loopback CORS, typed turn, mic turn, audio streaming, interruption, reconnect and deterministic fallback. Do not claim it works until these tests pass.
7. Do not enable any model-generated world action until a strict server/game-side validator exists.

## Known limitations

- The browser environment is procedural and climate-informed, not a meteorological simulation or a live weather feed.
- The new resident manifest is a provider-neutral export; it does not assert a vendor-specific profile schema.
- Witness filtering uses the existing 2D collider bounds and a simplified forward cone, not full 3D vision, hearing propagation or occlusion materials.
- Browser voice and optional Chasm remain device/service dependent. No paid provider or generation credits were used.
- The UE 5.8 weather director now exposes a climate-state API, but this update has not been compiled in Unreal or wired to live level sky/Niagara/material actors. The third-party weather plugin candidates remain unbundled; the browser preview is the end-to-end implemented target.
