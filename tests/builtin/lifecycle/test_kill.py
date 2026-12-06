# tests/builtin/lifecycle/test_kill.py

from flyshell import builtin

import pytest


@pytest.mark.parametrize("reply", ["y", "Y", "  y  "])
def test_kill_confirmed_returns_shutdown_code(monkeypatch, reply):
    monkeypatch.setattr("builtins.input", lambda _: reply)
    code, msg = builtin.Kill().execute([])
    assert code == -1
    assert "Shutting down..." in msg


@pytest.mark.parametrize("reply", ["n", "N", "", "yes", "anything"])
def test_kill_cancelled_returns_error_code(monkeypatch, reply):
    monkeypatch.setattr("builtins.input", lambda _: reply)
    code, msg = builtin.Kill().execute([])
    assert code == 1
    assert "Action cancelled." in msg
