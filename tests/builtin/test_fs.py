# tests/builtin/test_fs.py

from flyshell import constants as c
from flyshell import BasePlugin, builtin, data, misc


def test_fs_dispatches_version():
    code, msg = builtin.Fs().execute(["version"])
    assert code == 0
    assert "Flyshell Version" in msg


def test_fs_dispatches_licence():
    code, msg = builtin.Fs().execute(["licence"])
    assert code == 0
    assert "MIT Licence" in msg


def test_fs_dispatches_license_alias():
    code, msg = builtin.Fs().execute(["license"])
    assert code == 0
    assert "MIT Licence" in msg


def test_fs_unknown_subcommand():
    code, msg = builtin.Fs().execute(["unknown_cmd"])
    assert code == 1
    assert "Unknown subcommand" in msg


# --- FsDel ---


def test_fs_del_requires_target():
    code, msg = builtin.Fs().execute(["del"])
    assert code == 1
    assert "requires at least 1 argument" in msg


def test_fs_del_history_confirmed_and_cancelled(monkeypatch):
    data.append_history("dir", "2026-01-01T00:00:00Z")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code, msg = builtin.Fs().execute(["del", "history"])
    assert code == 1
    assert "Action cancelled" in msg
    assert len(data.get_history()) == 1

    monkeypatch.setattr("builtins.input", lambda _: "y")
    code, msg = builtin.Fs().execute(["purge", "history"])
    assert code == 0
    assert "Command history purged successfully" in msg
    assert data.get_history() == []


def test_fs_del_plugin_missing_name():
    code, msg = builtin.Fs().execute(["del", "plugin"])
    assert code == 1
    assert "Please specify a plugin name to purge" in msg


def test_fs_del_plugin_found_not_found_and_cancelled(monkeypatch):
    data.set_plugin_data("notes", "theme", "dark")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code, msg = builtin.Fs().execute(["del", "plugin", "notes"])
    assert code == 1
    assert "Action cancelled" in msg

    monkeypatch.setattr("builtins.input", lambda _: "y")
    code, msg = builtin.Fs().execute(["del", "plugin", "notes"])
    assert code == 0
    assert "purged successfully" in msg
    assert data.get_all_plugin_data("notes") == {}

    code, msg = builtin.Fs().execute(["del", "plugin", "nonexistent"])
    assert code == 1
    assert "No data found for plugin 'nonexistent'" in msg


def test_fs_del_all_confirmed_and_cancelled(monkeypatch):
    data.append_history("dir", "2026-01-01T00:00:00Z")
    data.set_plugin_data("notes", "k", "v")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code, msg = builtin.Fs().execute(["del", "all"])
    assert code == 1
    assert "Action cancelled" in msg

    monkeypatch.setattr("builtins.input", lambda _: "y")
    code, msg = builtin.Fs().execute(["del", "all"])
    assert code == 0
    assert "All non-auth system data purged successfully" in msg
    assert data.get_history() == []
    assert data.get_all_plugin_data("notes") == {}


def test_fs_del_unknown_target():
    code, msg = builtin.Fs().execute(["del", "invalid_target"])
    assert code == 1
    assert "Unknown target 'invalid_target'" in msg


# --- FsInfo, FsPlugins, FsSeason, FsStatus ---


def test_fs_info_displays_system_details():
    code, msg = builtin.Fs().execute(["info"])
    assert code == 0
    assert "Flyshell System Information:" in msg
    assert c.VERSION in msg
    assert c.HOST_OS in msg


def test_fs_plugins_empty_and_populated(monkeypatch):
    code, msg = builtin.Fs().execute(["plugins"])
    assert code == 0
    assert "No plugins installed." in msg
    assert "Total available plugins: 0" in msg

    class DummyPlug(BasePlugin):
        name = "Demo Plugin"
        description = "Helpful tool"

        def execute(self, args):
            return 0

    monkeypatch.setitem(c.PLUGINS, "demo", DummyPlug({"plugin_name": "demo"}))
    code, msg = builtin.Fs().execute(["plugin"])
    assert code == 0
    assert "Plugin 'demo' [Demo Plugin]: Helpful tool" in msg
    assert "Total available plugins: 1" in msg


def test_fs_season_inactive_and_active(monkeypatch):
    monkeypatch.setattr(misc, "get_season", lambda return_icons=False: "")
    code, msg = builtin.Fs().execute(["season"])
    assert code == 0
    assert "No seasonal modes are active at present." in msg

    def fake_season(return_icons=False):
        return "🎃👻" if return_icons else "Halloween"

    monkeypatch.setattr(misc, "get_season", fake_season)
    code, msg = builtin.Fs().execute(["season"])
    assert code == 0
    assert "Current seasonal mode: Halloween 🎃👻" in msg


def test_fs_status_displays_runtime_metrics(monkeypatch):
    data.set_auth("kiano", "hash", "salt")
    data.append_history("fs status", "2026-01-01T00:00:00Z")
    monkeypatch.setattr(c, "SESSION_CMD_COUNT", 7)

    code, msg = builtin.Fs().execute(["status"])
    assert code == 0
    assert "User: 'kiano'" in msg
    assert "Commands (Session): 7" in msg
    assert "Commands (Lifetime): 1" in msg
    assert f"Flyshell Version {c.VERSION}" in msg
