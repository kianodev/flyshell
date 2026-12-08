# tests/pkgm/keys/test_keys_formatting.py

from flyshell import BasePlugin, data, get_ctx, pkgm

import pytest


@pytest.fixture
def env_file():
    return get_ctx().env_path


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


def test_get_all_keys_handles_read_exception(env_file, monkeypatch):
    env_file.write_text("a=1\n", encoding="utf-8")

    def raise_read_err():
        raise OSError("permission denied")

    monkeypatch.setattr(data, "read_env_file", raise_read_err)
    code, output = pkgm.get_all_keys()
    assert code == 1
    assert "File Error: An unknown error occurred" in output


def test_get_plugin_keys_formatted_invalid_or_missing_env(tmp_path, monkeypatch):
    code, output = pkgm.get_plugin_keys_formatted("")
    assert code == 1
    assert "valid plugin name" in output

    missing_path = tmp_path / "missing.env"
    monkeypatch.setattr(data, "get_env_path", lambda: missing_path)
    code2, output2 = pkgm.get_plugin_keys_formatted("weather")
    assert code2 == 1
    assert "Environment file not found" in output2


def test_get_plugin_keys_formatted_no_keys_found_or_required(env_file):
    env_file.write_text("", encoding="utf-8")
    code, output = pkgm.get_plugin_keys_formatted("unknown_plug")
    assert code == 0
    assert "No API keys found or required for plugin 'unknown_plug'." in output


def test_get_plugin_keys_formatted_distinguishes_required_missing_and_extra(
    env_file, monkeypatch
):
    class KeyedPlugin(BasePlugin):
        name = "Weather"
        api_keys = ["API_KEY", "SECRET_TOKEN"]

        def execute(self, args):
            return 0

    env_file.write_text(
        "weather_api_key=token123\nweather_units=metric\n", encoding="utf-8"
    )
    inst = KeyedPlugin({"plugin_name": "weather", "plugin_dir_name": "weather"})
    monkeypatch.setitem(get_ctx().plugins, "weather", inst)

    code, output = pkgm.get_plugin_keys_formatted("weather")
    assert code == 0
    assert "api_key = token123 [Required]" in output
    assert "SECRET_TOKEN = [MISSING / NOT SET] [Required]" in output
    assert "units = metric [Optional/Extra]" in output


def test_check_plugin_api_keys_startup_report(monkeypatch, capsys):
    pkgm.check_plugin_api_keys()
    assert capsys.readouterr().out == ""

    class KeylessPlugin(BasePlugin):
        name = "KeylessTool"

        def execute(self, args):
            return 0

    class KeyedPlugin(BasePlugin):
        name = "KeyedTool"
        api_keys = ["REQ_KEY", "MISSING_KEY"]

        def execute(self, args):
            return 0

    keyless = KeylessPlugin({"plugin_name": "keyless", "plugin_dir_name": "keyless"})
    inst = KeyedPlugin(
        {
            "plugin_name": "keyed",
            "plugin_dir_name": "keyed",
            "api_keys": {"req_key": "123", "extra_opt": "abc"},
        }
    )
    monkeypatch.setitem(get_ctx().plugins, "keyless", keyless)
    monkeypatch.setitem(get_ctx().plugins, "keyed", inst)
    pkgm.check_plugin_api_keys()
    captured = capsys.readouterr()
    assert "KeylessTool" not in captured.out
    assert "req_key - Key found [Required]" in captured.out
    assert "MISSING_KEY - KEY NOT FOUND [Required]" in captured.err
    assert "extra_opt - Key found [Optional/Extra]" in captured.out
