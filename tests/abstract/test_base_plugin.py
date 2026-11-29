# tests/abstract/test_base_plugin.py

from flyshell import BasePlugin


def test_case_insensitive_get_api_key():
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
