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


def test_db_clear_when_clean_returns_no_changes_message():
    code, msg = builtin.Db().execute(["clear"])
    assert code == 0
    assert "No pending database changes to clear." in msg


def test_db_clear_rejects_unknown_argument():
    code, msg = builtin.Db().execute(["clear", "--bad-flag"])
    assert code == 1
    assert "Unknown argument '--bad-flag'" in msg


def test_db_clear_confirmation_cancel_and_confirm(monkeypatch):
    data.set_config("theme", "dark")
    data.append_history("dir", "2026-12-01T20:15:00Z")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel, msg_cancel = builtin.Db().execute(["clear"])
    assert code_cancel == 1
    assert "Action cancelled." in msg_cancel
    assert data.get_config("theme") == "dark"
    monkeypatch.setattr("builtins.input", lambda _: "y")
    code_ok, msg_ok = builtin.Db().execute(["clear"])
    assert code_ok == 0
    assert "SUCCESS! Discarded uncommitted database changes:" in msg_ok
    assert "Total changes discarded: 2" in msg_ok
    assert data.get_config("theme") is None
    assert data.get_history() == []


def test_db_clear_force_skips_prompt_and_reloads_plugin_storage(monkeypatch):
    from flyshell import BasePlugin

    class DummyPlug(BasePlugin):
        def execute(self, args):
            return 0

    data.set_plugin_data("notes", "saved_key", "persisted")
    data.dump_cache()
    plug = DummyPlug({"plugin_name": "notes", "storage": {"saved_key": "persisted"}})
    monkeypatch.setitem(c.PLUGINS, "notes", plug)
    plug.set_data("temp_key", "uncommitted")
    assert plug.get_data("temp_key") == "uncommitted"
    code, msg = builtin.Db().execute(["discard", "-f"])
    assert code == 0
    assert "Total changes discarded: 3" in msg
    assert plug.storage == {"saved_key": "persisted"}
