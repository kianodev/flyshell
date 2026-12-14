# tests/builtin/db/test_db_del.py

from flyshell import BasePlugin, builtin, data, get_ctx


def test_db_del_requires_target(capsys):
    assert builtin.Db().execute(["del"]) == 1
    out = capsys.readouterr().err
    assert "requires at least 1 argument" in out


def test_db_del_history_confirmed_and_cancelled(monkeypatch):
    data.append_history("dir", "2026-01-01T00:00:00Z")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code, msg = builtin.Db().execute(["del", "history"])
    assert code == 1
    assert "Action cancelled" in msg
    assert len(data.get_history()) == 1

    monkeypatch.setattr("builtins.input", lambda _: "Y")
    code, msg = builtin.Db().execute(["purge", "HISTORY"])
    assert code == 0
    assert "Command history purged successfully" in msg
    assert data.get_history() == []


def test_db_del_plugin_missing_name():
    code, msg = builtin.Db().execute(["del", "plugin"])
    assert code == 1
    assert "Please specify a plugin name to purge" in msg


def test_db_del_plugin_confirmed_reloads_active_plugin_and_handles_missing(
    monkeypatch,
):
    class DummyPlug(BasePlugin):
        def execute(self, args):
            return 0

    data.set_plugin_data("notes", "theme", "dark")
    plug = DummyPlug({"plugin_name": "notes", "storage": {"theme": "dark"}})
    monkeypatch.setitem(get_ctx().plugins, "notes", plug)

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code, msg = builtin.Db().execute(["del", "plugin", "notes"])
    assert code == 1
    assert "Action cancelled" in msg
    assert plug.storage == {"theme": "dark"}

    monkeypatch.setattr("builtins.input", lambda _: "y")
    code, msg = builtin.Db().execute(["del", "plugin", "notes"])
    assert code == 0
    assert "purged successfully" in msg
    assert data.get_all_plugin_data("notes") == {}
    assert plug.storage == {}

    code, msg = builtin.Db().execute(["del", "plugin", "nonexistent"])
    assert code == 1
    assert "No data found for plugin 'nonexistent'" in msg


def test_db_del_all_confirmed_reloads_plugins_and_preserves_auth(monkeypatch):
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
    code, msg = builtin.Db().execute(["del", "all"])
    assert code == 1
    assert "Action cancelled" in msg

    monkeypatch.setattr("builtins.input", lambda _: "y")
    code, msg = builtin.Db().execute(["del", "ALL"])
    assert code == 0
    assert "All non-auth system data purged successfully" in msg
    assert data.get_history() == []
    assert data.get_all_plugin_data("notes") == {}
    assert plug.storage == {}
    assert data.get_auth()["username"] == "kiano"


def test_db_del_unknown_target():
    code, msg = builtin.Db().execute(["del", "invalid_target"])
    assert code == 1
    assert "Unknown target 'invalid_target'" in msg
