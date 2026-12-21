# tests/native/test_diskops_bridge.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_native_bridge_reports_support():
    assert native.has_native_support() is True


def test_native_ping_returns_magic_number():
    assert bridge._native.ping() == 42


def test_translate_error_with_and_without_target():
    code, msg = bridge.translate_error(-1, target="notes.txt")
    assert code == 1
    assert "File or path not found for 'notes.txt'" in msg

    code_no_target, msg_no_target = bridge.translate_error(-6)
    assert code_no_target == 1
    assert "Directory is not empty" in msg_no_target


def test_translate_error_unknown_code_uses_fallback():
    code, msg = bridge.translate_error(-999, target="x")
    assert code == 1
    assert "Unknown native error" in msg
    assert "for 'x'" in msg


def test_emit_error_with_and_without_target(capsys):
    code = bridge.emit_error(-1, target="notes.txt")
    assert code == 1
    assert "File or path not found for 'notes.txt'" in capsys.readouterr().err

    code_no_target = bridge.emit_error(-6)
    assert code_no_target == 1
    assert "Directory is not empty" in capsys.readouterr().err


def test_emit_error_unknown_code_uses_fallback(capsys):
    code = bridge.emit_error(-999, target="x")
    assert code == 1
    err = capsys.readouterr().err
    assert "Unknown native error" in err
    assert "for 'x'" in err
