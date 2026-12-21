# Browser preview

This folder contains a small, playable browser prototype for quickly checking the district layout and movement feel without opening Unreal Engine.

## Run it

1. Download or clone the repository.
2. Open `Preview/index.html` through a local static server (ES modules are blocked by some browsers when opened as `file://`).
3. From the repository root, run one of:
   - Python: `python -m http.server 8000`
   - Node: `npx serve .`
4. Visit `http://localhost:8000/Preview/`.

The preview loads Three.js from jsDelivr, so an internet connection is required.

## Controls

- WASD / arrow keys: move
- Mouse: look (click Enter the Street to lock pointer)
- Shift: sprint
- Space: jump
- V: toggle first-/third-person camera
- E: open/close nearby building doors and use nearby street interactions
- R: toggle a tropical rain shower

Enterable buildings now have solid walls and doors, collision-blocked furniture, warm interior lighting, and distinct furnished layouts: family living rooms, corner shops, and repair workshops. Press E at a doorway to enter or leave; doors swing as you pass through. The district has looping trotro traffic and a generated, rigged humanoid mesh for the controllable player and pedestrians (published at `Preview/assets/Accra_Vendor_Amani.glb` by the Blender asset workflow). The start screen offers four wardrobe/skin-tone presets — Streetwear, Campus, Market and Workshop — and the hero mesh has facial features, curled hair, layered clothing details, a cross-body satchel and watch. Pedestrians receive individual skin/clothing material variants, a rare roaming-goat event, and a rare luminous coastal-spirit encounter. Press R for rain. The current browser scene also adds facade balconies, security grilles, shop-sign panels, AC condensers, rain streaks, shutters, drain details, ACES tone mapping, and high-resolution shadows. A GitHub Actions browser smoke test checks module syntax, verifies the rigged player model has loaded, asserts the world collision/interior registries and catches uncaught runtime errors using headless Chromium.
- Esc: release the pointer

## Scope

This remains a browser prototype, not a photoreal Unreal build. The player is now a skinned, authored Blender character rather than a capsule/procedural primitive figure; the current walk cycle is still a lightweight procedural rig driver and the character is not a photogrammetry scan. Architecture is hand-authored procedural geometry rather than scanned city assets. The smoke test verifies that the page boots, not that the art is photorealistic or that Unreal imports are production-ready. Generated FBX assets still need importing and material/lighting review inside Unreal. The generated FBX assets still need importing and material/lighting review inside Unreal.
