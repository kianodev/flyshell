# tests/builtin/test_system.py

from flyshell import builtin, get_ctx

import os
import subprocess

# --- Cd ---


def test_cd_switches_to_target_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sub = tmp_path / "workspace"
    sub.mkdir()

    code, msg = builtin.Cd().execute([str(sub)])
    assert code == 0
    assert str(sub.resolve()) in msg
    assert os.getcwd() == str(sub.resolve())


def test_cd_defaults_to_home_directory(tmp_path, monkeypatch):
    fake_home = tmp_path / "fake_home"
    fake_home.mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        os.path, "expanduser", lambda p: str(fake_home) if p == "~" else p
    )

    code, msg = builtin.Cd().execute([])
    assert code == 0
    assert str(fake_home.resolve()) in msg


def test_cd_missing_directory_returns_error(tmp_path):
    missing = tmp_path / "does_not_exist"
    code, msg = builtin.Cd().execute([str(missing)])
    assert code == 1
    assert "not found" in msg


def test_cd_permission_denied_returns_error(monkeypatch):
    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "chdir", raise_perm)
    code, msg = builtin.Cd().execute(["/restricted"])
    assert code == 1
    assert "Permission denied" in msg


def test_cd_invalid_syntax_os_error_returns_error(monkeypatch):
    def raise_os(_):
        err = OSError("bad path")
        err.strerror = "Invalid argument"
        raise err

    monkeypatch.setattr(os, "chdir", raise_os)
    code, msg = builtin.Cd().execute(["bad\x00path"])
    assert code == 1
    assert "Invalid path syntax" in msg


# --- OpenFile ---


def test_open_empty_or_whitespace_returns_zero():
    code, msg = builtin.OpenFile().execute(['""'])
    assert code == 0
    assert msg == ""


def test_open_missing_target_returns_error(tmp_path, monkeypatch):
    monkeypatch.setattr("shutil.which", lambda _: None)
    missing = tmp_path / "ghost.pdf"

    code, msg = builtin.OpenFile().execute([str(missing)])
    assert code == 1
    assert "could not be found" in msg


def test_open_local_file_on_linux_calls_xdg_open(tmp_path, monkeypatch):
    sample = tmp_path / "notes.txt"
    sample.write_text("hi", encoding="utf-8")
    launched = []

    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kwargs: launched.append(cmd))

    code, msg = builtin.OpenFile().execute([str(sample)])
    assert code == 0
    assert "SUCCESS! Launched" in msg
    assert launched == [["xdg-open", str(sample)]]


def test_open_url_on_darwin_calls_open(monkeypatch):
    launched = []
    monkeypatch.setattr(get_ctx(), "host_os", "Darwin")
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kwargs: launched.append(cmd))

    code, msg = builtin.OpenFile().execute(["https://example.com"])
    assert code == 0
    assert "SUCCESS! Launched" in msg
    assert launched == [["open", "https://example.com"]]


def test_open_binary_on_windows_calls_startfile(monkeypatch):
    started = []
    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    monkeypatch.setattr("shutil.which", lambda name: "C:\\Windows\\notepad.exe")
    monkeypatch.setattr(
        os, "startfile", lambda target: started.append(target), raising=False
    )

    code, msg = builtin.OpenFile().execute(["notepad"])
    assert code == 0
    assert "SUCCESS! Launched" in msg
    assert started == ["notepad"]


def test_open_launch_exception_returns_system_error(monkeypatch):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")

    def raise_popen(*args, **kwargs):
        raise OSError("no display")

    monkeypatch.setattr(subprocess, "Popen", raise_popen)

    code, msg = builtin.OpenFile().execute(["https://example.com"])
    assert code == 1
    assert "Failed to open" in msg
    assert "no display" in msg


# --- SysExe ---


def test_sysexe_empty_args_returns_error():
    code, msg = builtin.SysExe().execute([])
    assert code == 1
    assert "requires at least 1 parameter" in msg


def test_sysexe_runs_host_command_and_propagates_returncode(monkeypatch):
    seen = []

    class DummyResult:
        returncode = 42

    def fake_run(cmd, shell=False):
        seen.append((cmd, shell))
        return DummyResult()

    monkeypatch.setattr(subprocess, "run", fake_run)
    code, msg = builtin.SysExe().execute(["echo", "hello"])
    assert code == 42
    assert msg == ""
    assert seen == [("echo hello", True)]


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
