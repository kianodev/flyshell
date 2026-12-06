# tests/builtin/system/test_sysexe.py

from flyshell import builtin

import subprocess


def test_sysexe_empty_args_returns_error():
    code, msg = builtin.SysExe().execute([])
    assert code == 1
    assert "requires at least 1 parameter" in msg


def test_sysexe_runs_host_command_and_propagates_zero_and_nonzero_returncodes(
    monkeypatch,
):
    seen = []

    class DummyResult:
        def __init__(self, returncode: int):
            self.returncode = returncode

    def fake_run(cmd, shell=False):
        seen.append((cmd, shell))
        return DummyResult(0 if "ok" in cmd else 42)

    monkeypatch.setattr(subprocess, "run", fake_run)

    code_ok, msg_ok = builtin.SysExe().execute(["echo", "ok"])
    assert code_ok == 0
    assert msg_ok == ""

    code_err, msg_err = builtin.SysExe().execute(["git", "status", "--short"])
    assert code_err == 42
    assert msg_err == ""
    assert seen == [("echo ok", True), ("git status --short", True)]


def test_sysexe_keyboard_interrupt_returns_130(monkeypatch):
    def raise_interrupt(*args, **kwargs):
        raise KeyboardInterrupt()

    monkeypatch.setattr(subprocess, "run", raise_interrupt)
    code, msg = builtin.SysExe().execute(["sleep", "10"])
    assert code == 130
    assert msg == ""


def test_sysexe_unexpected_exception_returns_error(monkeypatch):
    def raise_err(*args, **kwargs):
        raise OSError("shell failure")

    monkeypatch.setattr(subprocess, "run", raise_err)
    code, msg = builtin.SysExe().execute(["badcmd"])
    assert code == 1
    assert "Failed to run host command" in msg
    assert "shell failure" in msg
