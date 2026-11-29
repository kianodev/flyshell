# tests/data/test_db_manager.py

from flyshell import constants as c
from flyshell import data

import sqlite3


def test_database_initialises_with_user_version():
    data.initialise()
    with sqlite3.connect(c.FILE_PATH) as conn:
        version = conn.execute("PRAGMA user_version;").fetchone()[0]
    assert version == 1
