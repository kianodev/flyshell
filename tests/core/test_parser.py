# tests/core/test_parser.py

from flyshell import core, get_ctx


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


def test_parse_mixed_multi_step_chain_and_empty_segments():
    assert core.parse_commands("a ; b && c || d") == [
        (None, "a"),
        (";", "b"),
        ("&&", "c"),
        ("||", "d"),
    ]
    assert core.parse_commands("; ; echo ok ;") == [(";", "echo ok")]


def test_parse_preserves_single_ampersand_and_pipe_characters():
    assert core.parse_commands("echo foo & bar | baz") == [
        (None, "echo foo & bar | baz")
    ]


def test_parse_preserves_operators_and_nested_quotes():
    assert core.parse_commands('echo "hello ; world && test"') == [
        (None, 'echo "hello ; world && test"')
    ]
    assert core.parse_commands("echo 'single ; quote || test'") == [
        (None, "echo 'single ; quote || test'")
    ]
    assert core.parse_commands("""echo "it's ; fine" 'say "hi && bye"'""") == [
        (None, """echo "it's ; fine" 'say "hi && bye"'""")
    ]


def test_parse_unclosed_quotes_return_empty(capsys):
    assert core.parse_commands('echo "unterminated quote') == []
    assert 'Unclosed " quote detected' in capsys.readouterr().err

    assert core.parse_commands("echo 'unterminated single") == []
    assert "Unclosed ' quote detected" in capsys.readouterr().err


def test_parse_posix_backslash_escapes_operator_and_dangling_slash(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    assert core.parse_commands(r"echo a \; b") == [(None, "echo a ; b")]

    assert core.parse_commands("echo trailing\\") == []
    assert "Dangling '\\' escape character" in capsys.readouterr().err


def test_parse_windows_backslashes_and_quote_escapes(monkeypatch):
    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    assert core.parse_commands(r"cd C:\Users\kiano") == [(None, r"cd C:\Users\kiano")]
    assert core.parse_commands("echo C:\\temp\\") == [(None, "echo C:\\temp\\")]
    assert core.parse_commands(r"echo \"quoted\" \'single\'") == [
        (None, "echo \"quoted\" 'single'")
    ]


def test_parse_empty_and_whitespace_strings():
    assert core.parse_commands("") == []
    assert core.parse_commands("   ") == []
