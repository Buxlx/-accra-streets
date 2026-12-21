# Accra player character profiles

These JSON profiles are the source of truth for the four selectable game avatars. They are intentionally descriptive archetypes rather than Ghanaian personal names.

| Profile | Character direction | Detail |
| --- | --- | --- |
| `streetwear-hero.json` | African male streetwear runner, cornrows, Kente shoulder accent, jacket and baggy denim | High hero export |
| `campus-woman.json` | African female campus character, box braids, patterned camp shirt and jeans | Medium |
| `workshop-mechanic.json` | African female mechanic in workwear and cargo trousers | Medium |
| `footballer.json` | African male street footballer in a striped jersey and shorts | Medium |

## Build

The `Generate Accra Player Avatars` GitHub Action runs Ara3D CLI 0.30.0 with the `game` humanoid rig and Idle/Walk/Run clips. It writes optimized GLB assets to `Preview/assets` and FBX assets to `Content/Characters`. The hero also gets a high-detail FBX export for Unreal. Web GLBs are quantized and use WebP textures to keep transfer size manageable.

The browser loads the profiles through Ara3D's runtime API so the same data drives the preset selector and custom builder. If the CDN or runtime generation is unavailable, the preview falls back to bundled GLB assets.

To add a profile, create a new Ara3D character JSON, validate it through the GitHub Action, add it to the selector, and update the crowd profile pool. Do not use exact Ghanaian personal names for the archetypes.
