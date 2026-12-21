#!/usr/bin/env python3
"""Validate Accra Streets' authored SQLite schema and data catalogues."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_SCHEMA = ROOT / "Database" / "schema.sql"
EVENTS = ROOT / "Database" / "world_events.json"
AVATARS = ROOT / "Database" / "avatar_mesh_animation_catalogue.json"
WEATHER = ROOT / "Database" / "weather_profiles.json"

REQUIRED_TABLES = {
    "schema_migrations", "player_profiles", "avatar_loadouts", "inventory_items", "inventory_ledger",
    "wallet_ledger", "owned_assets", "world_state", "npc_profiles",
    "npc_relationships", "mission_progress", "discovered_events", "vehicle_state",
    "save_snapshots", "content_registry",
}


def load_json(path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(DB_SCHEMA.read_text(encoding="utf-8"))

    tables = {
        row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    missing = REQUIRED_TABLES - tables
    if missing:
        raise SystemExit(f"Missing database tables: {sorted(missing)}")
    print(f"PASS: SQLite schema creates {len(REQUIRED_TABLES)} required tables")

    connection.execute(
        "INSERT INTO player_profiles(player_id, display_name) VALUES(?, ?)",
        ("validation-player", "Test Player"),
    )
    connection.execute(
        "INSERT INTO avatar_loadouts(loadout_id, player_id, slot, archetype, body_variant, head_variant, is_active) VALUES(?,?,?,?,?,?,1)",
        ("avatar-a", "validation-player", 0, "human_biped", "body-a", "head-a"),
    )
    try:
        connection.execute(
            "INSERT INTO avatar_loadouts(loadout_id, player_id, slot, archetype, body_variant, head_variant, is_active) VALUES(?,?,?,?,?,?,1)",
            ("avatar-b", "validation-player", 1, "human_biped", "body-b", "head-b"),
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise SystemExit("Active-avatar uniqueness constraint was not enforced")

    try:
        connection.execute(
            "INSERT INTO inventory_items(item_id, player_id, item_definition, quantity) VALUES(?,?,?,0)",
            ("invalid-item", "validation-player", "invalid"),
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise SystemExit("Inventory positive-quantity constraint was not enforced")
    print("PASS: foreign keys and key player/inventory constraints")

    connection.execute(
        "INSERT INTO wallet_ledger(transaction_id, player_id, amount_minor, currency_code, reason_code, idempotency_key) VALUES(?,?,?,?,?,?)",
        ("wallet-1", "validation-player", 125, "GHS", "mission_reward", "mission:demo:reward"),
    )
    try:
        connection.execute(
            "INSERT INTO wallet_ledger(transaction_id, player_id, amount_minor, currency_code, reason_code, idempotency_key) VALUES(?,?,?,?,?,?)",
            ("wallet-2", "validation-player", 125, "GHS", "mission_reward", "mission:demo:reward"),
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise SystemExit("Wallet idempotency key was not enforced")

    connection.execute(
        "INSERT INTO inventory_ledger(transaction_id, player_id, item_definition, quantity_delta, reason_code, idempotency_key) VALUES(?,?,?,?,?,?)",
        ("item-tx-1", "validation-player", "test_item", 1, "mission_reward", "mission:demo:item"),
    )
    try:
        connection.execute(
            "INSERT INTO inventory_ledger(transaction_id, player_id, item_definition, quantity_delta, reason_code, idempotency_key) VALUES(?,?,?,?,?,?)",
            ("item-tx-2", "validation-player", "test_item", 1, "mission_reward", "mission:demo:item"),
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise SystemExit("Inventory idempotency key was not enforced")
    print("PASS: currency and inventory reward idempotency keys")

    event_catalogue = load_json(EVENTS)
    events = event_catalogue.get("events", [])
    event_ids = [event.get("id") for event in events]
    if not events or any(not item for item in event_ids) or len(set(event_ids)) != len(event_ids):
        raise SystemExit("World event catalogue is empty or has missing/duplicate IDs")
    for event in events:
        for key in ("category", "rarity", "cooldown_minutes", "trigger", "beats", "choices"):
            if key not in event:
                raise SystemExit(f"Event {event.get('id')} is missing {key}")
        if not isinstance(event["beats"], list) or not isinstance(event["choices"], list):
            raise SystemExit(f"Event {event['id']} beats/choices must be arrays")
    print(f"PASS: {len(events)} unique world events")

    avatar_catalogue = load_json(AVATARS)
    families = avatar_catalogue.get("avatar_families", [])
    family_ids = [family.get("id") for family in families]
    if not families or len(set(family_ids)) != len(family_ids):
        raise SystemExit("Avatar family catalogue is empty or has duplicate IDs")
    if not avatar_catalogue.get("animation_tags"):
        raise SystemExit("Animation tag catalogue is empty")
    print(f"PASS: {len(families)} avatar rig families and {len(avatar_catalogue['animation_tags'])} animation tags")

    weather_catalogue = load_json(WEATHER)
    profiles = weather_catalogue.get("weather_profiles", [])
    weather_ids = [profile.get("id") for profile in profiles]
    if not profiles or len(set(weather_ids)) != len(weather_ids):
        raise SystemExit("Weather catalogue is empty or has duplicate profile IDs")
    for profile in profiles:
        duration = profile.get("duration_seconds", [])
        if len(duration) != 2 or duration[0] <= 0 or duration[1] < duration[0]:
            raise SystemExit(f"Weather profile {profile.get('id')} has invalid duration")
        if profile.get("selection_weight", 0) < 0 or not profile.get("sky"):
            raise SystemExit(f"Weather profile {profile.get('id')} has invalid weight or sky")
    print(f"PASS: {len(profiles)} unique weather profiles")

    connection.close()


if __name__ == "__main__":
    main()
