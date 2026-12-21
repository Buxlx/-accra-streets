# Coastal Neo-Realism — production art standard

This document turns the visual direction into reviewable production rules. It is intentionally stricter than a mood board: assets must hold up at street level, in motion, in harsh sun, in deep shade and after rain.

## Visual target

**Grounded cinematic realism with Accra's coastal atmosphere.** The city should feel observed rather than decorated. The strongest identity comes from architecture, street layout, light, material ageing, utility infrastructure, vegetation and human-scale use—not from saturating everything orange or adding random clutter.

### Colour script
- Sun: warm neutral white, slightly golden late-afternoon rim; never a permanent orange filter.
- Sky fill: humid blue-grey with soft coastal haze.
- Shade: deep teal/blue-green, retaining detail and natural skin tones.
- Laterite: localised terracotta at verges, repairs, bare earth and construction edges.
- Night practicals: sodium amber, fluorescent cool-white and occasional LED spill. No blanket cyberpunk neon.
- Paint: chalk cream, faded coral, cobalt, teal, muted mustard; colour is patchy and sun-aged.

## Material response targets

| Surface | Roughness intent | Detail language |
|---|---:|---|
| Chalk plaster | 0.78–0.94 | fine sand grain, patch repairs, water streaks, hairline cracks |
| Painted masonry | 0.65–0.88 | faded pigment, uneven repaint boundaries, chipped corners |
| Galvanised steel | 0.42–0.72 | directional scratches, oxidised fasteners, rain marks |
| Dark rubber | 0.78–0.96 | dusty sidewalls, scuffed tread, soft edge highlights |
| Road asphalt | 0.82–0.98 | aggregate breakup, tyre polish, tar patches, shallow potholes |
| Shop glass | 0.12–0.28 | tint, imperfect reflections, dust around frame edges |
| Timber | 0.62–0.9 | sun bleaching, hand wear, darkened joints |
| Wet surfaces | 0.08–0.28 | roughness breakup; reflections must follow local light sources |

Use real-world scale for all procedural texture coordinates. Noise must not read as generic marble or camouflage. Avoid uniform grunge overlays.

## Geometry and modelling rules

- Silhouette first: rooflines, balcony depths, awning profiles, window proportions and street furniture must read at 20–40 metres.
- Bevel only exposed edges. Avoid the toy-like all-edges-rounded look.
- Break long facades into construction bays with different repairs, paint histories and shopfronts.
- Windows need recess depth, frames, glazing, security bars and believable sill thickness.
- Roller shutters need individual slats and bottom rails; awnings need cloth tension, seams and slight sag.
- Cables need believable sag, attachment points, insulators and varied thickness. Never make them perfectly parallel decorative stripes.
- Vehicles need correct wheel scale, wheel arches, glass thickness, cabin volume, lights, mirrors, door seams, bumpers and readable interior silhouettes.
- Keep pivots, collision and naming consistent with the asset pipeline.

## Street dressing logic

Every prop must have a reason to be where it is:
- crates near a shop delivery edge;
- stools and tools at a repair bay;
- water containers near a residence or kiosk;
- bins and drain grates along service edges;
- laundry and plants on balconies;
- signage aligned to the shop it identifies;
- tyre stacks beside a mechanic, not randomly scattered.

Create multiple wear states for repeated props. Do not duplicate identical objects in obvious rows.

## Camera and lighting review

Review each hero asset in four states:
1. Tropical midday: high contrast, hard sun, readable contact shadows.
2. Late afternoon: warm directional light, cool humid sky fill.
3. Overcast/rain: softened contrast, wetness localised to exposed surfaces and ground.
4. Night: motivated practical lighting, believable exposure and readable dark values.

The keyframe camera should be at human eye height or a plausible elevated street-observer position. Avoid extreme wide-angle distortion. Preserve material colour and skin tone.

## Quality gates

- No untextured primitive blockouts in hero shots.
- No obvious floating props, intersecting meshes, z-fighting or impossible cable paths.
- No fake 8K claim: texture size is selected by measured camera distance and memory budget.
- Hero assets must include close-up and gameplay-distance reviews.
- At least one real-time performance profile is required before claiming the scene is game-ready.
- Mobile gets a separate material, shadow, foliage and draw-distance budget.
- All fictional businesses, route boards and character names use original names, not copied local private identities.

## Current generated work and honest status

The procedural district generator now adds weathered PBR breakup, shutter slats, fictional shop lettering, security bars, balcony laundry, asphalt repairs, shallow rain pools, runoff stains and a 1920x1080 late-afternoon preview render.

A separate fictional trotro generator adds a detailed exterior, wheel assemblies, glass, grille, lighting, roof rack, cabin seats, dashboard and fictional livery.

These scripts are authored but their newest revision still needs a successful hosted Blender run and visual inspection. The earlier hosted run proved Blender installation and script launch, then failed because the GLB exporter could not import NumPy. The workflow now installs `python3-numpy`; the updated build has not yet been confirmed successful.
