# tests/core/test_dispatcher.py

from flyshell import constants as c
from flyshell import BasePlugin, core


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
        "env_path": str(c.ENV_PATH),
        "api_keys": {},
    }
    instance = IncompletePlugin(ctx)
    monkeypatch.setitem(c.PLUGINS, "broken_keys", instance)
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
    monkeypatch.setitem(c.PLUGINS, "caseplug", instance)
    assert core.execute_single("caseplug") == 0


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
    monkeypatch.setattr(c, "PLUGINS", {"life": plugin})
    code = core.execute_single("life")
    assert code == 0
    assert events == ["load", "execute"]
