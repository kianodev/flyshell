# tests/builtin/utils/test_history.py

from flyshell import builtin, data

import pytest


def test_history_when_empty(capsys):
    assert builtin.History().execute([]) == 0
    assert capsys.readouterr().out == "History is empty.\n"


def test_history_defaults_to_last_10_entries_when_more_exist(capsys):
    for i in range(1, 15):
        data.append_history(f"cmd{i}", f"2026-01-01T00:{i:02d}:00Z")

    assert builtin.History().execute([]) == 0
    out = capsys.readouterr().out
    assert "Showing last 10 entries." in out
    assert "cmd4" not in out
    assert "#1: cmd5 [at 2026-01-01 @ 00:05:00 UTC]" in out
    assert "#10: cmd14 [at 2026-01-01 @ 00:14:00 UTC]" in out


def test_history_with_numeric_limit_and_limit_larger_than_total(capsys):
    data.append_history("cmd1", "2026-01-01T00:00:00Z")
    data.append_history("cmd2", "2026-01-01T00:01:00Z")

    assert builtin.History().execute(["1"]) == 0
    out_one = capsys.readouterr().out
    assert "Showing last 1 entries." in out_one
    assert "cmd2" in out_one
    assert "cmd1" not in out_one

    assert builtin.History().execute(["50"]) == 0
    out_big = capsys.readouterr().out
    assert "Showing last 2 entries." in out_big
    assert "cmd1" in out_big
    assert "cmd2" in out_big


@pytest.mark.parametrize("all_arg", ["all", "ALL", "All"])
def test_history_with_all_argument_case_insensitive(capsys, all_arg):
    for i in range(1, 13):
        data.append_history(f"cmd{i}", f"2026-01-01T00:{i:02d}:00Z")

    assert builtin.History().execute([all_arg]) == 0
    out = capsys.readouterr().out
    assert "Showing last 12 entries." in out
    assert "cmd1" in out
    assert "cmd12" in out


@pytest.mark.parametrize("bad_arg", ["0", "-5", "abc", "1.5"])
def test_history_rejects_invalid_arguments(capsys, bad_arg):
    assert builtin.History().execute([bad_arg]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert f"Invalid argument '{bad_arg}'" in captured.err
