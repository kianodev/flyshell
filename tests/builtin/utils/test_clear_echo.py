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


def test_echo_joins_arguments_with_spaces():
    code, msg = builtin.Echo().execute(["Hello", "World"])
    assert code == 0
    assert msg == "\nHello World\n"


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
def test_echo_decodes_supported_escape_sequences(raw_arg, expected):
    code, msg = builtin.Echo().execute([raw_arg])
    assert code == 0
    assert msg == f"\n{expected}\n"


def test_echo_preserves_unmatched_backslashes_and_non_ascii():
    code, msg = builtin.Echo().execute([r"héllo 🚀 C:\Users\kiano\z"])
    assert code == 0
    assert msg == "\nhéllo 🚀 C:\\Users\\kiano\\z\n"


def test_echo_falls_back_to_raw_text_if_decode_fails(monkeypatch):
    def bad_decode(*args, **kwargs):
        raise ValueError("decode boom")

    monkeypatch.setattr(codecs, "decode", bad_decode)
    code, msg = builtin.Echo().execute([r"Line1\nLine2"])
    assert code == 0
    assert msg == "\nLine1\\nLine2\n"
