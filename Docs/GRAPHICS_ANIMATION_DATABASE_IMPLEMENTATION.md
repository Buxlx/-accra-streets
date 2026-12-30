# Accra Streets: graphics, animation and persistent-world implementation

This document is the working engineering contract for the next production pass. The target engine is Unreal Engine 5.8; the browser preview is a separate WebGL renderer. Do not claim visual parity or a native build without testing the actual target.

## 1. Graphics: coastal photorealism without sacrificing the frame budget

### Research-backed renderer choices
- Desktop: Nanite for suitable static environment geometry, Lumen for dynamic indirect lighting/reflections, Virtual Shadow Maps for Nanite-compatible shadowing, and TSR for internal-resolution upsampling. These are quality features, not a blanket guarantee of 60 FPS; profile GPU and CPU frame time by scene.
- Mobile: keep a separate mobile-forward/deferred feature budget. Lumen is not a universal mobile solution; Epic documents mobile Lumen as experimental on supported high-end Android desktop-renderer configurations. The Galaxy A42 target must not inherit the desktop Lumen/Nanite assumptions.
- Textures: use mipmapped streaming and sensible pool budgets. Use runtime virtual texturing only where landscape/material compositing justifies it; virtual textures can add sampling and streaming costs.
- Geometry: use Nanite selectively for desktop static environment assets, but retain conventional LODs/collision and a non-Nanite mobile representation. Use instancing for repeated street props and foliage; merge only non-interactive architecture.
- Browser: preserve the WebGL2 path and adaptive quality. Browser rendering does not gain Nanite/Lumen by enabling Unreal settings; use GLB compression, mesh LODs, instancing, environment maps, baked lighting and camera-distance streaming.

### Implemented in this pass
- The coastal block beauty render still uses Blender procedural weathering.
- The old game export path disconnected the procedural graph and restored only a flat diffuse colour. That discarded the roughness and normal detail from the runtime asset.
- The new export path creates deterministic, seamless, packed 256px albedo, roughness, metallic and tangent-space normal textures for each material, then connects them through glTF-compatible image-texture nodes before GLB/FBX export.
- This keeps third-party paid texture services out of the pipeline. The result still needs visual inspection in Unreal 5.8 and the browser before being treated as final art.

### Next graphics gates
1. Render and inspect the generated coastal block at close, gameplay and district distances.
2. Verify packed texture maps survived GLB/FBX export and that normals are not inverted or too strong.
3. Add material-specific tiling scale and per-surface microdetail: laterite grains, asphalt aggregate/patches, salt-stained concrete, oxidised metal, worn timber and damp sand.
4. Build actual environment coverage: continuous road/sidewalk/kerb/drain, distinct building shells and interiors, trees, coastline/water, collision and LOD/HLOD.
5. Profile desktop and Android separately. Target 60 FPS only after representative-device measurements; never claim it from config values.

## 2. Animation: natural motion and interaction, not just clip switching

### Research-backed UE 5.8 route
- Use the UE 5.8 Game Animation Sample as a free technical reference for its Chooser + Pose Search Database + Blend Stack motion-matching workflow. It demonstrates multiple Pose Search Databases, Blend Spaces and Smart Object interaction patterns.
- Keep IK Rig/IK Retargeter for different source/target skeletons. Verify source/target retarget roots, reference poses, pelvis and foot chains, and inspect the result in-editor.
- Use motion matching for continuous locomotion where suitable pose coverage exists; use explicit state machines/Blend Spaces as the robust fallback for low-end hardware and missing clips.
- Use Motion Warping for authored target-aligned actions such as vaults, mantles, door entry and vehicle seats.
- Use Control Rig/IK for foot grounding, hand contact and head/eye look-at. Use animation notifies for footsteps, dust, splashes and interaction windows.
- Do not replicate per-bone transforms for ordinary player locomotion. Replicate authoritative movement state and relevant montage/interaction events.

### Current implementation reality
The current C++ locomotion component switches in-place sequences by speed and falling state. It is a useful fallback, but not a finished motion-matching/Animation Blueprint system. It can visibly snap when changing clips and has no verified foot locking, stride warping, turn-in-place or start/stop blend graph yet. The free mocap audits establish that motion data exists; they do not certify animation quality.

### Next animation gates
1. Finish the UAL1 audit against its Unreal FBX source rig.
2. Compare selected Rokoko, KinemIQ and Quaternius clips on the actual Streetwear skeleton in UE 5.8.
3. Build a canonical human IK Rig/Retargeter and validate pelvis, feet, hands, root motion and reference pose.
4. Implement idle/walk/jog/run/sprint Blend Spaces, acceleration/deceleration, directional starts/stops and turn-in-place.
5. Add foot IK, stride warping, jump takeoff/air/land, stairs/slopes and surface-aware footstep notifies.
6. Add interaction montages and Motion Warping for doors, pickups, benches, beds, vehicles and mantles.
7. Add distance-based animation update budgets for crowds and deterministic idle variants.

## 3. Game database: offline persistence first, authoritative online architecture second

### Database choices
- The committed SQLite schema is a local/offline prototype contract and can be tested with the Python standard library. It is not a safe shared multiplayer database.
- For online persistence, PostgreSQL is the recommended open-source system of record. Use transactions, constraints, unique idempotency keys and row-level security where appropriate.
- Run all gameplay mutations through an authenticated authoritative game service. The client must never decide wallet balances, item ownership, mission rewards, vehicle ownership or NPC relationship changes.
- Use an event/outbox pattern for durable cross-system events. Consumers must be idempotent.
- Redis may later serve as ephemeral cache/presence/rate-limit infrastructure, not the source of truth for player inventory or currency.
- Persist meaningful checkpoints and progression, not every frame of player transforms. Use snapshots plus compact event history for recovery and auditing.
- Separate static versioned content (NPC schedules, quest definitions, item definitions, world events) from per-player mutable state.

### Implemented in this pass
Migration 002 adds:
- NPC conversation/interaction history with unique request IDs.
- Structured per-player/per-NPC memory entries with importance and recall timestamps.
- Versioned quest definitions and objectives, plus player objective progress.
- Player world flags and checkpoint state.
- An idempotent authoritative event outbox.
- Player content entitlements linked to the content registry.

A clean-install and repeat-migration test validates migration versions, all nine new runtime tables, FK integrity, an NPC interaction and quest progression, and duplicate request rejection.

### Next database gates
1. Define versioned content seeds for the first playable district, NPCs, quest chain, item definitions and world events.
2. Add a repository/service layer so Unreal gameplay does not issue ad hoc SQL from actors.
3. Port the contract to PostgreSQL migrations before enabling shared accounts or multiplayer.
4. Add authentication, authorization, server-side validation, rate limits, backups, retention and audit policy.
5. Add integration tests for concurrent reward claims, inventory transactions, duplicate events and save recovery.
6. Add load tests and operational monitoring before inviting multiplayer users.

## Acceptance policy
A workflow pass proves only what that workflow tests. A database schema pass does not mean a live online backend exists. A Blender export pass does not mean the art has been approved in Unreal. An animation audit does not mean the clip looks natural on the player. A native Unreal 5.8 editor build and target-device profiling remain explicit acceptance gates.
