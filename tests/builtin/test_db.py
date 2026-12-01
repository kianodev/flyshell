# tests/builtin/test_db.py

from flyshell import constants as c
from flyshell import builtin, data

import sqlite3


def test_db_dispatches_help_on_empty_args(capsys):
    code, _ = builtin.Db().execute([])
    assert code == 0
    out = capsys.readouterr().out
    assert "Command Family: db" in out
    assert "dump (alias: flush, save)" in out


def test_db_unknown_subcommand():
    code, msg = builtin.Db().execute(["unknown_sub"])
    assert code == 1
    assert "Unknown subcommand 'unknown_sub'" in msg


def test_db_dump_when_clean_returns_no_changes_message():
    code, msg = builtin.Db().execute(["dump"])
    assert code == 0
    assert "No pending database changes to dump." in msg


def test_db_dump_flushes_pending_mutations_to_sqlite():
    data.append_history("dir", "2026-12-01T20:00:00Z")
    data.set_config("theme", "dark")
    data.set_plugin_data("notes", "count", 5)
    code, msg = builtin.Db().execute(["dump"])
    assert code == 0
    assert "SUCCESS! Flushed pending changes to database:" in msg
    assert "Total changes written: 4" in msg
    assert data.get_cache_summary()["total"] == 0
    with sqlite3.connect(c.FILE_PATH) as conn:
        hist = conn.execute("SELECT command FROM cmd_history").fetchall()
        cfg = conn.execute("SELECT key, value FROM core_config").fetchall()
        kv = conn.execute("SELECT plugin_name, key, value FROM plugin_kv").fetchall()
    assert hist == [("dir",)]
    assert cfg == [("theme", '"dark"')]
    assert kv == [("notes", "count", "5")]


def test_db_dump_aliases_work():
    data.set_config("a", 1)
    assert builtin.Db().execute(["flush"])[0] == 0
    data.set_config("b", 2)
    assert builtin.Db().execute(["save"])[0] == 0
