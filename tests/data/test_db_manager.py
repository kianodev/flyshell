# tests/data/test_db_manager.py

from flyshell import constants as c
from flyshell import data

import sqlite3


def test_database_initialises_with_user_version():
    data.initialise()
    with sqlite3.connect(c.FILE_PATH) as conn:
        version = conn.execute("PRAGMA user_version;").fetchone()[0]
    assert version == 1


def test_get_storage_size_missing_and_byte_units(tmp_path):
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
