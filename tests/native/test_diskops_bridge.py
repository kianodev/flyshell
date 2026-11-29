# tests/native/test_diskops_bridge.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_native_bridge_reports_support():
    assert native.has_native_support() is True


def test_native_ping_returns_magic_number():
    assert bridge._native.ping() == 42
