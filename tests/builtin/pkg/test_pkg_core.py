# tests/builtin/pkg/test_pkg_core.py

from flyshell import BasePlugin, builtin, get_ctx


def test_pkg_dispatches_help_on_empty_args_and_help_flags(capsys):
    for args in ([], ["-h"], ["--help"]):
        code, msg = builtin.Pkg().execute(args)
        assert code == 0
        assert msg == ""
        out = capsys.readouterr().out
        assert "Command Family: pkg" in out
        assert "api (alias: keys)" in out
        assert "plugins (alias: plugin)" in out


def test_pkg_family_alias_package_is_configured():
    assert "package" in builtin.Pkg.aliases


def test_pkg_subcommand_help_delegates_with_prefix(capsys):
    code, msg = builtin.Pkg().execute(["api", "--help"])
    assert code == 0
    assert msg == ""
    out = capsys.readouterr().out
    assert "Command: pkg api" in out
    assert "Parent: Part of the 'pkg' family of commands" in out


def test_pkg_unknown_subcommand():
    code, msg = builtin.Pkg().execute(["unknown_cmd"])
    assert code == 1
    assert "Unknown subcommand 'unknown_cmd'" in msg


def test_pkg_plugins_empty_populated_and_fallback_attributes(monkeypatch):
    code, msg = builtin.Pkg().execute(["plugins"])
    assert code == 0
    assert "No plugins installed." in msg
    assert "Total available plugins: 0" in msg

    class DummyPlug(BasePlugin):
        name = "Demo Plugin"
        description = "Helpful tool"

        def execute(self, args):
            return 0

    class BareObjectPlugin:
        pass

    monkeypatch.setitem(get_ctx().plugins, "demo", DummyPlug({"plugin_name": "demo"}))
    monkeypatch.setitem(get_ctx().plugins, "bare", BareObjectPlugin())

    code, msg = builtin.Pkg().execute(["plugin"])
    assert code == 0
    assert "Plugin 'demo' [Demo Plugin]: Helpful tool" in msg
    assert "Plugin 'bare' [bare]: No description provided." in msg
    assert "Total available plugins: 2" in msg
