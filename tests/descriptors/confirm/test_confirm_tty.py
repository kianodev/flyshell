# tests/descriptors/confirm/test_confirm_tty.py

from flyshell.descriptors import Confirm, stdin

import io
import types
import pytest


def _tty_stream(lines: list[str]) -> types.SimpleNamespace:
    buf = io.StringIO("".join(f"{line}\n" for line in lines))
    return types.SimpleNamespace(
        readline=buf.readline,
        isatty=lambda: True,
    )


def test_confirm_force_true_returns_true_without_prompting():
    called = []
    desc = Confirm(prompt_fn=lambda p: called.append(p) or "n")
    assert (desc("Wipe everything?", force=True), called) == (True, [])


def test_confirm_force_true_bypasses_non_tty_bound_string():
    desc = Confirm("n\n")
    assert desc("Overwrite?", force=True) is True


def test_confirm_force_true_bypasses_piped_stdin():
    stdin.bind("piped_data\n")
    desc = Confirm()
    assert desc("Delete?", force=True) is True


def test_confirm_isatty_returns_true_when_unbound_and_stdin_is_tty():
    assert Confirm().isatty() is True


def test_confirm_raises_runtime_error_when_bound_to_non_tty_string():
    desc = Confirm("y\n")
    with pytest.raises(RuntimeError, match="non-TTY stream"):
        desc("Proceed?")


def test_confirm_raises_runtime_error_when_stdin_is_piped():
    stdin.bind("y\n")
    desc = Confirm()
    with pytest.raises(RuntimeError, match="non-TTY stream"):
        desc("Proceed?")


def test_confirm_isatty_returns_false_when_stdin_is_piped():
    stdin.bind("piped\n")
    assert Confirm().isatty() is False


def test_confirm_isatty_returns_false_when_bound_to_stringio():
    assert Confirm(io.StringIO("y\n")).isatty() is False


def test_confirm_returns_false_on_keyboard_interrupt():
    def raise_interrupt(_: str) -> str:
        raise KeyboardInterrupt()

    desc = Confirm(prompt_fn=raise_interrupt)
    assert desc("Abort?", default=True) is False


def test_confirm_returns_false_on_eof_error_from_prompt_fn():
    def raise_eof(_: str) -> str:
        raise EOFError()

    desc = Confirm(prompt_fn=raise_eof)
    assert desc("Abort?", default=True) is False


def test_confirm_returns_false_on_empty_tty_buffer_eof():
    desc = Confirm(_tty_stream([]))
    assert desc("Abort?", default=True) is False


def test_confirm_strict_mode_exits_cleanly_as_false_on_eof_after_invalid_input():
    desc = Confirm(_tty_stream(["invalid"]))
    assert desc("Confirm?", default=None, strict=True) is False
