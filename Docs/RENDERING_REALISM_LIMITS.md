# Rendering realism: browser and Unreal limits

## The honest target

A browser build cannot literally inherit Unreal Engine 5's Nanite, Lumen, Virtual Shadow Maps or TSR. The browser preview currently uses Three.js 0.160 and WebGL 2. The goal is to get the strongest stable image on the hardware actually running the page, not to pretend WebGL has unlimited GPU memory or film-rendering time.

WebGPU is the next renderer path worth evaluating. Three.js documents its WebGPU renderer as a modern WebGPU backend with a WebGL 2 fallback, but adopting it requires a coordinated Three.js version and loader migration plus real device coverage. This branch keeps the existing r160 WebGL path stable rather than swapping rendering backends blindly.

## What has been upgraded in the browser

- Procedural equirectangular image-based lighting is assigned to the scene environment so roughness and metalness respond to a coherent outdoor lighting source. Three.js recommends environment maps for MeshStandardMaterial.
- The main directional shadow map is now higher resolution and follows the player in a texel-snapped 72 m region. This spends shadow texels near the playable action instead of distributing them over the entire district.
- A soft radial contact shadow helps keep the player visually grounded when dynamic shadow quality is reduced.
- Window and shop glass use a MeshPhysicalMaterial with restrained transmission and clearcoat; this is intentionally subtle to avoid making every pane look like a mirror.
- A separate six-archetype residential kit is generated from Blender: colonial veranda, tropical modernist, Mediterranean villa, brutalist loft, Japanese-influenced and minimalist courtyard. It carries packed albedo, roughness and micro-height textures plus UCX collision hulls; the browser loader hides the collision meshes and registers their bounds with player movement.
- Surface DataTextures use anisotropic filtering within the actual GPU limit.
- The player can switch between Auto, Cinematic, High, Balanced and Performance rendering modes. Auto uses frame-time feedback to adjust render scale; manual modes lock the chosen quality budget.
- Rendering diagnostics expose WebGL2 support, texture limit, anisotropy, render scale, shadow map size, draw calls, triangles, geometry and texture counts.

## Browser limits and the ways around them

1. **No unlimited geometry.** Use authored LODs, instancing for repeated props and pedestrians, merged static architecture where objects do not need independent interaction, and distance-based streaming. Keep high-detail hero assets near the camera.
2. **No Nanite equivalent in this WebGL build.** Use mesh LODs, impostors/HLOD-like distant representations, compressed GLB assets, and visible-distance budgets. Do not ship film-resolution meshes to every phone.
3. **No Lumen equivalent in this WebGL build.** Use image-based lighting, baked lightmaps/AO for static interiors, carefully budgeted dynamic key lights, contact shadows and reflection probes/environment maps. Reserve dynamic lighting for what changes.
4. **No free high-resolution shadowing.** A player-centred shadow frustum, texel snapping and adaptive quality focus the best shadow detail where the player can notice it.
5. **GPU limits differ.** Query WebGL capabilities at runtime, use anisotropy only up to the reported device maximum, and adapt render scale to frame time. Never assume a desktop GPU budget on mobile.
6. **Streaming is essential.** Load nearby buildings and detailed NPCs first; use low-cost distant proxies, compressed textures and progressive asset loading. Avoid loading every interior and high-detail actor into the active scene.
7. **Measure rather than hallucinate.** Track frame time, draw calls, triangles, texture memory proxies and loading failures on real desktop and mobile browsers. A 60 FPS label is not a benchmark; the browser test and actual device profile are the evidence.

## Unreal Engine 5.8 high-fidelity path

The native Unreal project already enables Lumen GI/reflections, Nanite, Virtual Shadow Maps, virtual textures and texture streaming. The configuration now supplies four scalability levels for view distance, shadows, Lumen GI, reflections, TSR, textures, effects, foliage and post-processing.

For high-end Windows hardware, the intended route is:
- Nanite on supported static architecture and high-detail environment meshes.
- Lumen GI and reflections with hardware ray tracing only on compatible SM6 hardware; otherwise use the software tracing path and profile it.
- Virtual Shadow Maps for Nanite-compatible high-resolution dynamic shadows.
- TSR for quality upsampling from a lower internal resolution.
- World Partition with streaming cells and HLODs for a district-scale open world; HLODs are generated from the actual level and cannot be enabled by a config file alone.
- The native setup script imports the generated residential FBX into `/Game/Accra/Architecture` and places it in the UE preview with blocking collision. The Blender FBX is authored in metric units and includes UCX hulls.
- GPU/CPU profiling before increasing view distance, foliage density, shadow cost or NPC counts.

For mobile, use the Android profile and a separate simplified lighting/geometry budget. Lumen and Nanite are not a realistic universal mobile baseline. The browser build and Unreal native build are different renderers with different feature sets; matching their art direction is possible, but identical frame output is not.

## Validation still required

The new settings must be opened and profiled in the installed Unreal Engine 5.8 editor and on representative hardware. GitHub's browser checks validate the web preview, not Unreal shader compilation, Nanite support, Lumen quality, Android packaging or a native build. No native Unreal build is claimed by this document.
