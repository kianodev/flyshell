# tests/builtin/test_pkg.py

from flyshell import BasePlugin, builtin, get_ctx


def test_pkg_dispatches_help_on_empty_args(capsys):
    code, _ = builtin.Pkg().execute([])
    assert code == 0
    out = capsys.readouterr().out
    assert "Command Family: pkg" in out
    assert "api (alias: keys)" in out


def test_pkg_unknown_subcommand():
    code, msg = builtin.Pkg().execute(["unknown_cmd"])
    assert code == 1
    assert "Unknown subcommand 'unknown_cmd'" in msg


def test_pkg_api_unknown_target():
    code, msg = builtin.Pkg().execute(["api", "invalid_action"])
    assert code == 1
    assert "Unknown target 'invalid_action'" in msg


def test_pkg_api_add_and_edit_keys():
    code, msg = builtin.Pkg().execute(
        ["api", "add", "weather", "api_key", "secret", "val"]
    )
    assert code == 0
    assert "Added key 'weather_API_KEY'" in msg
    assert "weather_API_KEY=secret val" in get_ctx().env_path.read_text(
        encoding="utf-8"
    )

    code, msg = builtin.Pkg().execute(["keys", "edit", "weather", "api_key", "updated"])
    assert code == 0
    assert "Updated key 'weather_API_KEY'" in msg


def test_pkg_api_add_missing_args_returns_error():
    code, msg = builtin.Pkg().execute(["api", "add", "weather", "only_two_args"])
    assert code == 1
    assert "Define a package name, a key name and a value." in msg


def test_pkg_api_del_and_rm_keys():
    get_ctx().env_path.write_text("weather_API_KEY=secret\n", encoding="utf-8")

    code, msg = builtin.Pkg().execute(["api", "del", "weather", "api_key"])
    assert code == 0
    assert "Removed key 'weather_API_KEY'" in msg

    code, msg = builtin.Pkg().execute(["api", "rm", "weather", "api_key"])
    assert code == 1
    assert "not found" in msg


def test_pkg_api_del_missing_args_returns_error():
    code, msg = builtin.Pkg().execute(["api", "del", "weather"])
    assert code == 1
    assert "Define a package name and a key name for deletion." in msg


def test_pkg_api_all_keys():
    get_ctx().env_path.write_text("dummy_token=123\n", encoding="utf-8")
    code, msg = builtin.Pkg().execute(["api", "view"])
    assert code == 0
    assert "dummy_token = 123" in msg


def test_pkg_api_plugin_keys():
    get_ctx().env_path.write_text(
        "weather_key=secret\nother_key=skip\n", encoding="utf-8"
    )
    code, msg = builtin.Pkg().execute(["api", "view", "weather"])
    assert code == 0
    assert "key = secret" in msg
    assert "other_key" not in msg


def test_pkg_plugins_empty_and_populated(monkeypatch):
    code, msg = builtin.Pkg().execute(["plugins"])
    assert code == 0
    assert "No plugins installed." in msg
    assert "Total available plugins: 0" in msg

    class DummyPlug(BasePlugin):
        name = "Demo Plugin"
        description = "Helpful tool"

        def execute(self, args):
            return 0

    monkeypatch.setitem(get_ctx().plugins, "demo", DummyPlug({"plugin_name": "demo"}))
    code, msg = builtin.Pkg().execute(["plugin"])
    assert code == 0
    assert "Plugin 'demo' [Demo Plugin]: Helpful tool" in msg
    assert "Total available plugins: 1" in msg
