#!/usr/bin/env python3
"""Apply Accra Streets SQLite schema + migrations in a clean temporary database."""
from pathlib import Path
import sqlite3
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "Database" / "schema.sql"
MIGRATION = ROOT / "Database" / "migrations" / "002_persistent_world_runtime.sql"

with tempfile.TemporaryDirectory(prefix="accra-db-") as tmp:
    db_path = Path(tmp) / "accra-streets.sqlite"
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA.read_text(encoding="utf-8"))
    connection.executescript(MIGRATION.read_text(encoding="utf-8"))

    versions = [row[0] for row in connection.execute(
        "SELECT version FROM schema_migrations ORDER BY version"
    )]
    assert versions == [1, 2], versions

    required_tables = {
        "npc_interaction_log", "npc_memory_entries", "quest_definitions",
        "quest_objectives", "player_quest_objectives", "player_world_flags",
        "player_checkpoints", "authoritative_event_outbox",
        "player_content_entitlements",
    }
    actual_tables = {
        row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    assert required_tables <= actual_tables, required_tables - actual_tables

    # Reapplying the migration must be safe and preserve a single version record.
    connection.executescript(MIGRATION.read_text(encoding="utf-8"))
    assert connection.execute(
        "SELECT COUNT(*) FROM schema_migrations WHERE version=2"
    ).fetchone()[0] == 1

    # Validate FK enforcement and transaction-friendly idempotency constraints.
    connection.execute(
        "INSERT INTO player_profiles(player_id, display_name) VALUES ('test-player','Tester')"
    )
    connection.execute(
        "INSERT INTO npc_profiles(npc_id,name_key,archetype,home_zone) VALUES ('test-npc','npc.test','civilian','coast')"
    )
    connection.execute(
        """INSERT INTO npc_interaction_log
           (interaction_id,request_id,player_id,npc_id,interaction_kind)
           VALUES ('i1','request-1','test-player','test-npc','greeting')"""
    )
    try:
        connection.execute(
            """INSERT INTO npc_interaction_log
               (interaction_id,request_id,player_id,npc_id,interaction_kind)
               VALUES ('i2','request-1','test-player','test-npc','greeting')"""
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("Duplicate request_id was accepted")

    connection.execute(
        """INSERT INTO quest_definitions(quest_id,content_version,title_key,description_key)
           VALUES ('quest.test',1,'quest.test.title','quest.test.description')"""
    )
    connection.execute(
        """INSERT INTO quest_objectives
           (quest_id,content_version,objective_id,ordinal,objective_type,target_id,required_count)
           VALUES ('quest.test',1,'talk',0,'talk_to_npc','test-npc',1)"""
    )
    connection.execute(
        """INSERT INTO player_quest_objectives
           (player_id,quest_id,content_version,objective_id,current_count)
           VALUES ('test-player','quest.test',1,'talk',1)"""
    )
    connection.execute("PRAGMA foreign_key_check").fetchall()
    fk_errors = connection.execute("PRAGMA foreign_key_check").fetchall()
    assert not fk_errors, fk_errors
    connection.commit()
    connection.close()

print("DATABASE_SCHEMA_VALIDATION=PASS")
print("MIGRATIONS=1,2")
print("REQUIRED_RUNTIME_TABLES=9")
print("IDEMPOTENT_MIGRATION=PASS")
print("NPC_INTERACTION_AND_QUEST_FLOW=PASS")
