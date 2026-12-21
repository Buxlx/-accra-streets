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
- E: interact with the trotro stop prompt
- R: toggle a tropical rain shower

The district has looping trotro traffic, articulated procedural pedestrians with walk-cycle limb motion, a rare roaming-goat event, and a rare luminous coastal-spirit encounter. Press R for rain. Rendering now uses antialiasing, a higher device-pixel-ratio cap, ACES tone mapping, higher-resolution shadows, and weathered procedural facade/road textures.
- Esc: release the pointer

## Scope

This remains a browser prototype, not a photoreal Unreal build. Human silhouettes now have more complete heads, facial features, ears, necks, arms, hands, legs and shoes, with simple walk-cycle motion. The city still relies heavily on procedural geometry; these changes improve readability and rendering but do not yet deliver scanned human characters, detailed skeletal animation, realistic skin shading, or a production-grade open-world environment. The generated FBX assets still need importing and material/lighting review inside Unreal.
