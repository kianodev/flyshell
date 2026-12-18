# tests/builtin/db/test_db_core.py

from flyshell import builtin, data, get_ctx

import sqlite3


def test_db_dispatches_help_on_empty_args_and_help_flags(capsys):
    for args in ([], ["-h"], ["--help"]):
        assert builtin.Db().execute(args) == 0
        out = capsys.readouterr().out
        assert "Command Family: db" in out
        assert "dump (alias: flush, save)" in out


def test_db_family_alias_database_is_configured():
    assert "database" in builtin.Db.aliases


def test_db_unknown_subcommand(capsys):
    assert builtin.Db().execute(["unknown_sub"]) == 1
    out = capsys.readouterr().err
    assert "Unknown subcommand" in out


def test_db_subcommand_help_delegates_with_prefix(capsys):
    assert builtin.Db().execute(["dump", "--help"]) == 0
    out = capsys.readouterr().out
    assert "Command: db dump" in out
    assert "Parent: Part of the 'db' family of commands" in out


def test_db_dump_when_clean_returns_no_changes_message(capsys):
    assert builtin.Db().execute(["dump"]) == 0
    captured = capsys.readouterr()
    assert "No pending database changes to dump." in captured.out
    assert captured.err == ""


def test_db_dump_flushes_all_mutation_categories_to_sqlite(capsys):
    data.append_history("dir", "2026-12-01T20:00:00Z")
    data.set_config("theme", "dark")
    data.set_plugin_data("notes", "count", 5)
    data.get_buffer().set_auth("kiano", "hash123", "salt123", "2026-12-01T20:00:00Z")

    assert builtin.Db().execute(["dump"]) == 0
    out = capsys.readouterr().out
    assert "SUCCESS! Flushed pending changes to database:" in out
    assert "- History operations: 1" in out
    assert "- Config operations: 1" in out
    assert "- Plugin operations: 2" in out
    assert "- Auth operations: 1" in out
    assert "Total changes written: 5" in out
    assert data.get_cache_summary()["total"] == 0

    with sqlite3.connect(get_ctx().file_path) as conn:
        hist = conn.execute("SELECT command FROM cmd_history").fetchall()
        cfg = conn.execute("SELECT key, value FROM core_config").fetchall()
        kv = conn.execute("SELECT plugin_name, key, value FROM plugin_kv").fetchall()
        auth = conn.execute("SELECT username FROM auth").fetchall()

    assert hist == [("dir",)]
    assert cfg == [("theme", '"dark"')]
    assert kv == [("notes", "count", "5")]
    assert auth == [("kiano",)]


def test_db_dump_aliases_work_case_insensitively():
    data.set_config("a", 1)
    assert builtin.Db().execute(["FLUSH"]) == 0
    data.set_config("b", 2)
    assert builtin.Db().execute(["Save"]) == 0
