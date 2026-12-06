# tests/core/dispatcher/test_dispatcher_plugins.py

from flyshell import BasePlugin, core, data, get_ctx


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


def test_execute_single_plugin_return_codes_and_nested_storage_autosave(monkeypatch):
    saves = []

    class ReturnAndNestedPlugin(BasePlugin):
        def execute(self, args):
            if args == ["code"]:
                return 7
            if args == ["non_int"]:
                return "truthy-string"
            if args == ["nested"]:
                self.storage["nested"]["items"].append("b")
                return 0
            return 0

        def save_storage(self):
            saves.append(dict(self.storage))
            super().save_storage()

    plugin = ReturnAndNestedPlugin(
        {"plugin_name": "retplug", "storage": {"nested": {"items": ["a"]}}}
    )
    monkeypatch.setitem(get_ctx().plugins, "retplug", plugin)

    assert core.execute_single("retplug code") == 7
    assert saves == []

    assert core.execute_single("retplug non_int") == 0
    assert saves == []

    assert core.execute_single("retplug nested") == 0
    assert len(saves) == 1
    assert data.get_plugin_data("retplug", "nested") == {"items": ["a", "b"]}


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
