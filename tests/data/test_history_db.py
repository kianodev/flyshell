# tests/data/test_history_db.py

from flyshell import data


def test_get_history_returns_all_in_chronological_order():
    data.append_history("cd /", "2026-10-10T10:00:00Z")
    data.append_history("dir", "2026-10-10T10:01:00Z")
    data.append_history("clear", "2026-10-10T10:02:00Z")
    all_history = data.get_history()
    assert [entry["command"] for entry in all_history] == ["cd /", "dir", "clear"]


def test_get_history_with_limit():
    data.append_history("cd /", "2026-10-10T10:00:00Z")
    data.append_history("dir", "2026-10-10T10:01:00Z")
    data.append_history("clear", "2026-10-10T10:02:00Z")
    limited = data.get_history(limit=2)
    assert [entry["command"] for entry in limited] == ["dir", "clear"]


def test_clear_history_empties_table():
    data.append_history("cd /", "2026-10-10T10:00:00Z")
    assert data.clear_history() is True
    assert data.get_history() == []
