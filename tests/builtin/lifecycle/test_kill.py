# tests/builtin/lifecycle/test_kill.py

from flyshell import builtin
from flyshell.descriptors import confirm

import pytest


@pytest.mark.parametrize("reply", ["y", "Y", "  y  "])
def test_kill_confirmed_returns_shutdown_code(monkeypatch, capsys, reply):
    monkeypatch.setattr("builtins.input", lambda _: reply)
    assert builtin.Kill().execute([]) == -1
    assert "Shutting down..." in capsys.readouterr().out


@pytest.mark.parametrize("reply", ["n", "N", "", "anything"])
def test_kill_cancelled_returns_error_code(monkeypatch, capsys, reply):
    monkeypatch.setattr("builtins.input", lambda _: reply)
    assert builtin.Kill().execute([]) == 1
    assert "Action cancelled." in capsys.readouterr().out


@pytest.mark.parametrize("flag", ["-f", "--force"])
def test_kill_force_skips_prompt_and_works_non_tty(capsys, flag):
    confirm.bind("non_tty\n")
    assert builtin.Kill().execute([flag]) == -1
    assert "Shutting down..." in capsys.readouterr().out


def test_kill_non_tty_without_force_writes_stderr_and_returns_one(capsys):
    confirm.bind("y\n")
    assert builtin.Kill().execute([]) == 1
    assert "non-TTY stream" in capsys.readouterr().err


def test_kill_rejects_unknown_argument(capsys):
    assert builtin.Kill().execute(["--bad"]) == 1
    assert "Unknown argument '--bad'" in capsys.readouterr().err
