# tests/builtin/test_lifecycle.py

from flyshell import builtin


def test_sleep_rejects_non_numeric_argument():
    code, msg = builtin.Sleep().execute(["not_a_number"])
    assert code == 1
    assert "Invalid argument" in msg


def test_sleep_rejects_missing_argument():
    code, _ = builtin.Sleep().execute([])
    assert code == 1
