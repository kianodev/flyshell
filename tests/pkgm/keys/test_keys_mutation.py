# tests/pkgm/keys/test_keys_mutation.py

from flyshell import BasePlugin, data, get_ctx, pkgm

import pytest


@pytest.fixture
def env_file():
    return get_ctx().env_path


def test_set_plugin_api_key_rejects_empty_names():
    assert pkgm.set_plugin_api_key("", "API_KEY", "val") == (
        1,
        "Command Error: Both plugin name and key name are required.",
    )
    assert pkgm.set_plugin_api_key("weather", "", "val") == (
        1,
        "Command Error: Both plugin name and key name are required.",
    )


def test_set_plugin_api_key_resolves_plugin_identifier(env_file, monkeypatch):
    class AliasedPlugin(BasePlugin):
        name = "Weather Tool"
        identifier = "weather"

        def execute(self, args):
            return 0

    ctx = {
        "plugin_name": "weather",
        "plugin_dir_name": "weather_folder",
        "file_path": None,
        "env_path": str(env_file),
        "api_keys": {},
    }
    monkeypatch.setitem(get_ctx().plugins, "weather", AliasedPlugin(ctx))
    code, msg = pkgm.set_plugin_api_key("weather", "api_key", "secret123")
    assert code == 0
    assert "SUCCESS! Added key 'weather_folder_API_KEY'" in msg
    assert "weather_folder_API_KEY=secret123" in env_file.read_text(encoding="utf-8")


def test_set_plugin_api_key_propagates_env_write_failure(monkeypatch):
    monkeypatch.setattr(
        data, "set_env_entry", lambda k, v: (False, "File Error: read-only")
    )
    assert pkgm.set_plugin_api_key("weather", "token", "abc") == (
        1,
        "File Error: read-only",
    )


def test_remove_plugin_api_key_rejects_empty_names():
    assert pkgm.remove_plugin_api_key("", "API_KEY") == (
        1,
        "Command Error: Both plugin name and key name are required.",
    )
    assert pkgm.remove_plugin_api_key("weather", "") == (
        1,
        "Command Error: Both plugin name and key name are required.",
    )


def test_remove_plugin_api_key_resolves_plugin_identifier(env_file, monkeypatch):
    class AliasedPlugin(BasePlugin):
        name = "Weather Tool"
        identifier = "weather"

        def execute(self, args):
            return 0

    env_file.write_text("weather_folder_API_KEY=secret123\n", encoding="utf-8")
    ctx = {
        "plugin_name": "weather",
        "plugin_dir_name": "weather_folder",
        "file_path": None,
        "env_path": str(env_file),
        "api_keys": {},
    }
    monkeypatch.setitem(get_ctx().plugins, "weather", AliasedPlugin(ctx))
    code, msg = pkgm.remove_plugin_api_key("weather", "api_key")
    assert code == 0
    assert "Removed key 'weather_folder_API_KEY'" in msg
    assert "weather_folder_API_KEY" not in env_file.read_text(encoding="utf-8")


def test_remove_plugin_api_key_propagates_missing_key_error(env_file):
    env_file.write_text("", encoding="utf-8")
    code, msg = pkgm.remove_plugin_api_key("weather", "missing_key")
    assert code == 1
    assert "not found" in msg
