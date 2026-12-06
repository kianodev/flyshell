# tests/builtin/utils/test_history.py

from flyshell import builtin, data

import pytest


def test_history_when_empty():
    code, msg = builtin.History().execute([])
    assert code == 0
    assert msg == "\nHistory is empty.\n"


def test_history_defaults_to_last_10_entries_when_more_exist():
    for i in range(1, 15):
        data.append_history(f"cmd{i}", f"2026-01-01T00:{i:02d}:00Z")

    code, msg = builtin.History().execute([])
    assert code == 0
    assert "Showing last 10 entries." in msg
    assert "cmd4" not in msg
    assert "#1: cmd5 [at 2026-01-01 @ 00:05:00 UTC]" in msg
    assert "#10: cmd14 [at 2026-01-01 @ 00:14:00 UTC]" in msg


def test_history_with_numeric_limit_and_limit_larger_than_total():
    data.append_history("cmd1", "2026-01-01T00:00:00Z")
    data.append_history("cmd2", "2026-01-01T00:01:00Z")

    code_one, msg_one = builtin.History().execute(["1"])
    assert code_one == 0
    assert "Showing last 1 entries." in msg_one
    assert "cmd2" in msg_one
    assert "cmd1" not in msg_one

    code_big, msg_big = builtin.History().execute(["50"])
    assert code_big == 0
    assert "Showing last 2 entries." in msg_big
    assert "cmd1" in msg_big
    assert "cmd2" in msg_big


@pytest.mark.parametrize("all_arg", ["all", "ALL", "All"])
def test_history_with_all_argument_case_insensitive(all_arg):
    for i in range(1, 13):
        data.append_history(f"cmd{i}", f"2026-01-01T00:{i:02d}:00Z")

    code, msg = builtin.History().execute([all_arg])
    assert code == 0
    assert "Showing last 12 entries." in msg
    assert "cmd1" in msg
    assert "cmd12" in msg


@pytest.mark.parametrize("bad_arg", ["0", "-5", "abc", "1.5"])
def test_history_rejects_invalid_arguments(bad_arg):
    code, msg = builtin.History().execute([bad_arg])
    assert code == 1
    assert f"Invalid argument '{bad_arg}'" in msg
