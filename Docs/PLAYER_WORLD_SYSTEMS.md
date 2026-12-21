# Accra Streets — Player, Persistence & Living World

## Player promise
The city notices meaningful choices and continues to move without turning into a constant scripted interruption. Surprise should emerge from believable local systems.

## Persistence layers
- Local prototype: SQLite schema in Database/schema.sql and versioned save snapshots.
- Online game: authenticated service API; server-authoritative inventory, currency, ownership, progression and mission rewards.
- World simulation: zone state, time, weather, traffic pressure and event cooldowns. Persist meaningful deltas, not every frame.
- NPC memory: persist relationship flags and recurring story state. Ambient crowds regenerate from deterministic seeds.
- Content: versioned registry and migrations. Old saves migrate or receive a clear compatibility message.

## Transaction rules
Currency and inventory rewards use unique idempotency references. Server validates economy changes. World state uses optimistic revisions. Save snapshots are versioned and checksummed. Client reports are never authoritative for money, items, mission completion or vehicle ownership.

## World clock
- `UAccraWorldClockComponent` lives on the replicated GameState and advances minute/day state on the server. Weather is also server-owned and replicated; Blueprint listeners can use its minute/weather delegates to update lighting, ambience, NPC schedules and event eligibility.
- The default clock uses one real second per in-game minute (24-minute in-game day). Tune this value or pause/advance time from trusted server logic for missions and cutscenes.

## World interaction
- `UAccraInteractable` is a BlueprintNativeEvent interface for prompt text, availability and interaction.
- The player character owns `UAccraInteractionComponent`; it refreshes the focused target on the locally controlled player and sends interaction requests through a server RPC. The server performs a new view trace and checks target availability before executing it.
- `AAccraStreetNpcCharacter` implements the interface with a default "Talk" prompt and broadcasts `OnTalkRequested` on the authority. NPC Blueprint classes can bind this event to a dialogue widget, relationship check or mission trigger.
- `AAccraWorldInteractableActor` is a reusable static-mesh prop base with editable prompt, range and line-of-sight rules plus an `OnInteracted` delegate. Create Blueprint children for shop counters, doors, vehicle entry points, mission objects and pickups.
- Keyboard interaction is E; controller interaction is the top face button. A mobile touch action still needs to be added to the eventual on-screen HUD.

## Dynamic weather
- `UAccraWeatherDirectorComponent` is attached to the GameState and selects server-side weather states by weight and duration. It updates the replicated world clock with Clear, CoastalMist, DustHaze, Rain and Thunderstorm states.
- `Database/weather_profiles.json` records intended sky, visibility, surface-wetness, wind, ambience and NPC tags. Current C++ consumes the state IDs and duration/weight defaults; it does not automatically load the JSON visual/audio fields.
- Bind `OnWorldWeatherChanged` in an environment Blueprint to sky materials, fog, rain Niagara, surface wetness, audio layers, traffic slowdown and NPC shelter behaviour. Those visual/audio responses still need authored assets and Blueprint wiring.

## NPC runtime foundations
- `UAccraNpcRoutineComponent` evaluates deterministic daily routine windows on the authority and replicates activity, destination zone and animation state. Blueprint listeners must still drive navigation and Animation Blueprint transitions.
- `AAccraStreetNpcCharacter` is a replicated NPC character base with an AIController, walking movement defaults, daily routine and street-awareness components. Configure a skeletal mesh, Animation Blueprint, NavMesh and a behaviour controller/Blueprint for actual crowd movement.
- `UAccraNpcAwarenessComponent` accepts server-side stimuli such as nearby players, horns, loud sounds, rain, greetings and dropped items. Rules filter by distance/optional line-of-sight, priority and per-stimulus cooldown; the active reaction is replicated for Blueprint-driven facial/body animation.
- These are behaviour hooks, not finished NPC AI or authored animation clips. Populate NPC Blueprints with the components, schedule windows, perception/overlap triggers and NavMesh/MoveTo behaviour.

## Living city schedule
Morning: shutters rise, delivery carts, school commute, street sweeping.
Midday: harsh sun, shade-seeking pedestrians, water sellers, slower movement.
Evening: food stalls, commuters, football crowds, warm shop lighting.
Night: quieter lanes, generator hum, security lights, music pockets and sparse traffic.
Rain: umbrellas, awnings, puddle reflections, slower traffic, drain flow and altered footstep audio.
Dusty season: softer distant contrast, dry foliage, dust on vehicles and changed ambience.

## Rideable trotro entry/exit
- `AAccraRideableVehicle` is a single-seat interactable vehicle actor with a server-owned occupant, driver seat attachment point and exit point. Set its inherited mesh to the generated trotro asset in an Unreal Blueprint child.
- The interaction prompt becomes "Enter trotro". The server checks occupancy and attaches the player; F requests exit and the server releases the seat and places the player at the configured exit point.
- This is boarding/occupancy only. Steering, acceleration, braking, wheel suspension, passenger seating and route-based drive controls are not implemented by this actor; use a properly configured Chaos vehicle pawn for player driving.

## Ambient traffic foundation
- `AAccraTrafficVehicle` is a replicated static-mesh vehicle actor. Assign the generated trotro mesh and a road-lane Spline Component.
- `UAccraTrafficFollowerComponent` follows that route on the server, applies seeded cruise-speed variation, scales speed for traffic density, probes Pawns/WorldDynamic obstacles and brakes smoothly. Actor movement and current speed replicate to clients.
- This is ambient kinematic traffic, not a drivable Chaos vehicle or a complete traffic-routing system. Lane changes, junction priority, wheel animation, honking and player driving still need dedicated vehicle/traffic Blueprints and physics.

## Surprise director
Use eligibility tags (zone, time, weather, player state, NPC density), rarity tiers, per-event cooldowns, per-player repetition protection, a quiet period after high-intensity events, safe fallbacks when ignored, and outcome memory for later dialogue/world changes. Multiplayer server selects one shared event instance and replicates it; clients never roll rewards locally.

## Surprise principles
1. Foreshadow with a sound, crowd gaze, unusual vehicle, missing sign or changed routine.
2. Reward curiosity without forcing detours.
3. Keep the city warm, funny and occasionally strange—not relentlessly hostile.
4. Allow the player to walk away; never soft-lock the main experience.
5. Combine systemic ingredients to create emergent stories.

## Unexpected moments to prototype
- A football rolls into the road; a trotro brakes and passengers shout playful advice.
- Sudden rain changes movement, traffic and soundscape.
- A shop loses power; a generator starts and a lantern-lit stall becomes the warmest spot.
- A familiar NPC takes a different route after a remembered interaction.
- A vendor's umbrella blows loose and becomes a harmless physics chase.
- A street musician attracts a small dance circle.
- A stray goat creates a harmless chain of market reactions.
- A road diversion changes traffic and reveals a shortcut.
- A returned lost item later appears in the owner's shop.
- Rare sunrise haze reveals a landmark silhouette and a photo discovery.

## Player-facing feedback
Never expose raw database or event IDs. Use dialogue, ambient reactions, journal entries, subtle map updates and visible world changes. Rare events must remain rare.
