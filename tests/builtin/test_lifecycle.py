# tests/builtin/test_lifecycle.py

from flyshell import constants as c
from flyshell import builtin

import os
import signal
import subprocess
import sys
import time
import pytest

# --- Kill ---


def test_kill_confirmed_returns_shutdown_code(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "y")
    code, msg = builtin.Kill().execute([])
    assert code == -1
    assert "Shutting down..." in msg


def test_kill_cancelled_returns_error_code(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "n")
    code, msg = builtin.Kill().execute([])
    assert code == 1
    assert "Action cancelled." in msg


# --- Reboot ---


def test_reboot_posix_calls_execv_with_python_executable(monkeypatch):
    exec_calls = []
    monkeypatch.setattr(c, "HOST_OS", "Linux")
    monkeypatch.setattr(sys, "argv", ["-m", "flyshell"])
    monkeypatch.setattr(os, "execv", lambda exe, args: exec_calls.append((exe, args)))

    code, _ = builtin.Reboot().execute([])
    assert code == 0
    assert exec_calls == [(sys.executable, [sys.executable, "-m", "flyshell"])]


def test_reboot_posix_direct_script_omits_python_prefix(monkeypatch):
    exec_calls = []
    monkeypatch.setattr(c, "HOST_OS", "Darwin")
    monkeypatch.setattr(sys, "argv", ["/usr/local/bin/flyshell", "--flag"])
    monkeypatch.setattr(os, "execv", lambda exe, args: exec_calls.append((exe, args)))

    builtin.Reboot().execute([])
    assert exec_calls == [
        ("/usr/local/bin/flyshell", ["/usr/local/bin/flyshell", "--flag"])
    ]


def test_reboot_windows_runs_subprocess_and_restores_sigint(monkeypatch):
    ran = []
    sig_calls = []

    class DummyProc:
        returncode = 0

    monkeypatch.setattr(c, "HOST_OS", "Windows")
    monkeypatch.setattr(sys, "argv", ["flyshell.exe"])
    monkeypatch.setattr(
        signal,
        "signal",
        lambda sig, handler: sig_calls.append((sig, handler)) or "PREV_HANDLER",
    )
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda cmd: ran.append(cmd) or DummyProc(),
    )

    with pytest.raises(SystemExit) as exc_info:
        builtin.Reboot().execute([])

    assert exc_info.value.code == 0
    assert ran == [["flyshell.exe"]]
    assert sig_calls[0] == (signal.SIGINT, signal.SIG_IGN)
    assert sig_calls[1] == (signal.SIGINT, "PREV_HANDLER")


# --- Sleep ---


def test_sleep_valid_duration(monkeypatch):
    slept = []
    monkeypatch.setattr(time, "sleep", lambda s: slept.append(s))

    code, msg = builtin.Sleep().execute(["0.25"])
    assert code == 0
    assert "Returning..." in msg
    assert slept == [0.25]


def test_sleep_cancelled_on_keyboard_interrupt(monkeypatch):
    def raise_interrupt(_):
        raise KeyboardInterrupt()

    monkeypatch.setattr(time, "sleep", raise_interrupt)
    code, msg = builtin.Sleep().execute(["5"])
    assert code == 1
    assert "Sleep cancelled." in msg


def test_sleep_rejects_non_numeric_argument():
    code, msg = builtin.Sleep().execute(["not_a_number"])
    assert code == 1
    assert "Invalid argument" in msg


def test_sleep_rejects_missing_argument():
    code, _ = builtin.Sleep().execute([])
    assert code == 1
