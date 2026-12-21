# tests/builtin/system/test_sysexe.py

from flyshell import builtin
from flyshell.descriptors import stderr, stdin, stdout

import io
import subprocess


def test_sysexe_empty_args_returns_error(capsys):
    assert builtin.SysExe().execute([]) == 1
    assert "requires at least 1 parameter" in capsys.readouterr().err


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

    assert builtin.SysExe().execute(["echo", "ok"]) == 0
    assert builtin.SysExe().execute(["git", "status", "--short"]) == 42
    assert seen == [("echo ok", True), ("git status --short", True)]


def test_sysexe_routes_captured_stdout_and_stderr_when_non_console(monkeypatch):
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    stdout.bind(out_buf, routing="capture")
    stderr.bind(err_buf, routing="capture")

    class DummyResult:
        returncode = 3
        stdout = "captured out\n"
        stderr = "captured err\n"

    seen = []

    def fake_run(cmd, shell=False, capture_output=False, text=False):
        seen.append((cmd, shell, capture_output, text))
        return DummyResult()

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert builtin.SysExe().execute(["fake", "cmd"]) == 3
    assert seen == [("fake cmd", True, True, True)]
    assert out_buf.getvalue() == "captured out\n"
    assert err_buf.getvalue() == "captured err\n"


def test_sysexe_forwards_buffered_stdin(monkeypatch):
    stdin.bind("hello from stdin\n")

    class DummyResult:
        returncode = 0

    seen = []

    def fake_run(cmd, shell=False, input=None, text=False):
        seen.append((cmd, shell, input, text))
        return DummyResult()

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert builtin.SysExe().execute(["cat"]) == 0
    assert seen == [("cat", True, "hello from stdin\n", True)]


def test_sysexe_keyboard_interrupt_returns_130(monkeypatch):
    def raise_interrupt(*args, **kwargs):
        raise KeyboardInterrupt()

    monkeypatch.setattr(subprocess, "run", raise_interrupt)
    assert builtin.SysExe().execute(["sleep", "10"]) == 130


def test_sysexe_unexpected_exception_returns_error(monkeypatch, capsys):
    def raise_err(*args, **kwargs):
        raise OSError("shell failure")

    monkeypatch.setattr(subprocess, "run", raise_err)
    assert builtin.SysExe().execute(["badcmd"]) == 1
    err = capsys.readouterr().err
    assert "Failed to run host command" in err
    assert "shell failure" in err
