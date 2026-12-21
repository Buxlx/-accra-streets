# Accra player character profiles

These JSON profiles are the source of truth for the four selectable game avatars. They are intentionally descriptive archetypes rather than Ghanaian personal names.

| Profile | Character direction | Detail |
| --- | --- | --- |
| `streetwear-hero.json` | African male streetwear runner, cornrows, Kente shoulder accent, racing jacket and baggy denim | High-detail hero + medium-detail rigged crowd LOD |
| `campus-woman.json` | African female campus character, box braids, patterned campus shirt and jeans | High-detail hero + low-detail crowd LOD |
| `workshop-mechanic.json` | African female mechanic in workwear and cargo trousers | High-detail hero + low-detail crowd LOD |
| `footballer.json` | African male street footballer in a striped jersey and shorts | High-detail hero + low-detail crowd LOD |

## Build

The `Generate Accra Player Avatars` GitHub Action runs Ara3D CLI 0.30.0 with the `game` humanoid rig and Idle/Walk/Run clips. Every selectable player now gets a high-detail (HD) GLB with full 2K textures and a matching FBX for Unreal. Separate medium-detail, animated GLBs are generated for the pedestrian crowd, with 512-pixel textures, so distant NPCs do not consume hero-level geometry. Both tiers use Meshopt geometry compression and WebP textures. The build fails unless all four HD players and all four crowd LODs contain a valid 60+ joint rig and the expected locomotion clips.

The browser loads the profiles through Ara3D's runtime API so the same data drives the preset selector and custom builder. If the CDN or runtime generation is unavailable, the preview falls back to bundled GLB assets.

To add a profile, create a new Ara3D character JSON, validate it through the GitHub Action, add it to the selector, and update the crowd profile pool. Do not use exact Ghanaian personal names for the archetypes.
