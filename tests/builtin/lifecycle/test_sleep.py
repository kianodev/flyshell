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
def test_sleep_valid_durations(monkeypatch, raw_arg, expected):
    slept = []
    monkeypatch.setattr(time, "sleep", lambda s: slept.append(s))

    code, msg = builtin.Sleep().execute([raw_arg])
    assert code == 0
    assert "Returning..." in msg
    assert slept == [expected]


def test_sleep_cancelled_on_keyboard_interrupt(monkeypatch):
    def raise_interrupt(_):
        raise KeyboardInterrupt()

    monkeypatch.setattr(time, "sleep", raise_interrupt)
    code, msg = builtin.Sleep().execute(["5"])
    assert code == 1
    assert "Sleep cancelled." in msg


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
def test_sleep_rejects_invalid_arguments(bad_arg):
    code, msg = builtin.Sleep().execute([bad_arg])
    assert code == 1
    assert f"Invalid argument '{bad_arg}'" in msg


def test_sleep_rejects_missing_argument():
    code, msg = builtin.Sleep().execute([])
    assert code == 1
    assert "Invalid argument ''" in msg
