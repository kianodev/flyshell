# tests/builtin/pkg/test_pkg_api.py

from flyshell import builtin, get_ctx

import pytest


def test_pkg_api_requires_subcommand_argument(capsys):
    assert builtin.Pkg().execute(["api"]) == 1
    out = capsys.readouterr().err
    assert "'pkg api' requires at least 1 argument(s)." in out


def test_pkg_api_unknown_target(capsys):
    assert builtin.Pkg().execute(["api", "invalid_action"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Unknown target 'invalid_action'" in captured.err


def test_pkg_api_add_and_edit_keys_with_multi_word_values(capsys):
    assert (
        builtin.Pkg().execute(
            ["api", "add", "weather", "api_key", "secret", "val", "with", "spaces"]
        )
        == 0
    )
    assert "Added key 'weather_API_KEY'" in capsys.readouterr().out
    assert "weather_API_KEY=secret val with spaces" in get_ctx().env_path.read_text(
        encoding="utf-8"
    )

    assert builtin.Pkg().execute(["keys", "edit", "weather", "api_key", "updated"]) == 0
    assert "Updated key 'weather_API_KEY'" in capsys.readouterr().out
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
def test_pkg_api_add_and_edit_missing_args_returns_error(capsys, action, extra_args):
    assert builtin.Pkg().execute(["api", action, *extra_args]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Define a package name, a key name and a value." in captured.err


def test_pkg_api_del_and_rm_keys_case_insensitive(capsys):
    get_ctx().env_path.write_text("weather_API_KEY=secret\n", encoding="utf-8")

    assert builtin.Pkg().execute(["api", "del", "weather", "api_key"]) == 0
    assert "Removed key 'weather_API_KEY'" in capsys.readouterr().out

    assert builtin.Pkg().execute(["api", "rm", "weather", "API_KEY"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "not found" in captured.err


@pytest.mark.parametrize("action", ["del", "rm"])
@pytest.mark.parametrize("extra_args", [[], ["weather"]])
def test_pkg_api_del_and_rm_missing_args_returns_error(capsys, action, extra_args):
    assert builtin.Pkg().execute(["api", action, *extra_args]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Define a package name and a key name for deletion." in captured.err


def test_pkg_api_view_all_keys_empty_and_populated(capsys):
    get_ctx().env_path.write_text("", encoding="utf-8")
    assert builtin.Pkg().execute(["api", "view"]) == 0
    assert "No API keys configured." in capsys.readouterr().out

    get_ctx().env_path.write_text("dummy_token=123\n", encoding="utf-8")
    assert builtin.Pkg().execute(["api", "view"]) == 0
    assert "dummy_token = 123" in capsys.readouterr().out


def test_pkg_api_view_plugin_keys_and_unknown_plugin(capsys):
    get_ctx().env_path.write_text(
        "weather_key=secret\nother_key=skip\n", encoding="utf-8"
    )
    assert builtin.Pkg().execute(["api", "view", "weather"]) == 0
    out = capsys.readouterr().out
    assert "key = secret" in out
    assert "other_key" not in out

    assert builtin.Pkg().execute(["api", "view", "unconfigured_plug"]) == 0
    assert (
        "No API keys found or required for plugin 'unconfigured_plug'."
        in capsys.readouterr().out
    )
