# tests/data/test_cache.py

from flyshell.data import db_manager as db
from flyshell.data.indev.cache import StorageBuffer

import sqlite3
import pytest


@pytest.fixture
def buffer() -> StorageBuffer:
    return StorageBuffer()


@pytest.fixture
def db_conn(tmp_path) -> sqlite3.Connection:
    db_file = tmp_path / "test_cache.db"
    init_set: set[str] = set()
    db.initialise(db_file, initialised=init_set)
    conn = db.get_connection(db_file)
    yield conn
    conn.close()


def test_initial_buffer_is_clean(buffer):
    assert buffer.is_dirty is False
    assert buffer.pending_summary() == {
        "history": 0,
        "config": 0,
        "plugins": 0,
        "auth": 0,
        "total": 0,
    }


def test_clear_discards_all_pending_mutations_and_returns_counts(buffer):
    buffer.append_history("dir", "2026-12-01T10:00:00Z")
    buffer.set_config("theme", "dark")
    buffer.set_plugin_data("weather", "units", "metric", "2026-12-01T10:00:00Z")
    buffer.set_auth("kiano", "hash", "salt", "2026-12-01T10:00:00Z")
    assert buffer.is_dirty is True
    discarded = buffer.clear()
    assert discarded == {
        "history": 1,
        "config": 1,
        "plugins": 2,
        "auth": 1,
        "total": 5,
    }
    assert buffer.is_dirty is False
    assert buffer.pending_summary()["total"] == 0


def test_history_merge_and_clear_semantics(buffer):
    persisted = [
        {"command": "cd /", "timestamp": "2026-12-01T09:00:00Z"},
        {"command": "dir", "timestamp": "2026-12-01T09:01:00Z"},
    ]
    buffer.append_history("echo hi", "2026-12-01T09:02:00Z")
    assert [e["command"] for e in buffer.merge_history(persisted)] == [
        "cd /",
        "dir",
        "echo hi",
    ]
    assert [e["command"] for e in buffer.merge_history(persisted, limit=2)] == [
        "dir",
        "echo hi",
    ]
    buffer.clear_history()
    assert buffer.merge_history(persisted) == []
    buffer.append_history("fs status", "2026-12-01T09:03:00Z")
    assert [e["command"] for e in buffer.merge_history(persisted)] == ["fs status"]


def test_config_upserts_tombstones_and_deepcopy_isolation(buffer):
    nested = {"nested": [1, 2]}
    buffer.set_config("prefs", nested)
    nested["nested"].append(3)
    assert buffer.resolve_config("prefs", False, None) == {"nested": [1, 2]}
    assert (
        buffer.resolve_config("missing", False, None, default="fallback") == "fallback"
    )
    assert buffer.resolve_config("persisted_only", True, "saved") == "saved"
    assert buffer.delete_config("prefs") is True
    assert buffer.delete_config("persisted_only") is False
    assert (
        buffer.resolve_config("prefs", True, "old_disk_val", default="gone") == "gone"
    )
    assert (
        buffer.resolve_config("persisted_only", True, "saved", default="gone") == "gone"
    )
    buffer.set_config("persisted_only", "restored")
    assert buffer.resolve_config("persisted_only", True, "saved") == "restored"


def test_plugin_kv_merge_tombstones_and_purge_lifecycle(buffer):
    ts = "2026-12-01T10:00:00Z"
    persisted_weather = {"units": "metric", "city": "London"}
    buffer.set_plugin_data("weather", "city", "Manchester", ts)
    buffer.delete_plugin_data("weather", "units")
    merged = buffer.merge_all_plugin_data("weather", persisted_weather)
    assert merged == {"city": "Manchester"}
    assert buffer.resolve_plugin_data("weather", "units", True, "metric", "C") == "C"
    assert (
        buffer.resolve_plugin_data("weather", "city", True, "London", "None")
        == "Manchester"
    )
    assert buffer.purge_plugin("weather") is True
    assert buffer.merge_all_plugin_data("weather", persisted_weather) == {}
    buffer.set_plugin_data("weather", "theme", "dark", ts)
    assert buffer.merge_all_plugin_data("weather", persisted_weather) == {
        "theme": "dark"
    }


def test_purge_all_plugins_masks_everything_until_new_writes(buffer):
    ts = "2026-12-01T10:00:00Z"
    buffer.set_plugin_data("notes", "a", 1, ts)
    buffer.purge_all_plugin_data()
    assert buffer.merge_all_plugin_data("notes", {"old": 99}) == {}
    assert buffer.merge_all_plugin_data("other", {"x": "y"}) == {}
    buffer.set_plugin_data("notes", "b", 2, ts)
    assert buffer.merge_all_plugin_data("notes", {"old": 99}) == {"b": 2}


def test_auth_buffer_lifecycle(buffer):
    persisted = {
        "username": "kianodev",
        "hash": "old_hash",
        "salt": "old_salt",
        "created_at": "2026-10-12T00:00:00Z",
    }
    assert buffer.resolve_auth(persisted) == persisted
    buffer.set_auth("kianodev", "new_hash", "new_salt", "2026-12-01T10:00:00Z")
    assert buffer.resolve_auth(persisted)["hash"] == "new_hash"
    assert buffer.clear_auth() is True
    assert buffer.resolve_auth(persisted) is None


def test_dump_flushes_all_subsystems_and_resets_buffer(buffer, db_conn):
    ts = "2026-12-01T10:00:00Z"
    with db_conn:
        db_conn.execute(
            "INSERT INTO cmd_history (command, timestamp) VALUES (?, ?)",
            ("old_cmd", ts),
        )
        db_conn.execute(
            "INSERT INTO core_config (key, value) VALUES (?, ?)",
            ("obsolete_cfg", '"bye"'),
        )
        db_conn.execute(
            "INSERT INTO plugins (plugin_name, installed_at, is_enabled) VALUES (?, ?, 1)",
            ("stale_plug", ts),
        )
        db_conn.execute(
            "INSERT INTO plugin_kv (plugin_name, key, value) VALUES (?, ?, ?)",
            ("stale_plug", "k", '"v"'),
        )
    buffer.clear_history()
    buffer.append_history("new_cmd_1", ts)
    buffer.append_history("new_cmd_2", ts)
    buffer.delete_config("obsolete_cfg")
    buffer.set_config("theme", "dark")
    buffer.purge_plugin("stale_plug")
    buffer.set_plugin_data("notes", "tags", ["v1.7", "cache"], ts)
    buffer.set_auth("kiano", "h123", "s123", ts)
    flushed = buffer.dump(db_conn)
    assert flushed["total"] == 9
    assert buffer.is_dirty is False
    hist_rows = db_conn.execute(
        "SELECT command FROM cmd_history ORDER BY id"
    ).fetchall()
    assert [r[0] for r in hist_rows] == ["new_cmd_1", "new_cmd_2"]
    cfg_rows = dict(db_conn.execute("SELECT key, value FROM core_config").fetchall())
    assert cfg_rows == {"theme": '"dark"'}
    plug_rows = db_conn.execute("SELECT plugin_name FROM plugins").fetchall()
    assert [r[0] for r in plug_rows] == ["notes"]
    kv_rows = db_conn.execute(
        "SELECT plugin_name, key, value FROM plugin_kv"
    ).fetchall()
    assert kv_rows == [("notes", "tags", '["v1.7", "cache"]')]
    auth_row = db_conn.execute(
        "SELECT username, hash, salt FROM auth WHERE id = 1"
    ).fetchone()
    assert auth_row == ("kiano", "h123", "s123")


def test_dump_noop_when_clean_and_preserves_buffer_on_sql_error(buffer, db_conn):
    assert buffer.dump(db_conn)["total"] == 0
    buffer.set_config("safe_key", "safe_val")
    with db_conn:
        db_conn.execute("DROP TABLE core_config")
    with pytest.raises(sqlite3.OperationalError):
        buffer.dump(db_conn)
    assert buffer.is_dirty is True
    assert buffer.pending_summary()["config"] == 1
