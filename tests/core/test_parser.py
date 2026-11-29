# tests/core/test_parser.py

from flyshell import constants as c
from flyshell import core


def test_parse_simple_command():
    assert core.parse_commands("clear") == [(None, "clear")]


def test_parse_semicolon_chain():
    assert core.parse_commands("clear ; history") == [
        (None, "clear"),
        (";", "history"),
    ]


def test_parse_and_chain():
    assert core.parse_commands("cd mydir && dir") == [
        (None, "cd mydir"),
        ("&&", "dir"),
    ]


def test_parse_or_chain():
    assert core.parse_commands("open missing.txt || echo fallback") == [
        (None, "open missing.txt"),
        ("||", "echo fallback"),
    ]


def test_parse_preserves_operators_inside_quotes():
    assert core.parse_commands('echo "hello ; world && test"') == [
        (None, 'echo "hello ; world && test"')
    ]


def test_parse_unclosed_quote_returns_empty(capsys):
    assert core.parse_commands('echo "unterminated quote') == []
    assert 'Unclosed " quote detected' in capsys.readouterr().out


def test_parse_posix_backslash_escapes_operator_and_dangling_slash(monkeypatch, capsys):
    monkeypatch.setattr(c, "HOST_OS", "Linux")
    assert core.parse_commands(r"echo a \; b") == [(None, "echo a ; b")]

    assert core.parse_commands("echo trailing\\") == []
    assert "Dangling '\\' escape character" in capsys.readouterr().out


def test_parse_windows_preserves_path_backslashes_and_escapes_quotes(monkeypatch):
    monkeypatch.setattr(c, "HOST_OS", "Windows")
    assert core.parse_commands(r"cd C:\Users\kiano") == [(None, r"cd C:\Users\kiano")]
    assert core.parse_commands(r"echo \"quoted\"") == [(None, 'echo "quoted"')]


def test_parse_empty_string():
    assert core.parse_commands("") == []


def test_parse_whitespace_only():
    assert core.parse_commands("   ") == []
