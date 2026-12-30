# Accra Streets Database

The schema is the first persistence contract for a local prototype. It covers profiles, avatar slots, inventory, idempotent currency and inventory ledgers, owned assets, world state, NPC relationships, missions, discoveries, vehicles, save snapshots and versioned content.

The world event catalogue is authored content, not a live event service. Runtime code must validate eligibility and select events with cooldowns and repetition protection.

## Implementation status
- Schema and seed catalogue authored.
- Not yet connected to Unreal runtime or an online backend.
- Production requires migrations, authentication, backups, API validation, anti-cheat checks, retention rules and load tests.
- Multiplayer currency, inventory, ownership and progression must be server-authoritative.


## Migrations
- `schema.sql` is the baseline local SQLite schema (version 1).
- `migrations/002_persistent_world_runtime.sql` adds durable NPC conversation history and memory, versioned quest definitions/objectives, player world flags/checkpoints, content entitlements and an idempotent event outbox.
- Apply the baseline first, then migrations in ascending order. Migration 002 is safe to re-run.
- Run `python3 Tools/validation/validate_database.py` to test a clean install, re-entry, foreign keys, NPC interaction idempotency and a quest-objective progression.

## Online architecture boundary
SQLite is for local development and offline saves. Do not point multiple online game servers or clients at a shared SQLite file. For online play, migrate the contract to PostgreSQL and put all player mutations behind an authenticated authoritative service. The client must never be trusted to award currency, inventory, mission rewards or ownership. Redis, if introduced, is a cache/presence layer only, not the system of record.
