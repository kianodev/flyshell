# tests/core/test_console.py

from flyshell import core, data, get_ctx
from flyshell.core import console

import builtins
import sys
import types
import pytest


def test_check_readline_detects_standard_readline(monkeypatch):
    fake_rl = types.SimpleNamespace(add_history=lambda _: None)
    monkeypatch.setitem(sys.modules, "readline", fake_rl)

    assert console.check_readline() is True
    assert console.readline is fake_rl
    assert get_ctx().readline is fake_rl


def test_check_readline_falls_back_to_pyreadline3(monkeypatch):
    fake_pyrl = types.SimpleNamespace(add_history=lambda _: None)
    monkeypatch.setitem(sys.modules, "readline", None)
    monkeypatch.setitem(sys.modules, "pyreadline3", fake_pyrl)

    assert console.check_readline() is True
    assert console.readline is fake_pyrl
    assert get_ctx().readline is fake_pyrl


def test_check_readline_returns_false_when_unavailable(monkeypatch):
    monkeypatch.setitem(sys.modules, "readline", None)
    monkeypatch.setitem(sys.modules, "pyreadline3", None)

    assert console.check_readline() is False
    assert console.readline is None
    assert get_ctx().readline is None


def test_load_history_populates_readline_when_available(monkeypatch):
    added = []
    fake_rl = types.SimpleNamespace(add_history=lambda cmd: added.append(cmd))
    monkeypatch.setattr(console, "readline", fake_rl)

    data.append_history("dir", "2026-01-01T00:00:00Z")
    data.append_history("fs status", "2026-01-01T00:01:00Z")

    console.load_history()
    assert added == ["dir", "fs status"]


def test_load_history_noop_when_readline_missing(monkeypatch):
    monkeypatch.setattr(console, "readline", None)
    data.append_history("dir", "2026-01-01T00:00:00Z")
    console.load_history()


def test_boot_repl_executes_commands_handles_interrupt_and_exits_on_eof(
    monkeypatch, capsys
):
    data.set_auth("kiano", "hash", "salt")
    monkeypatch.setattr(console, "readline", None)

    executed = []
    monkeypatch.setattr(console, "execute_line", lambda raw: executed.append(raw))

    events = iter(["   ", "echo hi", KeyboardInterrupt(), EOFError()])

    def fake_input():
        item = next(events)
        if isinstance(item, BaseException):
            raise item
        return item

    monkeypatch.setattr(builtins, "input", fake_input)

    with pytest.raises(SystemExit) as exc_info:
        core.boot()

    assert exc_info.value.code == 0
    assert executed == ["echo hi"]
    assert get_ctx().env_path.exists()
    out = capsys.readouterr().out
    assert "Boot successful, welcome to Flyshell!" in out
    assert "Flyshell session closed." in out
