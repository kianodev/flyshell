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
    assert msg == "\nSystem Error: File or path not found for 'notes.txt'\n"

    code_no_target, msg_no_target = bridge.translate_error(-6)
    assert code_no_target == 1
    assert msg_no_target == "\nDirectory Error: Directory is not empty.\n"


def test_translate_error_unknown_code_uses_fallback():
    code, msg = bridge.translate_error(-999, target="x")
    assert code == 1
    assert "Unknown native error." in msg
    assert "for 'x'" in msg
