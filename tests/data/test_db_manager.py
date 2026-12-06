# tests/data/test_db_manager.py

from flyshell import data, get_ctx

from pathlib import Path
import os
import sqlite3


def test_database_initialises_with_user_version_and_is_idempotent():
    data.initialise()
    with sqlite3.connect(get_ctx().file_path) as conn:
        version = conn.execute("PRAGMA user_version;").fetchone()[0]
    assert version == 1

    # Clearing initialised_dbs still skips DDL when user_version is already 1
    get_ctx().initialised_dbs.clear()
    data.initialise()
    assert str(get_ctx().file_path) in get_ctx().initialised_dbs


def test_get_connection_memory_enables_foreign_keys_without_creating_file(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    with data.get_connection(":memory:") as conn:
        fk_enabled = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
    assert fk_enabled == 1
    assert not (tmp_path / ":memory:").exists()


def test_dump_cache_noop_when_clean_does_not_create_db_file(tmp_path):
    target_db = tmp_path / "untouched.db"
    summary = data.dump_cache(target_db)
    assert summary["total"] == 0
    assert not target_db.exists()


def test_dump_all_caches_and_clear_all_caches(tmp_path):
    db_a = tmp_path / "a.db"
    db_b = tmp_path / "b.db"
    db_clean = tmp_path / "clean.db"

    data.append_history("dir", "2026-12-01T10:00:00Z", filename=db_a)
    data.set_config("theme", "dark", filename=db_b)
    data.get_buffer(db_clean)

    totals = data.dump_all_caches()
    assert totals == {
        "history": 1,
        "config": 1,
        "plugins": 0,
        "auth": 0,
        "total": 2,
    }
    assert not db_clean.exists()
    assert data.get_history(filename=db_a)[0]["command"] == "dir"
    assert data.get_config("theme", filename=db_b) == "dark"

    data.set_config("k1", "v1", filename=db_a)
    data.set_config("k2", "v2", filename=db_b)
    data.clear_all_caches()
    assert get_ctx().db_buffers == {}
    assert data.get_config("k1", filename=db_a) is None
    assert data.get_config("k2", filename=db_b) is None


def test_get_storage_size_missing_and_byte_units(tmp_path, monkeypatch):
    missing = tmp_path / "missing.db"
    assert data.get_storage_size(missing) == "File not found"
    small = tmp_path / "small.db"
    small.write_bytes(b"x" * 512)
    assert data.get_storage_size(small) == "512 B"
    medium = tmp_path / "medium.db"
    medium.write_bytes(b"x" * 2048)
    assert data.get_storage_size(medium) == "2.00 KB"
    large = tmp_path / "large.db"
    large.write_bytes(b"x" * (2 * 1024 * 1024))
    assert data.get_storage_size(large) == "2.00 MB"

    gig = tmp_path / "gig.db"
    gig.write_bytes(b"x")
    tera = tmp_path / "tera.db"
    tera.write_bytes(b"x")

    real_stat = Path.stat

    def fake_stat(self, *args, **kwargs):
        if self == gig:
            return os.stat_result((0, 0, 0, 0, 0, 0, 3 * (1024**3), 0, 0, 0))
        if self == tera:
            return os.stat_result((0, 0, 0, 0, 0, 0, 2 * (1024**4), 0, 0, 0))
        return real_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", fake_stat)
    assert data.get_storage_size(gig) == "3.00 GB"
    assert data.get_storage_size(tera) == "2.00 TB"
