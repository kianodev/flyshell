# tests/pkgm/test_keys.py

from flyshell import BasePlugin, data, get_ctx, pkgm

import pytest


@pytest.fixture
def env_file():
    return get_ctx().env_path


def test_get_plugin_api_keys_filters_by_plugin_prefix(env_file):
    env_file.write_text(
        "sample_api_token=secret_123\n" "otherplugin_key=val\n",
        encoding="utf-8",
    )
    keys = pkgm.get_plugin_api_keys("sample")
    assert keys == {"api_token": "secret_123"}


def test_get_plugin_api_keys_includes_extra_undeclared_keys(env_file):
    env_file.write_text(
        "myplug_required_one=abc\n"
        "myplug_bonus_feature=xyz\n"
        "myplug_third_param=12345\n",
        encoding="utf-8",
    )
    assert pkgm.get_plugin_api_keys("myplug") == {
        "required_one": "abc",
        "bonus_feature": "xyz",
        "third_param": "12345",
    }


def test_get_all_keys_success(env_file):
    env_file.write_text("pluginA_token=123\npluginB_secret=xyz\n", encoding="utf-8")
    code, output = pkgm.get_all_keys()
    assert code == 0
    assert "pluginA_token = 123" in output
    assert "pluginB_secret = xyz" in output


def test_get_all_keys_empty_file(env_file):
    env_file.write_text("", encoding="utf-8")
    code, output = pkgm.get_all_keys()
    assert code == 0
    assert "No API keys configured." in output


def test_get_all_keys_missing_file(tmp_path, monkeypatch):
    missing_path = tmp_path / "does_not_exist.env"
    monkeypatch.setattr(data, "get_env_path", lambda: missing_path)
    code, output = pkgm.get_all_keys()
    assert code == 1
    assert "Environment file not found" in output


def test_get_plugin_keys_formatted_success(env_file):
    env_file.write_text(
        "weather_api_key=token123\nweather_units=metric\n", encoding="utf-8"
    )
    code, output = pkgm.get_plugin_keys_formatted("weather")
    assert code == 0
    assert "api_key = token123" in output
    assert "units = metric" in output


def test_get_plugin_keys_formatted_invalid_input():
    code, output = pkgm.get_plugin_keys_formatted("")
    assert code == 1
    assert "valid plugin name" in output


def test_env_preserves_square_brackets_in_values(env_file):
    env_file.write_text('sample_token="abc[123]xyz"\n', encoding="utf-8")
    assert pkgm.get_plugin_api_keys("sample") == {"token": "abc[123]xyz"}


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
    code, _ = pkgm.set_plugin_api_key("weather", "api_key", "secret123")
    assert code == 0
    assert "weather_folder_API_KEY=secret123" in env_file.read_text(encoding="utf-8")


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
    code, _ = pkgm.remove_plugin_api_key("weather", "api_key")
    assert code == 0
    assert "weather_folder_API_KEY" not in env_file.read_text(encoding="utf-8")


def test_get_plugin_api_keys_avoids_prefix_collision(env_file, monkeypatch):
    env_file.write_text(
        "weather_api_key=base_secret\nweather_pro_api_key=pro_secret\n",
        encoding="utf-8",
    )

    class DummyPlugin(BasePlugin):
        def execute(self, args):
            return 0

    p1 = DummyPlugin({"plugin_name": "weather", "plugin_dir_name": "weather"})
    p2 = DummyPlugin({"plugin_name": "weather_pro", "plugin_dir_name": "weather_pro"})
    plugins = get_ctx().plugins
    monkeypatch.setitem(plugins, "weather", p1)
    monkeypatch.setitem(plugins, "weather_pro", p2)
    assert pkgm.get_plugin_api_keys("weather") == {"api_key": "base_secret"}
    assert pkgm.get_plugin_api_keys("weather_pro") == {"api_key": "pro_secret"}


def test_resolve_plugin_dir_name_by_display_name_and_nested_path(monkeypatch):
    class DisplayPlugin(BasePlugin):
        name = "Super Weather"
        identifier = "sweather"

        def execute(self, args):
            return 0

    inst = DisplayPlugin(
        {"plugin_name": "sweather", "plugin_dir_name": "plugins/weather_pkg"}
    )
    monkeypatch.setitem(get_ctx().plugins, "sweather", inst)

    dir_name, resolved = pkgm.keys._resolve_plugin_dir_name("Super Weather")
    assert dir_name == "weather_pkg"
    assert resolved is inst


def test_check_plugin_api_keys_startup_report(monkeypatch, capsys):
    pkgm.check_plugin_api_keys()
    assert capsys.readouterr().out == ""

    class KeyedPlugin(BasePlugin):
        name = "KeyedTool"
        api_keys = ["REQ_KEY", "MISSING_KEY"]

        def execute(self, args):
            return 0

    inst = KeyedPlugin(
        {
            "plugin_name": "keyed",
            "plugin_dir_name": "keyed",
            "api_keys": {"req_key": "123", "extra_opt": "abc"},
        }
    )
    monkeypatch.setitem(get_ctx().plugins, "keyed", inst)
    pkgm.check_plugin_api_keys()
    out = capsys.readouterr().out
    assert "req_key - Key found [Required]" in out
    assert "MISSING_KEY - KEY NOT FOUND [Required]" in out
    assert "extra_opt - Key found [Optional/Extra]" in out
