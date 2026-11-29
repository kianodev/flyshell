# tests/builtin/test_utils.py

from flyshell import builtin, data

import codecs


def test_echo_joins_arguments_with_spaces():
    code, msg = builtin.Echo().execute(["Hello", "World"])
    assert code == 0
    assert "Hello World" in msg


def test_echo_decodes_escape_sequences():
    code, msg = builtin.Echo().execute([r"Line1\nLine2"])
    assert code == 0
    assert "Line1\nLine2" in msg


def test_echo_preserves_non_ascii_characters():
    code, msg = builtin.Echo().execute([r"héllo 🚀\nworld"])
    assert code == 0
    assert "héllo 🚀\nworld" in msg


def test_echo_falls_back_to_raw_text_if_decode_fails(monkeypatch):
    def bad_decode(*args, **kwargs):
        raise ValueError("decode boom")

    monkeypatch.setattr(codecs, "decode", bad_decode)
    code, msg = builtin.Echo().execute([r"Line1\nLine2"])
    assert code == 0
    assert r"Line1\nLine2" in msg


def test_clear_returns_escape_code():
    code, msg = builtin.Clear().execute([])
    assert code == 0
    assert msg == "\033[H\033[2J"


def test_history_when_empty():
    code, msg = builtin.History().execute([])
    assert code == 0
    assert "History is empty." in msg


def test_history_with_numeric_limit():
    data.append_history("cmd1", "2026-01-01T00:00:00Z")
    data.append_history("cmd2", "2026-01-01T00:01:00Z")
    code, msg = builtin.History().execute(["1"])
    assert code == 0
    assert "cmd2" in msg
    assert "cmd1" not in msg


def test_history_with_all_argument():
    data.append_history("cmd1", "2026-01-01T00:00:00Z")
    data.append_history("cmd2", "2026-01-01T00:01:00Z")
    code, msg = builtin.History().execute(["all"])
    assert code == 0
    assert "cmd1" in msg
    assert "cmd2" in msg


def test_history_rejects_zero_limit():
    code, msg = builtin.History().execute(["0"])
    assert code == 1
    assert "Invalid argument '0'" in msg


def test_history_rejects_non_numeric_argument():
    code, msg = builtin.History().execute(["abc"])
    assert code == 1
    assert "Invalid argument 'abc'" in msg
