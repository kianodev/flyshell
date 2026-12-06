# tests/data/cache/test_cache_dump.py

from flyshell.data import db_manager as db
from flyshell.data import StorageBuffer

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


def test_dump_handles_delete_then_set_and_purge_then_recreate(buffer, db_conn):
    ts = "2026-12-01T10:00:00Z"
    with db_conn:
        db_conn.execute(
            "INSERT INTO plugins (plugin_name, installed_at, is_enabled) VALUES (?, ?, 1)",
            ("notes", ts),
        )
        db_conn.execute(
            "INSERT INTO plugin_kv (plugin_name, key, value) VALUES (?, ?, ?)",
            ("notes", "old_key", '"stale"'),
        )
    buffer.purge_plugin("notes")
    buffer.delete_plugin_data("notes", "fresh_key")
    buffer.set_plugin_data("notes", "fresh_key", "alive", ts)
    buffer.dump(db_conn)

    kv_rows = db_conn.execute(
        "SELECT plugin_name, key, value FROM plugin_kv"
    ).fetchall()
    assert kv_rows == [("notes", "fresh_key", '"alive"')]


def test_dump_noop_when_clean_and_preserves_buffer_on_sql_error(buffer, db_conn):
    assert buffer.dump(db_conn)["total"] == 0
    buffer.set_config("safe_key", "safe_val")
    with db_conn:
        db_conn.execute("DROP TABLE core_config")
    with pytest.raises(sqlite3.OperationalError):
        buffer.dump(db_conn)
    assert buffer.is_dirty is True
    assert buffer.pending_summary()["config"] == 1
