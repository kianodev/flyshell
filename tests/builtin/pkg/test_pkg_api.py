# tests/builtin/pkg/test_pkg_api.py

from flyshell import builtin, get_ctx

import pytest


def test_pkg_api_requires_subcommand_argument(capsys):
    assert builtin.Pkg().execute(["api"]) == 1
    out = capsys.readouterr().err
    assert "'pkg api' requires at least 1 argument(s)." in out


def test_pkg_api_unknown_target():
    code, msg = builtin.Pkg().execute(["api", "invalid_action"])
    assert code == 1
    assert "Unknown target 'invalid_action'" in msg


def test_pkg_api_add_and_edit_keys_with_multi_word_values():
    code, msg = builtin.Pkg().execute(
        ["api", "add", "weather", "api_key", "secret", "val", "with", "spaces"]
    )
    assert code == 0
    assert "Added key 'weather_API_KEY'" in msg
    assert "weather_API_KEY=secret val with spaces" in get_ctx().env_path.read_text(
        encoding="utf-8"
    )

    code, msg = builtin.Pkg().execute(["keys", "edit", "weather", "api_key", "updated"])
    assert code == 0
    assert "Updated key 'weather_API_KEY'" in msg
    assert "weather_API_KEY=updated" in get_ctx().env_path.read_text(encoding="utf-8")


@pytest.mark.parametrize("action", ["add", "edit"])
@pytest.mark.parametrize(
    "extra_args",
    [
        [],
        ["weather"],
        ["weather", "only_two_args"],
    ],
)
def test_pkg_api_add_and_edit_missing_args_returns_error(action, extra_args):
    code, msg = builtin.Pkg().execute(["api", action, *extra_args])
    assert code == 1
    assert "Define a package name, a key name and a value." in msg


def test_pkg_api_del_and_rm_keys_case_insensitive():
    get_ctx().env_path.write_text("weather_API_KEY=secret\n", encoding="utf-8")

    code, msg = builtin.Pkg().execute(["api", "del", "weather", "api_key"])
    assert code == 0
    assert "Removed key 'weather_API_KEY'" in msg

    code, msg = builtin.Pkg().execute(["api", "rm", "weather", "API_KEY"])
    assert code == 1
    assert "not found" in msg


@pytest.mark.parametrize("action", ["del", "rm"])
@pytest.mark.parametrize("extra_args", [[], ["weather"]])
def test_pkg_api_del_and_rm_missing_args_returns_error(action, extra_args):
    code, msg = builtin.Pkg().execute(["api", action, *extra_args])
    assert code == 1
    assert "Define a package name and a key name for deletion." in msg


def test_pkg_api_view_all_keys_empty_and_populated():
    get_ctx().env_path.write_text("", encoding="utf-8")
    code_empty, msg_empty = builtin.Pkg().execute(["api", "view"])
    assert code_empty == 0
    assert "No API keys configured." in msg_empty

    get_ctx().env_path.write_text("dummy_token=123\n", encoding="utf-8")
    code, msg = builtin.Pkg().execute(["api", "view"])
    assert code == 0
    assert "dummy_token = 123" in msg


def test_pkg_api_view_plugin_keys_and_unknown_plugin():
    get_ctx().env_path.write_text(
        "weather_key=secret\nother_key=skip\n", encoding="utf-8"
    )
    code, msg = builtin.Pkg().execute(["api", "view", "weather"])
    assert code == 0
    assert "key = secret" in msg
    assert "other_key" not in msg

    code_none, msg_none = builtin.Pkg().execute(["api", "view", "unconfigured_plug"])
    assert code_none == 0
    assert "No API keys found or required for plugin 'unconfigured_plug'." in msg_none
