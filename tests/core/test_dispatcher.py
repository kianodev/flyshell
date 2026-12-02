# tests/core/test_dispatcher.py

from flyshell import BaseCmd, BasePlugin, core, data, get_ctx

import pytest

# --- execute_line ---


def test_execute_line_runs_both_on_semicolon(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 1

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("fail ; second")
    assert executed == ["fail", "second"]


def test_execute_line_runs_second_when_and_succeeds(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 0

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("ok && second")
    assert executed == ["ok", "second"]


def test_execute_line_short_circuits_on_and_failure(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 1

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("fail && success")
    assert executed == ["fail"]


def test_execute_line_short_circuits_on_or_success(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 0

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("first || second")
    assert executed == ["first"]


def test_execute_line_chaining_cascades(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 0 if raw_cmd == "ok" else 1

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("ok || fallback && never_run")
    assert executed == ["ok"]


# --- execute_single & log ---


def test_log_appends_utc_history_entry():
    core.log("echo hello")
    entries = data.get_history()
    assert len(entries) == 1
    assert entries[0]["command"] == "echo hello"
    assert entries[0]["timestamp"].endswith("Z")


def test_execute_single_invalid_shlex_syntax_returns_error(capsys):
    assert core.execute_single('echo "unclosed') == 1
    assert "Command Error: Invalid syntax." in capsys.readouterr().out


def test_execute_single_empty_input_returns_zero():
    assert core.execute_single("   ") == 0


def test_execute_single_help_flags_for_command_and_parent_cmd(capsys):
    assert core.execute_single("echo -h") == 0
    assert "Command: echo" in capsys.readouterr().out

    assert core.execute_single("fs --help") == 0
    assert "Command Family: fs" in capsys.readouterr().out


def test_execute_single_help_and_docs_flags_for_plugins(monkeypatch, capsys):
    class DocPlugin(BasePlugin):
        """Inline plugin docs."""

        name = "DocTool"

        def execute(self, args):
            return 0

    class BarePlugin:
        pass

    plugins = get_ctx().plugins
    monkeypatch.setitem(plugins, "doctool", DocPlugin({"plugin_name": "doctool"}))
    monkeypatch.setitem(plugins, "bare", BarePlugin())

    assert core.execute_single("doctool -h") == 0
    assert "Plugin: DocTool" in capsys.readouterr().out

    assert core.execute_single("bare -h") == 1
    assert "does not provide help details" in capsys.readouterr().out

    assert core.execute_single("doctool --docs") == 0
    assert "Inline plugin docs." in capsys.readouterr().out

    assert core.execute_single("bare --docs") == 1
    assert "has not provided documentation" in capsys.readouterr().out


def test_execute_single_command_min_args_exception_and_exit_codes(monkeypatch, capsys):
    class BrokenCmd(BaseCmd):
        name = "broken"
        min_args = 1

        def execute(self, args):
            if args[0] == "crash":
                raise RuntimeError("cmd boom")
            if args[0] == "exit0":
                return (-1, "bye")
            if args[0] == "exit1":
                return (-2, "fatal")
            return "not-a-tuple"

    monkeypatch.setitem(core.COMMAND_REGISTRY, "broken", BrokenCmd())

    assert core.execute_single("broken") == 1
    assert "requires at least 1 parameter" in capsys.readouterr().out

    assert core.execute_single("broken crash") == 1
    assert "Failed during execution of 'broken'" in capsys.readouterr().out

    assert core.execute_single("broken badret") == 1
    assert "Unknown exit code error occurred" in capsys.readouterr().out

    with pytest.raises(SystemExit) as exc0:
        core.execute_single("broken exit0")
    assert exc0.value.code == 0

    with pytest.raises(SystemExit) as exc1:
        core.execute_single("broken exit1")
    assert exc1.value.code == 1


def test_execute_single_does_not_log_history_command(monkeypatch):
    logged = []
    monkeypatch.setattr(core.dispatcher, "log", lambda cmd: logged.append(cmd))

    assert core.execute_single("history") == 0
    assert logged == []


def test_core_blocks_plugin_execution_when_keys_missing(monkeypatch, capsys):
    class IncompletePlugin(BasePlugin):
        api_keys = ["secret_key"]
        executed = False

        def execute(self, args):
            self.executed = True
            return 0

    ctx = {
        "plugin_name": "broken_keys",
        "plugin_dir_name": "broken_keys",
        "file_path": None,
        "env_path": str(get_ctx().env_path),
        "api_keys": {},
    }
    instance = IncompletePlugin(ctx)
    monkeypatch.setitem(get_ctx().plugins, "broken_keys", instance)
    exit_code = core.execute_single("broken_keys")
    assert exit_code == 1
    assert instance.executed is False
    assert "Missing required API key(s): secret_key" in capsys.readouterr().out


def test_core_allows_case_insensitive_required_keys(monkeypatch):
    class CasePlugin(BasePlugin):
        api_keys = ["API_TOKEN"]

        def execute(self, args):
            return 0

    instance = CasePlugin(
        {
            "plugin_name": "caseplug",
            "plugin_dir_name": "caseplug",
            "api_keys": {"api_token": "secret_123"},
        }
    )
    monkeypatch.setitem(get_ctx().plugins, "caseplug", instance)
    assert core.execute_single("caseplug") == 0


def test_execute_single_blocks_plugin_missing_dependencies(monkeypatch, capsys):
    class DepPlugin(BasePlugin):
        third_pty_libs = ["nonexistent_pkg_xyz"]

        def execute(self, args):
            return 0

    monkeypatch.setitem(
        get_ctx().plugins, "depplug", DepPlugin({"plugin_name": "depplug"})
    )
    assert core.execute_single("depplug") == 1
    out = capsys.readouterr().out
    assert "Missing dependency/dependencies: nonexistent_pkg_xyz" in out
    assert "sys pip install nonexistent_pkg_xyz" in out


def test_execute_single_plugin_exceptions_and_storage_autosave(monkeypatch, capsys):
    class StatefulPlugin(BasePlugin):
        def execute(self, args):
            if args == ["notimpl"]:
                raise NotImplementedError()
            if args == ["crash"]:
                raise ValueError("plugin crash")
            self.storage["count"] = 1
            return 0

    plugin = StatefulPlugin({"plugin_name": "stateful", "storage": {}})
    monkeypatch.setitem(get_ctx().plugins, "stateful", plugin)

    assert core.execute_single("stateful notimpl") == 1
    assert "has not implemented the execute method" in capsys.readouterr().out

    assert core.execute_single("stateful crash") == 1
    assert "crashed unexpectedly" in capsys.readouterr().out

    assert core.execute_single("stateful ok") == 0
    assert data.get_plugin_data("stateful", "count") == 1


def test_execute_single_unknown_command_returns_error(capsys):
    assert core.execute_single("totally_unknown_cmd") == 1
    assert "is not a recognised command" in capsys.readouterr().out


def test_execute_single_does_not_unload_plugin(monkeypatch):
    events = []

    class LifecyclePlugin(BasePlugin):
        def on_load(self):
            events.append("load")

        def execute(self, args):
            events.append("execute")
            return 0

        def on_unload(self):
            events.append("unload")

    monkeypatch.setattr(core.dispatcher, "log", lambda cmd: None)
    plugin = LifecyclePlugin({"plugin_name": "life"})
    monkeypatch.setattr(get_ctx(), "plugins", {"life": plugin})
    code = core.execute_single("life")
    assert code == 0
    assert events == ["load", "execute"]
