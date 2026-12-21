# Accra Streets Database

The schema is the first persistence contract for a local prototype. It covers profiles, avatar slots, inventory, idempotent currency and inventory ledgers, owned assets, world state, NPC relationships, missions, discoveries, vehicles, save snapshots and versioned content.

The world event catalogue is authored content, not a live event service. Runtime code must validate eligibility and select events with cooldowns and repetition protection.

## Implementation status
- Schema and seed catalogue authored.
- Not yet connected to Unreal runtime or an online backend.
- Production requires migrations, authentication, backups, API validation, anti-cheat checks, retention rules and load tests.
- Multiplayer currency, inventory, ownership and progression must be server-authoritative.
