# tests/core/dispatcher/test_dispatcher_cmds.py

from flyshell import BaseCmd, ParentCmd, core, data, get_ctx
from flyshell.descriptors import stderr, stdout

import io
import pytest
import types


def test_log_appends_utc_history_entry():
    core.log("echo hello")
    entries = data.get_history()
    assert len(entries) == 1
    assert entries[0]["command"] == "echo hello"
    assert entries[0]["timestamp"].endswith("Z")


def test_execute_single_invalid_shlex_syntax_returns_error(capsys):
    assert core.execute_single('echo "unclosed') == 1
    assert "Invalid syntax." in capsys.readouterr().err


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
    assert "requires at least 1 parameter" in capsys.readouterr().err
    assert get_ctx().session_cmd_count == 0

    assert core.execute_single("broken crash") == 1
    assert "Failed during execution of 'broken'" in capsys.readouterr().err

    assert core.execute_single("broken badret") == 1
    assert "Unknown exit code error occurred" in capsys.readouterr().err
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
    assert "is not a recognised command" in capsys.readouterr().err


def test_execute_single_int_return_codes_and_no_double_print(monkeypatch, capsys):
    class MigratedCmd(BaseCmd):
        name = "migrated"
        min_args = 1

        def execute(self, args):
            if args[0] == "ok":
                stdout("direct stream output")
                return 0
            if args[0] == "fail":
                stderr.err("direct error output")
                return 1
            if args[0] == "exit0":
                return -1
            if args[0] == "exit1":
                return -2
            return 0

    monkeypatch.setitem(core.COMMAND_REGISTRY, "migrated", MigratedCmd())

    assert core.execute_single("migrated ok") == 0
    captured = capsys.readouterr()
    assert captured.out == "direct stream output\n"
    assert get_ctx().session_cmd_count == 1

    assert core.execute_single("migrated fail") == 1
    captured_err = capsys.readouterr()
    assert captured_err.out == ""
    assert "direct error output" in captured_err.err
    assert get_ctx().session_cmd_count == 2

    with pytest.raises(SystemExit) as exc0:
        core.execute_single("migrated exit0")
    assert exc0.value.code == 0

    with pytest.raises(SystemExit) as exc1:
        core.execute_single("migrated exit1")
    assert exc1.value.code == 1


@pytest.mark.parametrize(
    "bad_return", ["not-a-tuple", True, False, None, 3.14, [0, ""]]
)
def test_execute_single_rejects_invalid_return_types(monkeypatch, capsys, bad_return):
    class BadReturnCmd(BaseCmd):
        name = "badret"

        def execute(self, args):
            return bad_return

    monkeypatch.setitem(core.COMMAND_REGISTRY, "badret", BadReturnCmd())

    assert core.execute_single("badret") == 1
    assert "Unknown exit code error occurred" in capsys.readouterr().err


def test_execute_single_parent_cmd_help_supports_int_returns(monkeypatch, capsys):
    class IntParent(ParentCmd):
        name = "intfam"

        def execute(self, args):
            if args == ["--help"]:
                stdout("intfam help output")
                return 0
            stderr.err("intfam bad help flag")
            return 1

    monkeypatch.setitem(core.COMMAND_REGISTRY, "intfam", IntParent())

    assert core.execute_single("intfam --help") == 0
    assert capsys.readouterr().out == "intfam help output\n"

    assert core.execute_single("intfam sub -h") == 1
    assert "intfam bad help flag" in capsys.readouterr().err


def _make_tty_sink() -> tuple[io.StringIO, types.SimpleNamespace]:
    buf = io.StringIO()
    sink = types.SimpleNamespace(
        write=buf.write,
        flush=buf.flush,
        isatty=lambda: True,
    )
    return buf, sink


def test_execute_single_emits_render_frame_when_stdout_is_tty(monkeypatch):
    class FramedStreamCmd(BaseCmd):
        name = "framed_stream"

        def header(self, args):
            return f"=== HEADER ({args[0]}) ==="

        def footer(self, args):
            return "=== FOOTER ==="

        def execute(self, args):
            stdout(f"body:{args[0]}")
            return 0

    class FramedLegacyCmd(BaseCmd):
        name = "framed_legacy"

        def header(self, args):
            return "--- START ---"

        def footer(self, args):
            return "--- END ---"

        def execute(self, args):
            return (0, "legacy body")

    monkeypatch.setitem(core.COMMAND_REGISTRY, "framed_stream", FramedStreamCmd())
    monkeypatch.setitem(core.COMMAND_REGISTRY, "framed_legacy", FramedLegacyCmd())

    buf, tty_sink = _make_tty_sink()
    stdout.bind(tty_sink)

    assert core.execute_single("framed_stream item.txt") == 0
    assert buf.getvalue() == (
        "=== HEADER (item.txt) ===\n" "body:item.txt\n" "=== FOOTER ===\n"
    )

    buf.seek(0)
    buf.truncate(0)

    assert core.execute_single("framed_legacy") == 0
    assert buf.getvalue() == ("--- START ---\n" "legacy body\n" "--- END ---\n")


def test_execute_single_suppresses_render_frame_in_capture_mode(monkeypatch):
    called = []

    class FramedCmd(BaseCmd):
        name = "framed_cap"

        def header(self, args):
            called.append("header")
            return "=== HEADER ==="

        def footer(self, args):
            called.append("footer")
            return "=== FOOTER ==="

        def execute(self, args):
            stdout("captured body")
            return 0

    monkeypatch.setitem(core.COMMAND_REGISTRY, "framed_cap", FramedCmd())

    capture_buf = io.StringIO()
    stdout.bind(capture_buf, routing="capture")

    assert core.execute_single("framed_cap") == 0
    assert capture_buf.getvalue() == "captured body\n"
    assert called == []


def test_execute_single_skips_render_frame_for_parent_cmd(monkeypatch):
    framed = []

    class FramedParent(ParentCmd):
        name = "framed_fam"

        def header(self, args):
            framed.append("header")
            return "PARENT HEADER"

        def footer(self, args):
            framed.append("footer")
            return "PARENT FOOTER"

        def execute(self, args):
            stdout("subcommand output")
            return 0

    monkeypatch.setitem(core.COMMAND_REGISTRY, "framed_fam", FramedParent())

    buf, tty_sink = _make_tty_sink()
    stdout.bind(tty_sink)

    assert core.execute_single("framed_fam sub") == 0
    assert buf.getvalue() == "subcommand output\n"
    assert framed == []
