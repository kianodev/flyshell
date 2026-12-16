# tests/builtin/lifecycle/test_sleep.py

from flyshell import builtin

import time
import pytest


@pytest.mark.parametrize(
    ("raw_arg", "expected"),
    [
        ("0", 0.0),
        ("0.25", 0.25),
        ("2", 2.0),
    ],
)
def test_sleep_valid_durations(monkeypatch, capsys, raw_arg, expected):
    slept = []
    monkeypatch.setattr(time, "sleep", lambda s: slept.append(s))

    assert builtin.Sleep().execute([raw_arg]) == 0
    assert "Returning..." in capsys.readouterr().out
    assert slept == [expected]


def test_sleep_cancelled_on_keyboard_interrupt(monkeypatch, capsys):
    def raise_interrupt(_):
        raise KeyboardInterrupt()

    monkeypatch.setattr(time, "sleep", raise_interrupt)
    assert builtin.Sleep().execute(["5"]) == 1
    assert "Sleep cancelled." in capsys.readouterr().err


@pytest.mark.parametrize(
    "bad_arg",
    [
        "not_a_number",
        "-1",
        "1.2.3",
        ".",
        "",
    ],
)
def test_sleep_rejects_invalid_arguments(capsys, bad_arg):
    assert builtin.Sleep().execute([bad_arg]) == 1
    assert f"Invalid argument '{bad_arg}'" in capsys.readouterr().err


def test_sleep_rejects_missing_argument(capsys):
    assert builtin.Sleep().execute([]) == 1
    assert "Invalid argument ''" in capsys.readouterr().err
