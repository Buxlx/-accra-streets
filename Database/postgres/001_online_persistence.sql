-- Accra Streets online persistence baseline (PostgreSQL 16+).
-- Apply only on the trusted game-service connection. Never expose DB credentials to clients.
BEGIN;

CREATE SCHEMA IF NOT EXISTS app;
CREATE OR REPLACE FUNCTION app.current_player_id()
RETURNS uuid
LANGUAGE sql
STABLE
AS $$
    SELECT NULLIF(current_setting('app.player_id', true), '')::uuid
$$;

CREATE TABLE IF NOT EXISTS player_profiles (
    player_id uuid PRIMARY KEY,
    display_name varchar(24) NOT NULL CHECK (length(display_name) BETWEEN 1 AND 24),
    level integer NOT NULL DEFAULT 1 CHECK (level >= 1),
    experience bigint NOT NULL DEFAULT 0 CHECK (experience >= 0),
    reputation integer NOT NULL DEFAULT 0,
    preferred_camera text NOT NULL DEFAULT 'third_person'
        CHECK (preferred_camera IN ('first_person','third_person')),
    accessibility jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    last_seen_at timestamptz
);

CREATE TABLE IF NOT EXISTS npc_definitions (
    npc_id text PRIMARY KEY,
    name_key text NOT NULL,
    archetype text NOT NULL,
    home_zone text NOT NULL,
    schedule jsonb NOT NULL DEFAULT '{}'::jsonb,
    traits jsonb NOT NULL DEFAULT '{}'::jsonb,
    schedule_seed bigint NOT NULL DEFAULT 1,
    persistence_class text NOT NULL DEFAULT 'ambient'
        CHECK (persistence_class IN ('ambient','recurring','story')),
    content_version integer NOT NULL DEFAULT 1 CHECK (content_version > 0)
);

CREATE TABLE IF NOT EXISTS npc_interactions (
    interaction_id uuid PRIMARY KEY,
    request_id uuid NOT NULL UNIQUE,
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    npc_id text NOT NULL REFERENCES npc_definitions(npc_id),
    interaction_kind text NOT NULL,
    player_utterance text,
    npc_response text,
    context jsonb NOT NULL DEFAULT '{}'::jsonb,
    world_time_minutes smallint CHECK (world_time_minutes BETWEEN 0 AND 1439),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS npc_interactions_player_npc_time
    ON npc_interactions(player_id,npc_id,created_at DESC);

CREATE TABLE IF NOT EXISTS npc_memories (
    memory_id uuid PRIMARY KEY,
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    npc_id text NOT NULL REFERENCES npc_definitions(npc_id),
    memory_type text NOT NULL,
    memory_key text NOT NULL,
    value jsonb NOT NULL,
    importance real NOT NULL DEFAULT 0.5 CHECK (importance BETWEEN 0 AND 1),
    last_recalled_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(player_id,npc_id,memory_type,memory_key)
);
CREATE INDEX IF NOT EXISTS npc_memories_recall
    ON npc_memories(player_id,npc_id,importance DESC,updated_at DESC);

CREATE TABLE IF NOT EXISTS quest_definitions (
    quest_id text NOT NULL,
    content_version integer NOT NULL CHECK (content_version > 0),
    title_key text NOT NULL,
    description_key text NOT NULL,
    quest_type text NOT NULL DEFAULT 'story',
    prerequisites jsonb NOT NULL DEFAULT '[]'::jsonb,
    rewards jsonb NOT NULL DEFAULT '{}'::jsonb,
    repeatable boolean NOT NULL DEFAULT false,
    enabled boolean NOT NULL DEFAULT true,
    PRIMARY KEY(quest_id,content_version)
);
CREATE TABLE IF NOT EXISTS quest_objectives (
    quest_id text NOT NULL,
    content_version integer NOT NULL,
    objective_id text NOT NULL,
    ordinal integer NOT NULL CHECK (ordinal >= 0),
    objective_type text NOT NULL,
    target_id text,
    required_count integer NOT NULL DEFAULT 1 CHECK (required_count > 0),
    parameters jsonb NOT NULL DEFAULT '{}'::jsonb,
    PRIMARY KEY(quest_id,content_version,objective_id),
    UNIQUE(quest_id,content_version,ordinal),
    FOREIGN KEY(quest_id,content_version)
        REFERENCES quest_definitions(quest_id,content_version) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS player_quests (
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    quest_id text NOT NULL,
    content_version integer NOT NULL,
    status text NOT NULL CHECK (status IN ('locked','available','active','completed','failed')),
    started_at timestamptz,
    completed_at timestamptz,
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(player_id,quest_id,content_version),
    FOREIGN KEY(quest_id,content_version)
        REFERENCES quest_definitions(quest_id,content_version)
);
CREATE TABLE IF NOT EXISTS player_quest_objectives (
    player_id uuid NOT NULL,
    quest_id text NOT NULL,
    content_version integer NOT NULL,
    objective_id text NOT NULL,
    current_count integer NOT NULL DEFAULT 0 CHECK (current_count >= 0),
    completed_at timestamptz,
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(player_id,quest_id,content_version,objective_id),
    FOREIGN KEY(player_id,quest_id,content_version)
        REFERENCES player_quests(player_id,quest_id,content_version) ON DELETE CASCADE,
    FOREIGN KEY(quest_id,content_version,objective_id)
        REFERENCES quest_objectives(quest_id,content_version,objective_id)
);

CREATE TABLE IF NOT EXISTS inventory_items (
    item_id uuid PRIMARY KEY,
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    item_definition text NOT NULL,
    quantity integer NOT NULL DEFAULT 1 CHECK (quantity > 0),
    durability real CHECK (durability BETWEEN 0 AND 1),
    metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
    acquired_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS inventory_items_player ON inventory_items(player_id);
CREATE TABLE IF NOT EXISTS inventory_ledger (
    transaction_id uuid PRIMARY KEY,
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    item_definition text NOT NULL,
    quantity_delta integer NOT NULL CHECK (quantity_delta <> 0),
    reason_code text NOT NULL,
    reference_id text,
    idempotency_key text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS wallet_accounts (
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    currency_code char(3) NOT NULL DEFAULT 'GHS',
    balance_minor bigint NOT NULL DEFAULT 0 CHECK (balance_minor >= 0),
    revision bigint NOT NULL DEFAULT 1 CHECK (revision > 0),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(player_id,currency_code)
);
CREATE TABLE IF NOT EXISTS wallet_ledger (
    transaction_id uuid PRIMARY KEY,
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    currency_code char(3) NOT NULL,
    amount_minor bigint NOT NULL CHECK (amount_minor <> 0),
    reason_code text NOT NULL,
    reference_id text,
    idempotency_key text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS wallet_ledger_player_time
    ON wallet_ledger(player_id,created_at DESC);

CREATE TABLE IF NOT EXISTS player_world_flags (
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    flag_key text NOT NULL,
    flag_value jsonb NOT NULL,
    revision bigint NOT NULL DEFAULT 1 CHECK (revision > 0),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(player_id,flag_key)
);
CREATE TABLE IF NOT EXISTS player_checkpoints (
    player_id uuid PRIMARY KEY REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    zone_id text NOT NULL,
    transform jsonb NOT NULL,
    revision bigint NOT NULL DEFAULT 1 CHECK (revision > 0),
    updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS save_snapshots (
    snapshot_id uuid PRIMARY KEY,
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    save_version integer NOT NULL CHECK (save_version > 0),
    payload jsonb NOT NULL,
    checksum text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS save_snapshots_latest
    ON save_snapshots(player_id,created_at DESC);

CREATE TABLE IF NOT EXISTS content_registry (
    content_id text PRIMARY KEY,
    content_type text NOT NULL,
    version integer NOT NULL CHECK (version > 0),
    manifest jsonb NOT NULL,
    enabled boolean NOT NULL DEFAULT true
);
CREATE TABLE IF NOT EXISTS player_content_entitlements (
    player_id uuid NOT NULL REFERENCES player_profiles(player_id) ON DELETE CASCADE,
    content_id text NOT NULL REFERENCES content_registry(content_id),
    source text NOT NULL,
    granted_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(player_id,content_id)
);

CREATE TABLE IF NOT EXISTS authoritative_event_outbox (
    event_id uuid PRIMARY KEY,
    idempotency_key text NOT NULL UNIQUE,
    aggregate_type text NOT NULL,
    aggregate_id text NOT NULL,
    event_type text NOT NULL,
    payload jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    delivered_at timestamptz,
    delivery_attempts integer NOT NULL DEFAULT 0 CHECK (delivery_attempts >= 0)
);
CREATE INDEX IF NOT EXISTS event_outbox_pending
    ON authoritative_event_outbox(created_at) WHERE delivered_at IS NULL;

-- Client-facing roles can read only their own player records. No client write
-- policies are defined: all mutations go through the trusted game service.
DO $$
DECLARE table_name text;
BEGIN
    FOREACH table_name IN ARRAY ARRAY[
        'player_profiles','npc_interactions','npc_memories','player_quests',
        'player_quest_objectives','inventory_items','inventory_ledger',
        'wallet_accounts','wallet_ledger','player_world_flags',
        'player_checkpoints','save_snapshots','player_content_entitlements'
    ] LOOP
        EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', table_name);
        EXECUTE format('DROP POLICY IF EXISTS player_read_own ON %I', table_name);
        EXECUTE format(
            'CREATE POLICY player_read_own ON %I FOR SELECT USING (player_id = app.current_player_id())',
            table_name
        );
    END LOOP;
END $$;

COMMIT;
