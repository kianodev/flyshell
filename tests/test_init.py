# tests/test_init.py

import flyshell


def test_native_extension_loaded():
    assert flyshell.check_native() is True


def test_check_native_returns_false_when_extension_missing(monkeypatch):
    monkeypatch.setattr(flyshell, "_native_diskops", None)
    assert flyshell.check_native() is False
