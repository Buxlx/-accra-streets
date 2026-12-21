# Accra Streets — Coastal Neo-Realism

## North star

Accra Streets should feel like a real, contemporary West African coastal city that players can recognise by its light, materials, density and rhythm—not a generic open-world city with Ghanaian props pasted on. The visual target is **Coastal Neo-Realism**: physically grounded, high-fidelity rendering with a restrained, authored colour identity and expressive lived-in detail.

The city is fictionalised. Use original business names, signage, landmarks and character names. Do not copy real private homes or turn neighbourhoods into caricatures.

## The signature visual language

1. **Salt-air patina** — sun-faded paint, oxidised metal, salt haze on glass, concrete with subtle moisture staining and layered repairs.
2. **Laterite edge** — warm red-orange dust at road shoulders, construction edges and drainage channels; never a uniform orange filter over the whole image.
3. **Electric canopy** — dense but believable overhead cables, poles, transformers and street lighting that create layered silhouettes.
4. **Rain-mirror streets** — puddles, wet asphalt and shallow drainage water that catch warm shop lights after short coastal showers.
5. **Human-scale density** — kiosks, workshops, balconies, security grilles, shade cloth, market awnings, barber chairs, plant pots, water tanks and practical street furniture.
6. **Coastal green** — palms, tropical almond, bougainvillea and hardy roadside planting used as real urban structure, not decorative wallpaper.

## Palette

- Sun-baked plaster: warm chalk, ochre, coral and dusty cream.
- Street hardware: aged zinc, charcoal rubber, oxidised steel and faded cobalt.
- Shade: deep teal and cool blue-green, with natural sky fill.
- Living colour: restrained leaf green, bougainvillea magenta and market-cloth accents.
- Night: sodium amber, cool LED spill and warm interior practicals; avoid blanket cyberpunk neon.

Use physically plausible albedo values. Colour grade should preserve skin tones and material identity.

## Lighting and camera

- Day: strong tropical sun, soft atmospheric depth, crisp contact shadows and bright but controlled highlights.
- Late afternoon: long warm light, humid sky scattering and deep teal shade.
- Rain transition: wet-surface reflections, localised puddles, visible runoff and cloud-softened light.
- Night: pools of practical light, readable dark areas, believable headlamps and shop interiors.

Use Lumen for dynamic global illumination/reflections and Virtual Shadow Maps on the high-end desktop profile. Use TSR for temporal upscaling. Nanite is appropriate for static high-detail architecture and props after profiling. Keep a scalable fallback for lower-end PCs and mobile; do not assume Nanite/Lumen are viable on every device.

## Environment storytelling

Every block needs a readable purpose and a lived-in story:
- A roadside repair bay with tools, tyre stacks and shade.
- A provision kiosk with stocked shelves, cooler, crates and handwritten price cards (use fictional copy).
- A trotro stop with route boards, worn seat surfaces and passenger flow.
- A mixed-use shop row with upstairs balconies and varied security grilles.
- A drainage edge with covers, litter traps, weeds and recent rain evidence.
- A small football court or open hardstand with scuffed paint and informal seating.

Keep pedestrian paths, vehicle lanes, loading areas and drainage physically believable. Avoid placing props randomly just to increase density.

## Original signature ideas

- **The Rainline**: a short-lived shower moves across districts; wetness builds on exposed surfaces, gutters begin to run, and reflections fade gradually as surfaces dry.
- **Power Pulse**: local power interruptions change selected shop practicals and signage, while generators and battery lights create distinct pockets of illumination. Keep this subtle and systemic, not a scripted citywide blackout.
- **Street Soundmarks**: each district has a layered acoustic identity—traffic wash, workshop tools, distant music, birds, vendors and rain on corrugated roofs.
- **Living Facades**: shop shutters, awnings, laundry, fans and balcony objects create small signs of daily life and can vary by time of day.
- **Heat Shimmer**: restrained heat distortion near sunlit asphalt and vehicle exhaust, used sparingly to preserve image clarity.

These are proposed design features, not implemented systems yet.

## Quality gates

- No primitive box-building stand-ins in final hero shots.
- No generic stock-city skyline or copied real-world brand marks.
- Hero assets use authored material breakup, correct scale and clean collision.
- Texture detail must survive close-up inspection without excessive memory cost.
- Test at native resolution and at the intended gameplay camera distance.
- Every visual feature must have a lower scalability path.
