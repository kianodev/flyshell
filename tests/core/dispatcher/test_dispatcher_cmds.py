# tests/core/dispatcher/test_dispatcher_cmds.py

from flyshell import BaseCmd, core, data, get_ctx

import pytest


def test_log_appends_utc_history_entry():
    core.log("echo hello")
    entries = data.get_history()
    assert len(entries) == 1
    assert entries[0]["command"] == "echo hello"
    assert entries[0]["timestamp"].endswith("Z")


def test_execute_single_invalid_shlex_syntax_returns_error(capsys):
    assert core.execute_single('echo "unclosed') == 1
    assert "Command Error: Invalid syntax." in capsys.readouterr().out


def test_execute_single_windows_preserves_backslashes_in_shlex(monkeypatch):
    received = []

    class CaptureCmd(BaseCmd):
        name = "capwin"

        def execute(self, args):
            received.extend(args)
            return (0, "")

    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    monkeypatch.setitem(core.COMMAND_REGISTRY, "capwin", CaptureCmd())

    assert core.execute_single(r"capwin C:\Users\kiano\file.txt") == 0
    assert received == [r"C:\Users\kiano\file.txt"]


def test_execute_single_empty_input_returns_zero():
    assert core.execute_single("   ") == 0


def test_execute_single_help_flags_for_command_and_parent_cmd(capsys):
    assert core.execute_single("echo -h") == 0
    assert "Command: echo" in capsys.readouterr().out
    assert get_ctx().session_cmd_count == 0

    assert core.execute_single("fs --help") == 0
    assert "Command Family: fs" in capsys.readouterr().out
    assert get_ctx().session_cmd_count == 0


def test_execute_single_executes_command_alias_and_increments_session_count(capsys):
    assert core.execute_single("cls") == 0
    assert get_ctx().session_cmd_count == 1
    assert capsys.readouterr().out != ""


def test_execute_single_command_min_args_exception_and_exit_codes(monkeypatch, capsys):
    class BrokenCmd(BaseCmd):
        name = "broken"
        min_args = 1

        def execute(self, args):
            if args[0] == "crash":
                raise RuntimeError("cmd boom")
            if args[0] == "exit0":
                return (-1, "bye")
            if args[0] == "exit1":
                return (-2, "fatal")
            return "not-a-tuple"

    monkeypatch.setitem(core.COMMAND_REGISTRY, "broken", BrokenCmd())

    assert core.execute_single("broken") == 1
    assert "requires at least 1 parameter" in capsys.readouterr().out
    assert get_ctx().session_cmd_count == 0

    assert core.execute_single("broken crash") == 1
    assert "Failed during execution of 'broken'" in capsys.readouterr().out

    assert core.execute_single("broken badret") == 1
    assert "Unknown exit code error occurred" in capsys.readouterr().out
    assert get_ctx().session_cmd_count == 1

    with pytest.raises(SystemExit) as exc0:
        core.execute_single("broken exit0")
    assert exc0.value.code == 0

    with pytest.raises(SystemExit) as exc1:
        core.execute_single("broken exit1")
    assert exc1.value.code == 1


def test_execute_single_does_not_log_history_command(monkeypatch):
    logged = []
    monkeypatch.setattr(core.dispatcher, "log", lambda cmd: logged.append(cmd))

    assert core.execute_single("history") == 0
    assert logged == []


def test_execute_single_unknown_command_returns_error(capsys):
    assert core.execute_single("totally_unknown_cmd") == 1
    assert "is not a recognised command" in capsys.readouterr().out
