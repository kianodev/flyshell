# tests/abstract/test_base_plugin.py

from flyshell import BasePlugin, data

import pytest


def test_base_plugin_init_calls_on_load_and_copies_class_lists():
    events = []

    class HookPlugin(BasePlugin):
        name = "HookPlugin"
        api_keys = ["KEY_A"]
        third_pty_libs = ["requests"]

        def on_load(self):
            events.append("loaded")

        def on_unload(self):
            events.append("unloaded")

    p1 = HookPlugin({"plugin_name": "hook1"})
    p2 = HookPlugin({"plugin_name": "hook2"})
    p1.api_keys.append("KEY_B")
    p1.third_pty_libs.append("numpy")

    assert events == ["loaded", "loaded"]
    assert p2.api_keys == ["KEY_A"]
    assert p2.third_pty_libs == ["requests"]

    p1.on_unload()
    assert events == ["loaded", "loaded", "unloaded"]


def test_base_plugin_execute_raises_not_implemented():
    plugin = BasePlugin({"plugin_name": "bare"})
    with pytest.raises(NotImplementedError):
        plugin.execute([])


def test_case_insensitive_get_api_key_and_default():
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
    assert instance.get_api_key("API_TOKEN") == "secret_123"
    assert instance.get_api_key("api_token") == "secret_123"
    assert instance.get_api_key("MISSING_KEY", default="fallback") == "fallback"


def test_base_plugin_help_outputs_optional_sections(capsys):
    class FullHelpPlugin(BasePlugin):
        name = "Weather"
        version = "2.1.0"
        description = "Check forecasts"
        author = "kiano"
        usage = "weather <city>"
        extended_help = "Supports metric and imperial units."
        api_keys = ["WEATHER_KEY"]
        third_pty_libs = ["httpx"]

    FullHelpPlugin({"plugin_name": "weather"}).help()
    out = capsys.readouterr().out
    assert "Plugin: Weather (v2.1.0)" in out
    assert "Description: Check forecasts" in out
    assert "Author: kiano" in out
    assert "Usage: weather <city>" in out
    assert "Details:\nSupports metric and imperial units." in out
    assert "This plugin requires one or more API keys." in out
    assert "This plugin requires third party dependencies." in out


def test_base_plugin_show_docs_readme_docstring_and_missing(tmp_path, capsys):
    pkg_dir = tmp_path / "plug_pkg"
    pkg_dir.mkdir()
    plugin_file = pkg_dir / "plugin.py"
    plugin_file.write_text("", encoding="utf-8")
    (pkg_dir / "README.md").write_text("# Package README", encoding="utf-8")
    p_file = BasePlugin({"plugin_name": "p_file", "file_path": str(plugin_file)})
    assert p_file.show_docs() is True
    assert "# Package README" in capsys.readouterr().out
    p_dir = BasePlugin({"plugin_name": "p_dir", "file_path": str(pkg_dir)})
    assert p_dir.show_docs() is True
    assert "# Package README" in capsys.readouterr().out

    class DocstringPlugin(BasePlugin):
        """Class docstring documentation."""

    p_doc = DocstringPlugin(
        {"plugin_name": "p_doc", "file_path": str(tmp_path / "single.py")}
    )
    assert p_doc.show_docs() is True
    assert "Class docstring documentation." in capsys.readouterr().out

    class UndocumentedPlugin(BasePlugin):
        pass

    p_none = UndocumentedPlugin({"plugin_name": "p_none"})
    assert p_none.show_docs() is False


def test_base_plugin_storage_crud_load_and_stale_key_cleanup():
    ctx = {"plugin_name": "notes", "storage": {}}
    plugin = BasePlugin(ctx)
    plugin.set_data("theme", "dark")
    plugin.set_data("count", 3)
    assert plugin.get_data("theme") == "dark"
    assert plugin.get_data("missing", "default_val") == "default_val"
    assert data.get_all_plugin_data("notes") == {"theme": "dark", "count": 3}
    assert plugin.delete_data("count") is True
    assert plugin.delete_data("nonexistent") is False
    assert data.get_all_plugin_data("notes") == {"theme": "dark"}
    plugin.storage = {"fresh": "value"}
    plugin.save_storage()
    assert data.get_all_plugin_data("notes") == {"fresh": "value"}
    data.set_plugin_data("notes", "external", 99)
    loaded = plugin.load_storage()
    assert loaded == {"fresh": "value", "external": 99}
    assert plugin.context["storage"] == {"fresh": "value", "external": 99}
