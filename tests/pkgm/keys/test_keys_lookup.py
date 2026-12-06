# tests/pkgm/keys/test_keys_lookup.py

from flyshell import BasePlugin, get_ctx, pkgm

import pytest


@pytest.fixture
def env_file():
    return get_ctx().env_path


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


def test_resolve_plugin_dir_name_falls_back_to_trimmed_target_when_unregistered():
    dir_name, resolved = pkgm.keys._resolve_plugin_dir_name("  unregistered_plug  ")
    assert dir_name == "unregistered_plug"
    assert resolved is None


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


def test_get_plugin_api_keys_preserves_square_brackets_in_values(env_file):
    env_file.write_text('sample_token="abc[123]xyz"\n', encoding="utf-8")
    assert pkgm.get_plugin_api_keys("sample") == {"token": "abc[123]xyz"}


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
