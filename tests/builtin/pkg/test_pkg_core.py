# tests/builtin/pkg/test_pkg_core.py

from flyshell import BasePlugin, builtin, get_ctx


def test_pkg_dispatches_help_on_empty_args_and_help_flags(capsys):
    for args in ([], ["-h"], ["--help"]):
        assert builtin.Pkg().execute(args) == 0
        out = capsys.readouterr().out
        assert "Command Family: pkg" in out
        assert "api (alias: keys)" in out
        assert "plugins (alias: plugin)" in out


def test_pkg_family_alias_package_is_configured():
    assert "package" in builtin.Pkg.aliases


def test_pkg_subcommand_help_delegates_with_prefix(capsys):
    assert builtin.Pkg().execute(["api", "--help"]) == 0
    out = capsys.readouterr().out
    assert "Command: pkg api" in out
    assert "Parent: Part of the 'pkg' family of commands" in out


def test_pkg_unknown_subcommand(capsys):
    assert builtin.Pkg().execute(["unknown_cmd"]) == 1
    out = capsys.readouterr().err
    assert "Unknown subcommand" in out


def test_pkg_plugins_empty_populated_and_fallback_attributes(monkeypatch, capsys):
    assert builtin.Pkg().execute(["plugins"]) == 0
    out_empty = capsys.readouterr().out
    assert "No plugins installed." in out_empty
    assert "Total available plugins: 0" in out_empty

    class DummyPlug(BasePlugin):
        name = "Demo Plugin"
        description = "Helpful tool"

        def execute(self, args):
            return 0

    class BareObjectPlugin:
        pass

    monkeypatch.setitem(get_ctx().plugins, "demo", DummyPlug({"plugin_name": "demo"}))
    monkeypatch.setitem(get_ctx().plugins, "bare", BareObjectPlugin())

    assert builtin.Pkg().execute(["plugin"]) == 0
    out = capsys.readouterr().out
    assert "Plugin 'demo' [Demo Plugin]: Helpful tool" in out
    assert "Plugin 'bare' [bare]: No description provided." in out
    assert "Total available plugins: 2" in out
