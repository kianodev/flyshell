# tests/builtin/db/test_db_del.py

from flyshell import BasePlugin, builtin, data, get_ctx
from flyshell.descriptors import confirm


def test_db_del_requires_target(capsys):
    assert builtin.Db().execute(["del"]) == 1
    out = capsys.readouterr().err
    assert "requires at least 1 argument" in out


def test_db_del_history_confirmed_and_cancelled(monkeypatch, capsys):
    data.append_history("dir", "2026-01-01T00:00:00Z")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert builtin.Db().execute(["del", "history"]) == 1
    assert "Action cancelled" in capsys.readouterr().out
    assert len(data.get_history()) == 1

    monkeypatch.setattr("builtins.input", lambda _: "Y")
    assert builtin.Db().execute(["purge", "HISTORY"]) == 0
    assert "Command history purged successfully" in capsys.readouterr().out
    assert data.get_history() == []


def test_db_del_plugin_missing_name(capsys):
    assert builtin.Db().execute(["del", "plugin"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Please specify a plugin name to purge" in captured.err


def test_db_del_plugin_confirmed_reloads_active_plugin_and_handles_missing(
    monkeypatch, capsys
):
    class DummyPlug(BasePlugin):
        def execute(self, args):
            return 0

    data.set_plugin_data("notes", "theme", "dark")
    plug = DummyPlug({"plugin_name": "notes", "storage": {"theme": "dark"}})
    monkeypatch.setitem(get_ctx().plugins, "notes", plug)

    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert builtin.Db().execute(["del", "plugin", "notes"]) == 1
    assert "Action cancelled" in capsys.readouterr().out
    assert plug.storage == {"theme": "dark"}

    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert builtin.Db().execute(["del", "plugin", "notes"]) == 0
    assert "purged successfully" in capsys.readouterr().out
    assert data.get_all_plugin_data("notes") == {}
    assert plug.storage == {}

    assert builtin.Db().execute(["del", "plugin", "nonexistent"]) == 1
    assert "No data found for plugin 'nonexistent'" in capsys.readouterr().err


def test_db_del_all_confirmed_reloads_plugins_and_preserves_auth(monkeypatch, capsys):
    class DummyPlug(BasePlugin):
        def execute(self, args):
            return 0

    data.set_auth("kiano", "hash123", "salt123")
    data.append_history("dir", "2026-01-01T00:00:00Z")
    data.set_plugin_data("notes", "k", "v")
    data.dump_cache()

    plug = DummyPlug({"plugin_name": "notes", "storage": {"k": "v"}})
    monkeypatch.setitem(get_ctx().plugins, "notes", plug)

    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert builtin.Db().execute(["del", "all"]) == 1
    assert "Action cancelled" in capsys.readouterr().out

    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert builtin.Db().execute(["del", "ALL"]) == 0
    assert "All non-auth system data purged successfully" in capsys.readouterr().out
    assert data.get_history() == []
    assert data.get_all_plugin_data("notes") == {}
    assert plug.storage == {}
    assert data.get_auth()["username"] == "kiano"


def test_db_del_non_tty_writes_stderr_and_returns_one(capsys):
    data.append_history("dir", "2026-01-01T00:00:00Z")
    confirm.bind("y\n")
    assert builtin.Db().execute(["del", "history"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "non-TTY stream" in captured.err
    assert len(data.get_history()) == 1


def test_db_del_unknown_target(capsys):
    assert builtin.Db().execute(["del", "invalid_target"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Unknown target 'invalid_target'" in captured.err
