# tests/builtin/lifecycle/test_reboot.py

from flyshell import builtin, data, get_ctx, pkgm

import os
import signal
import subprocess
import sys
import pytest


def test_reboot_alias_restart_is_configured():
    assert "restart" in builtin.Reboot.aliases


def test_reboot_posix_calls_execv_with_python_executable(monkeypatch, capsys):
    exec_calls = []
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(sys, "argv", ["-m", "flyshell"])
    monkeypatch.setattr(os, "execv", lambda exe, args: exec_calls.append((exe, args)))

    assert builtin.Reboot().execute([]) == 0
    assert exec_calls == [(sys.executable, [sys.executable, "-m", "flyshell"])]
    assert "Restarting Flyshell..." in capsys.readouterr().out


def test_reboot_posix_direct_script_omits_python_prefix(monkeypatch):
    exec_calls = []
    monkeypatch.setattr(get_ctx(), "host_os", "Darwin")
    monkeypatch.setattr(sys, "argv", ["/usr/local/bin/flyshell", "--flag"])
    monkeypatch.setattr(os, "execv", lambda exe, args: exec_calls.append((exe, args)))

    builtin.Reboot().execute([])
    assert exec_calls == [
        ("/usr/local/bin/flyshell", ["/usr/local/bin/flyshell", "--flag"])
    ]


def test_reboot_unloads_plugins_and_flushes_caches_before_exec(monkeypatch):
    events = []
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(sys, "argv", ["/usr/local/bin/flyshell"])
    monkeypatch.setattr(pkgm, "unload_plugins", lambda: events.append("unload"))
    monkeypatch.setattr(data, "dump_all_caches", lambda: events.append("dump") or {})
    monkeypatch.setattr(os, "execv", lambda exe, args: events.append("execv"))

    builtin.Reboot().execute([])
    assert events == ["unload", "dump", "execv"]


@pytest.mark.parametrize("exit_code", [0, 3])
def test_reboot_windows_runs_subprocess_propagates_code_and_restores_sigint(
    monkeypatch, exit_code
):
    ran = []
    sig_calls = []

    class DummyProc:
        returncode = exit_code

    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    monkeypatch.setattr(sys, "argv", ["FLYSHELL.EXE"])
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

    assert exc_info.value.code == exit_code
    assert ran == [["FLYSHELL.EXE"]]
    assert sig_calls[0] == (signal.SIGINT, signal.SIG_IGN)
    assert sig_calls[1] == (signal.SIGINT, "PREV_HANDLER")
