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

The district also has looping trotro traffic, walking pedestrians and a rare roaming-goat street event.
- Esc: release the pointer

## Scope

This is a lightweight browser greybox-plus slice, not the Unreal build and not a substitute for importing the generated FBX assets into Unreal. It demonstrates a navigable street, simple player movement, camera switching, a trotro prop, market dressing, shopfronts, palms, poles and overhead cables. The scene uses procedural primitives and is intended to evolve as production meshes and materials are integrated.
