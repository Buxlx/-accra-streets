-- Accra Streets migration 002: persistent NPC conversations, quest runtime and server events.
-- SQLite local/offline contract. Online deployments should port this contract to PostgreSQL
-- and execute mutations only through an authenticated authoritative game service.
PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;

CREATE TABLE IF NOT EXISTS npc_interaction_log (
    interaction_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL UNIQUE,
    player_id TEXT NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    npc_id TEXT NOT NULL REFERENCES npc_profiles(npc_id) ON DELETE CASCADE,
    interaction_kind TEXT NOT NULL,
    player_utterance TEXT,
    npc_response TEXT,
    context_json TEXT NOT NULL DEFAULT '{}',
    world_time_minutes INTEGER CHECK(world_time_minutes BETWEEN 0 AND 1439),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_npc_interactions_player_npc_time
    ON npc_interaction_log(player_id, npc_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_npc_interactions_npc_time
    ON npc_interaction_log(npc_id, created_at DESC);

CREATE TABLE IF NOT EXISTS npc_memory_entries (
    memory_id TEXT PRIMARY KEY,
    player_id TEXT NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    npc_id TEXT NOT NULL REFERENCES npc_profiles(npc_id) ON DELETE CASCADE,
    memory_type TEXT NOT NULL,
    memory_key TEXT NOT NULL,
    value_json TEXT NOT NULL,
    importance REAL NOT NULL DEFAULT 0.5 CHECK(importance BETWEEN 0 AND 1),
    last_recalled_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(player_id, npc_id, memory_type, memory_key)
);
CREATE INDEX IF NOT EXISTS idx_npc_memory_recall
    ON npc_memory_entries(player_id, npc_id, importance DESC, updated_at DESC);

CREATE TABLE IF NOT EXISTS quest_definitions (
    quest_id TEXT NOT NULL,
    content_version INTEGER NOT NULL DEFAULT 1 CHECK(content_version > 0),
    title_key TEXT NOT NULL,
    description_key TEXT NOT NULL,
    quest_type TEXT NOT NULL DEFAULT 'story',
    prerequisite_json TEXT NOT NULL DEFAULT '[]',
    reward_json TEXT NOT NULL DEFAULT '{}',
    repeatable INTEGER NOT NULL DEFAULT 0 CHECK(repeatable IN (0,1)),
    enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)),
    PRIMARY KEY(quest_id, content_version)
);
CREATE TABLE IF NOT EXISTS quest_objectives (
    quest_id TEXT NOT NULL,
    content_version INTEGER NOT NULL,
    objective_id TEXT NOT NULL,
    ordinal INTEGER NOT NULL CHECK(ordinal >= 0),
    objective_type TEXT NOT NULL,
    target_id TEXT,
    required_count INTEGER NOT NULL DEFAULT 1 CHECK(required_count > 0),
    parameters_json TEXT NOT NULL DEFAULT '{}',
    PRIMARY KEY(quest_id, content_version, objective_id),
    UNIQUE(quest_id, content_version, ordinal),
    FOREIGN KEY(quest_id, content_version)
        REFERENCES quest_definitions(quest_id, content_version) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS player_quest_objectives (
    player_id TEXT NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    quest_id TEXT NOT NULL,
    content_version INTEGER NOT NULL,
    objective_id TEXT NOT NULL,
    current_count INTEGER NOT NULL DEFAULT 0 CHECK(current_count >= 0),
    completed_at TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(player_id, quest_id, content_version, objective_id),
    FOREIGN KEY(quest_id, content_version, objective_id)
        REFERENCES quest_objectives(quest_id, content_version, objective_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_player_objectives_progress
    ON player_quest_objectives(player_id, quest_id, content_version);

CREATE TABLE IF NOT EXISTS player_world_flags (
    player_id TEXT NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    flag_key TEXT NOT NULL,
    flag_value_json TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 1 CHECK(revision > 0),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(player_id, flag_key)
);

CREATE TABLE IF NOT EXISTS player_checkpoints (
    player_id TEXT PRIMARY KEY REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    zone_id TEXT NOT NULL,
    transform_json TEXT NOT NULL,
    checkpoint_revision INTEGER NOT NULL DEFAULT 1 CHECK(checkpoint_revision > 0),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS authoritative_event_outbox (
    event_id TEXT PRIMARY KEY,
    idempotency_key TEXT NOT NULL UNIQUE,
    aggregate_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    delivered_at TEXT,
    delivery_attempts INTEGER NOT NULL DEFAULT 0 CHECK(delivery_attempts >= 0)
);
CREATE INDEX IF NOT EXISTS idx_event_outbox_pending
    ON authoritative_event_outbox(created_at) WHERE delivered_at IS NULL;

CREATE TABLE IF NOT EXISTS player_content_entitlements (
    player_id TEXT NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    content_id TEXT NOT NULL REFERENCES content_registry(content_id),
    granted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source TEXT NOT NULL,
    PRIMARY KEY(player_id, content_id)
);

INSERT OR IGNORE INTO schema_migrations(version, description)
VALUES (2, 'Persistent NPC interaction memory, quest definitions/objectives, player world flags/checkpoints and idempotent event outbox');

COMMIT;
