# tests/descriptors/test_stdin.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import Stdin, stdin

import getpass
import pytest


def test_stdin_metadata_defaults():
    stream = Stdin()
    assert (stream.fd, stream.name, stream.mode) == (0, "stdin", "r")


def test_stdin_tty_call_reads_from_builtin_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt="": f"echo:{prompt}")
    stream = Stdin()
    assert stream("Enter: ") == "echo:Enter: "


def test_stdin_secret_call_uses_getpass(monkeypatch):
    monkeypatch.setattr(getpass, "getpass", lambda prompt="": f"secret:{prompt}")
    stream = Stdin()
    assert stream("Password: ", secret=True) == "secret:Password: "


def test_stdin_buffered_string_call_strips_line_endings():
    stream = Stdin("alpha\r\nbeta\n")
    assert (stream(), stream()) == ("alpha", "beta")


def test_stdin_buffered_read_returns_full_payload():
    stream = Stdin("line 1\nline 2\n")
    assert stream.read() == "line 1\nline 2\n"


def test_stdin_buffered_read_respects_size_limit():
    stream = Stdin("abcdef")
    assert stream.read(3) == "abc"


def test_stdin_buffered_readline_preserves_newline():
    stream = Stdin("first\nsecond\n")
    assert stream.readline() == "first\n"


def test_stdin_tty_isatty_is_true():
    stream = Stdin()
    assert stream.isatty() is True


def test_stdin_rebind_to_none_restores_tty_mode(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt="": "live")
    stream = Stdin("buffered\n")
    stream.bind(None)
    assert stream() == "live"


def test_stdin_proxy_delegates_to_active_context():
    stdin.bind("from_proxy\n")
    assert stdin() == "from_proxy"


def test_stdin_buffered_isatty_is_false():
    stream = Stdin("piped\n")
    assert stream.isatty() is False


def test_stdin_closed_isatty_returns_false():
    stream = Stdin()
    stream.close()
    assert stream.isatty() is False


def test_stdin_empty_string_buffer_raises_eof_on_call():
    stream = Stdin("")
    with pytest.raises(EOFError, match="EOF when reading from buffered stdin"):
        stream()


def test_stdin_exhausted_buffer_raises_eof_on_subsequent_call():
    stream = Stdin("only_line\n")
    stream()
    with pytest.raises(EOFError):
        stream()


def test_stdin_exhausted_buffer_readline_returns_empty_string():
    stream = Stdin("")
    assert stream.readline() == ""


def test_stdin_tty_readline_returns_empty_string_on_eof(monkeypatch):
    def raise_eof():
        raise EOFError()

    monkeypatch.setattr("builtins.input", raise_eof)
    stream = Stdin()
    assert stream.readline() == ""


def test_stdin_tty_read_collects_until_eof_and_slices(monkeypatch):
    lines = iter(["one", "two", EOFError()])

    def fake_input():
        val = next(lines)
        if isinstance(val, BaseException):
            raise val
        return val

    monkeypatch.setattr("builtins.input", fake_input)
    stream = Stdin()
    assert stream.read(5) == "one\nt"


def test_stdin_tty_call_propagates_keyboard_interrupt(monkeypatch):
    def raise_interrupt(prompt=""):
        raise KeyboardInterrupt()

    monkeypatch.setattr("builtins.input", raise_interrupt)
    stream = Stdin()
    with pytest.raises(KeyboardInterrupt):
        stream()


def test_stdin_tty_call_propagates_eof_error(monkeypatch):
    def raise_eof(prompt=""):
        raise EOFError()

    monkeypatch.setattr("builtins.input", raise_eof)
    stream = Stdin()
    with pytest.raises(EOFError):
        stream()


def test_stdin_secret_call_propagates_keyboard_interrupt(monkeypatch):
    def raise_interrupt(prompt=""):
        raise KeyboardInterrupt()

    monkeypatch.setattr(getpass, "getpass", raise_interrupt)
    stream = Stdin()
    with pytest.raises(KeyboardInterrupt):
        stream("Pwd: ", secret=True)


def test_stdin_buffered_secret_ignores_getpass_and_reads_buffer(monkeypatch):
    monkeypatch.setattr(
        getpass, "getpass", lambda prompt="": pytest.fail("getpass should not run")
    )
    stream = Stdin("piped_secret\n")
    assert stream("Pwd: ", secret=True) == "piped_secret"


def test_stdin_buffered_whitespace_only_line_is_preserved():
    stream = Stdin("   \n")
    assert stream() == "   "


def test_stdin_buffered_trailing_line_without_newline_reads_cleanly():
    stream = Stdin("no_trailing_newline")
    assert stream() == "no_trailing_newline"


def test_stdin_buffered_unicode_and_emoji_payload():
    stream = Stdin("héllo 🚀\n")
    assert stream() == "héllo 🚀"


def test_stdin_closed_raises_on_call():
    stream = Stdin("data\n")
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream()


def test_stdin_closed_raises_on_readline():
    stream = Stdin("data\n")
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream.readline()


def test_stdin_closed_raises_on_read():
    stream = Stdin("data\n")
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream.read()


def test_stdin_closed_raises_on_bind():
    stream = Stdin()
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream.bind("new\n")


def test_stdin_custom_textio_without_isatty_defaults_to_false():
    import types

    buf = types.SimpleNamespace(readline=lambda: "hi\n", read=lambda size=-1: "hi\n")
    stream = Stdin(buf)
    assert stream.isatty() is False


def test_context_get_fd_raises_key_error_for_unregistered_fd():
    with pytest.raises(KeyError, match="File descriptor 99"):
        get_ctx().get_fd(99)


def test_context_reset_closes_old_stdin_and_installs_fresh_descriptor():
    ctx = get_ctx()
    old_fd0 = ctx.get_fd(0)
    ctx.reset()
    assert old_fd0.closed is True and ctx.get_fd(0).closed is False


def test_stdin_proxy_isolates_separate_flyctx_instances(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    stdin.bind("from_a\n")
    set_ctx(ctx_b)
    assert stdin.isatty() is True
