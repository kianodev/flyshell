# tests/data/test_auth_db.py

from flyshell import data


def test_get_auth_returns_none_when_unset():
    assert data.get_auth() is None


def test_set_and_get_auth():
    data.set_auth("alice", "hashed_secret", "random_salt")
    record = data.get_auth()
    assert record is not None
    assert record["username"] == "alice"
    assert record["hash"] == "hashed_secret"
    assert record["salt"] == "random_salt"
    assert "created_at" in record


def test_clear_auth_removes_record():
    data.set_auth("alice", "hashed_secret", "random_salt")
    assert data.clear_auth() is True
    assert data.get_auth() is None
