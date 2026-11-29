# tests/test_init.py

import flyshell


def test_native_extension_loaded():
    assert flyshell.check_native() is True
