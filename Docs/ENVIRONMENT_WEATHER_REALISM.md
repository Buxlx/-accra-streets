# Accra Streets — Environmental and Weather Realism

Research and implementation record — 23 December 2026.

## Design target

The environment should read as a warm, coastal West African city rather than a generic temperate open-world map. Weather needs to change the lighting, sky, air, surfaces, vegetation and movement cues together. The browser build must stay light enough for desktop and Android-class devices; the Unreal build can use a higher-quality renderer when a real UE project is available.

## Accra climate references

- Ghana Meteorological Agency's *State of the Climate in Ghana 2023* describes the southern sector's bimodal rainfall pattern, the main rainy season, the minor season and the dry Harmattan period. The national report is the primary climate reference: https://www.meteo.gov.gh/documents/4835/State_of_the_climate_Ghana_2023.pdf
- Ghana EPA's Greater Accra Air Quality Management Plan describes the Harmattan's dry north-easterly winds and dust transport into Greater Accra: https://www.epa.gov/system/files/documents/2026-03/greater-accra-region-air-quality-management-plan-25-sept-2018.pdf
- An Accra/GAMA environmental study describes the coastal setting, humidity, warm temperatures and dusty Harmattan winds: https://bmjopen.bmj.com/content/10/8/e035798
- Accra flood-risk research notes the two rainfall maxima, the August lull, low annual rainfall relative to much of Ghana, and how urbanisation increases runoff where drainage is poor: https://www.mdpi.com/2624-795x/5/3/38

The implementation uses broad seasonal tendencies rather than pretending that every day follows a fixed calendar. The current UTC month selects a climate baseline; the player's R control still triggers a manual shower.

## Provider and technology review

| Option | Evidence and strengths | Decision |
|---|---|---|
| [Sky & Weather for UE 5.8](https://deritu.itch.io/sky-and-weather-unreal) | Name-your-own-price; MIT source; C++ plugin, editor tools and automation tests. Its documented system includes deterministic day/night, clear/cloudy/rain/storm/fog states, precipitation, lightning/thunder, wind, water ripples and per-hardware effect budgets. | Best UE 5.8 candidate to evaluate first, subject to downloading the source, checking the exact package and building it in the actual project. Not silently bundled. |
| [Weather Environment System](https://github.com/James-Joslin/WeatherEnvironmentSystem) | Open GitHub source with a world clock, weather grid/fronts, local wind, precipitation, volumetric-cloud controls and foliage material data. Its README identifies UE 5.7. | Useful architecture/reference; do not assume UE 5.8 compatibility without compiling and testing. Review its licence before shipping. |
| [UE-WeatherFX](https://github.com/voidreamer/ue-weatherfx) | MIT procedural HLSL/material examples for rain ripples, wet surfaces, streaks and snow effects. | Good source for individual material functions, not a complete weather simulation. Adapt selectively after a visual/performance test. |
| [Global Environmental System](https://github.com/delebash/UE_GlobalEnvironmentalSystem) | Integrates weather, wind, foliage, water and wet materials, but the documented setup requires Ultra Dynamic Sky. | Not selected: its required dependency conflicts with the project's free-first constraint. |
| Browser-native Three.js weather | No provider account, external runtime or paid API; can share one wind/weather state across rain, foliage, dust and water. | Selected for the browser preview. Low-cost procedural visuals are preferable to downloading a large weather framework for a static web build. |

## Environment art and ambience providers

| Provider | What it offers | Licence / trade-off | Project decision |
|---|---|---|---|
| [Poly Haven](https://polyhaven.com/) | HDRIs, scanned PBR textures and 3D models suitable for lighting, materials and environmental dressing. | CC0; no attribution required, commercial use and redistribution are permitted. | Preferred source for selected high-value environment assets. Use 1K–2K textures/HDRIs for the browser and reserve larger assets for UE. |
| [ambientCG](https://ambientcg.com/) | PBR surface materials, HDRIs and models. | CC0; raw assets may be included in games and commercial projects. | Preferred for road, concrete, plaster, paving and weathered surface maps when procedural materials are not enough. |
| [Sonniss GDC 2026 Game Audio Bundle](https://gdc.sonniss.com/) | 7.47GB+ of sound effects from professional libraries; includes a broad range of environmental sound material. | Royalty-free for commercial projects under its 2026 licence; no attribution required. Raw sound effects may not be redistributed as a standalone sound library. | Strong source for selected rain, wind, coastal, market, traffic and interior ambience. Do not bundle the full archive; select, edit and compress only sounds actually used in the game. |
| [Kenney assets](https://kenney.nl/assets) | Broad game-ready 2D/3D props and UI packs. | Most packs are CC0; check each pack's licence page. | Useful for placeholder props and UI, not the target high-fidelity hero environment. |

No asset pack or audio archive has been downloaded into the repository as part of this pass. The weather implementation is self-contained; asset adoption should be selective and measured so the web build does not balloon.

## Browser implementation shipped

The browser preview's weather/environment layer now includes:

1. **Season-aware Accra atmosphere.** The current UTC month selects Harmattan (December–February), major-rain tendency (March–July), minor-rain tendency (September–November), or the coastal dry-lull baseline (August). These are climate cues, not a claim of live meteorological forecasting.
2. **Harmattan air.** Dry-season haze receives a warmer dust tint and higher density, with a slightly longer atmospheric visibility falloff. Rain suppresses the dust/humidity particle layer.
3. **Moving cloud banks.** Seven low-cost, shared-geometry cloud clusters drift with the same wind vector used by foliage and rain. A shared transparent material keeps the cost bounded.
4. **Wind-driven showers.** Existing pooled rain particles now drift laterally with the wind as they fall, rather than falling perfectly vertically. They are recycled around the player to avoid an expanding particle field.
5. **Wet-road response and impacts.** The existing wet-road overlay and puddle set blend in gradually and dry after rain; pooled ring splashes are recycled at ground contact rather than creating one mesh per raindrop. The base road material remains present underneath.
6. **Storm flashes.** Rain can produce brief, infrequent ambient lightning pulses. This is intentionally a lightweight visual approximation; no thunder audio is claimed.
7. **Unified weather response and telemetry.** Wind continues to affect foliage, hair, water and rain direction; nearby pedestrians pace slightly more cautiously during showers. The debug state reports the seasonal profile, rain, wetness, puddles, splash pool, haze, cloud opacity, gust strength, wind vector and lightning.
8. **No external dependency.** No live weather API, paid provider, paid asset pack or generated-media credit is required. Existing rain toggle remains available on keyboard and touch controls.

## Performance approach

- Rain uses the existing fixed particle pool (220 mobile / 520 desktop); positions are updated in-place.
- Cloud puffs share one geometry and one material; no per-frame geometry allocation.
- Weather transitions use damping, not abrupt material/lighting changes.
- Weather effects are additive overlays; the road's base material remains intact.
- No per-particle physics, runtime fluid simulation, volumetric cloud raymarching or remote weather request is introduced.
- Existing adaptive render-quality controls remain the primary mobile performance guard.

## Unreal Engine 5.8 implementation

The branch does contain an Unreal project: AccraStreets.uproject declares EngineAssociation 5.8. Inspection also found an existing replicated world clock and weather director, so the native route was extended in the project rather than replaced with a third-party plugin.

- The native weather director now derives a simulated climate month from the world-clock day index (December start by default; 30 game days per climate month) and adjusts the weighted probabilities for DustHaze, Rain, Thunderstorm, CoastalMist and Clear according to Accra's Harmattan, major-rain, minor-rain and August lull tendencies.
- The native preview world now subscribes to the replicated world-clock weather event. Clear, coastal mist, dust haze, rain and thunderstorms drive different fog density/colour, sunlight and ambient-light settings.
- Rain particles now drift with the selected wind vector. A small instanced puddle set fades in/out with a wetness value; the road material darkens gradually during rain and dries slowly afterward.
- The native changes are project-owned C++ and use built-in Unreal classes. No third-party plugin, paid asset, external weather service or generation credit was added.

The researched UE 5.8 Sky & Weather plugin remains a candidate for a later controlled comparison, not a dependency. The project-owned system is preferable until the plugin is built in this exact project and shown to improve visual quality or authoring time without adding runtime cost.

## Known limits and next integration gates

- The browser cloud bank is stylised geometry, not volumetric cloud rendering. The rain and lightning are visual approximations, not a meteorological simulation.
- The browser build does not yet have layered rain/wind/market/coastal ambience audio, roof-aware precipitation, drain flow, street flooding, traffic response to slick roads, NPC shelter-seeking, or layered coastal/market/rain ambience audio. Those should be added as separate, testable systems rather than hidden inside the weather toggle.
- Seasonal baseline is selected from the UTC month. It is not connected to live GMet forecasts and should not be presented as today's real weather.
- Native C++ changes are committed, but they have not yet been compiled or run inside Unreal Editor 5.8 in this environment. Source-level inspection is not a substitute for a UBT build and packaged Windows/Android tests.
- Before using Sky & Weather in a packaged game, verify the downloaded source, its MIT licence text, plugin build, platform support and interaction with the project's world clock, water and existing lighting. Keep one authoritative weather state for multiplayer later.

## Verification checklist

- [x] Source-level implementation added to Preview/index.html.
- [x] Climate profile and provider rationale documented.
- [x] JavaScript source parse check for the new cloud/weather and pooled-splash path.\n- [ ] Browser smoke test for the new cloud/weather path.
- [ ] Desktop and Android performance check while raining.
- [ ] Visual check at dawn, midday, dusk and night.
- [x] Native UE 5.8 weather director and preview-world source integration committed.\n- [ ] Unreal 5.8 compile/package test in the installed editor.
