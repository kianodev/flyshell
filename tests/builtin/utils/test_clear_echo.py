# tests/builtin/utils/test_clear_echo.py

from flyshell import constants as c
from flyshell import builtin

import codecs
import pytest


def test_clear_writes_escape_code_and_has_cls_alias(capsys):
    cmd = builtin.Clear()
    assert "cls" in cmd.aliases
    assert cmd.execute([]) == 0
    assert capsys.readouterr().out == c.CLEAR_SCREEN


def test_echo_joins_arguments_with_spaces(capsys):
    assert builtin.Echo().execute(["Hello", "World"]) == 0
    assert capsys.readouterr().out == "Hello World\n"


@pytest.mark.parametrize(
    ("raw_arg", "expected"),
    [
        (r"Line1\nLine2", "Line1\nLine2"),
        (r"Col1\tCol2", "Col1\tCol2"),
        (r"\x41\x42\x43", "ABC"),
        (r"\u2603", "☃"),
        (r"\U0001F680", "🚀"),
        (r"\101", "A"),
        (r"Backslash\\Path", r"Backslash\Path"),
    ],
)
def test_echo_decodes_supported_escape_sequences(capsys, raw_arg, expected):
    assert builtin.Echo().execute([raw_arg]) == 0
    assert capsys.readouterr().out == f"{expected}\n"


def test_echo_preserves_unmatched_backslashes_and_non_ascii(capsys):
    assert builtin.Echo().execute([r"héllo 🚀 C:\Users\kiano\z"]) == 0
    assert capsys.readouterr().out == "héllo 🚀 C:\\Users\\kiano\\z\n"


def test_echo_falls_back_to_raw_text_if_decode_fails(monkeypatch, capsys):
    def bad_decode(*args, **kwargs):
        raise ValueError("decode boom")

    monkeypatch.setattr(codecs, "decode", bad_decode)
    assert builtin.Echo().execute([r"Line1\nLine2"]) == 0
    assert capsys.readouterr().out == "Line1\\nLine2\n"
