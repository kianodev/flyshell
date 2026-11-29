# tests/test_main.py

from flyshell import main as main_mod
from flyshell import startup

import pytest


def test_main_launches_and_shuts_down_on_preflight_pass(monkeypatch):
    events = []
    monkeypatch.setattr(startup, "run_preflight", lambda: True)
    monkeypatch.setattr(startup, "launch", lambda: events.append("launch"))
    monkeypatch.setattr(startup, "shutdown", lambda: events.append("shutdown"))

    main_mod.main()
    assert events == ["launch", "shutdown"]


def test_main_exits_with_code_1_when_preflight_fails(monkeypatch):
    events = []
    monkeypatch.setattr(startup, "run_preflight", lambda: False)
    monkeypatch.setattr(startup, "launch", lambda: events.append("launch"))
    monkeypatch.setattr(startup, "shutdown", lambda: events.append("shutdown"))

    with pytest.raises(SystemExit) as exc_info:
        main_mod.main()

    assert exc_info.value.code == 1
    assert events == ["shutdown"]


def test_main_handles_keyboard_interrupt_cleanly(monkeypatch, capsys):
    events = []

    def raise_interrupt():
        raise KeyboardInterrupt()

    monkeypatch.setattr(startup, "run_preflight", raise_interrupt)
    monkeypatch.setattr(startup, "shutdown", lambda: events.append("shutdown"))

    with pytest.raises(SystemExit) as exc_info:
        main_mod.main()

    assert exc_info.value.code == 0
    assert "Flyshell session terminated, shutting down..." in capsys.readouterr().out
    assert events == ["shutdown"]


def test_main_handles_unexpected_exception_without_traceback(monkeypatch, capsys):
    events = []

    def raise_boom():
        raise RuntimeError("kaboom")

    monkeypatch.setattr(startup, "run_preflight", raise_boom)
    monkeypatch.setattr(startup, "shutdown", lambda: events.append("shutdown"))
    monkeypatch.setattr("builtins.input", lambda _: "n")

    with pytest.raises(SystemExit) as exc_info:
        main_mod.main()

    assert exc_info.value.code == 1
    out = capsys.readouterr().out
    assert "Oops! An unexpected error occurred." in out
    assert "kaboom" in out
    assert "Traceback details:" not in out
    assert events == ["shutdown"]


def test_main_handles_unexpected_exception_with_traceback(monkeypatch, capsys):
    def raise_boom():
        raise ValueError("bad value")

    monkeypatch.setattr(startup, "run_preflight", raise_boom)
    monkeypatch.setattr(startup, "shutdown", lambda: None)
    monkeypatch.setattr("builtins.input", lambda _: "y")

    with pytest.raises(SystemExit) as exc_info:
        main_mod.main()

    assert exc_info.value.code == 1
    out = capsys.readouterr().out
    assert "Traceback details:" in out
    assert "Exception message: 'bad value'" in out
