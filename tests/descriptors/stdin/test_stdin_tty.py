# tests/descriptors/stdin/test_stdin_tty.py

from flyshell.descriptors import Stdin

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


def test_stdin_tty_isatty_is_true():
    stream = Stdin()
    assert stream.isatty() is True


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
