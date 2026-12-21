# Accra Streets

Accra Streets is an Unreal Engine 5 C++ open-world game project set in a fictionalised modern Accra. The initial target is PC, with mobile support considered during production. The long-term design includes a switchable first-/third-person camera, drivable vehicles, pedestrians, customisable player avatars, missions, and online multiplayer.

## Current repository state

This is the **initial C++ foundation**, not a finished game or a polished playable vertical slice. It currently contains:
- An Unreal project descriptor and runtime module.
- A third-person character with first-person/third-person camera switching.
- Keyboard movement, mouse look, jump, sprint, and camera-toggle input bindings.
- A starter game mode that uses the custom character.

It does **not** yet contain a finished Accra environment, high-quality character meshes, animations, vehicles, NPC AI, missions, UI, multiplayer, or mobile touch controls. Those require Unreal assets and iterative testing in Unreal Editor.

## Engine

The project descriptor targets Unreal Engine 5.6. If your installed engine is a different UE5 minor version, open the project with that version and allow Unreal to update it if prompted.

## Open the project

1. Clone or download this repository.
2. Generate Visual Studio project files (Windows), or open the project directly from Unreal Editor.
3. Build the AccraStreetsEditor target in Visual Studio/Rider if prompted.
4. Open the project in Unreal Editor.
5. Create a level and set it as the editor startup map.

## Controls

- W / S: move forward / backward
- A / D: move left / right
- Mouse: look
- Space: jump
- Left Shift: sprint
- V: switch first-person / third-person camera

## Development direction

Next milestones: a properly scaled city block; a rigged player character and animation blueprint; vehicle possession and driving; pedestrian AI; mission interaction; then art, lighting, optimisation, and multiplayer architecture. High-end visuals depend on authored or licensed 3D assets, materials, lighting, and profiling in Unreal Editor—not just C++ source.
