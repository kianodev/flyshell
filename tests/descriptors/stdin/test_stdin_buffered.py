# tests/descriptors/stdin/test_stdin_buffered.py

from flyshell.descriptors import Stdin

import getpass
import types
import pytest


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


def test_stdin_rebind_to_none_restores_tty_mode(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt="": "live")
    stream = Stdin("buffered\n")
    stream.bind(None)
    assert stream() == "live"


def test_stdin_buffered_isatty_is_false():
    stream = Stdin("piped\n")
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


def test_stdin_custom_textio_without_isatty_defaults_to_false():
    buf = types.SimpleNamespace(readline=lambda: "hi\n", read=lambda size=-1: "hi\n")
    stream = Stdin(buf)
    assert stream.isatty() is False
