# tests/accounts/test_auth.py

from flyshell import accounts, data

import getpass


def test_hash_password_generates_hex():
    raw_password = "SecurePassword123!"
    pwd_hash, salt = accounts.hash_password(raw_password)
    assert isinstance(pwd_hash, str)
    assert isinstance(salt, str)
    assert len(salt) == 32


def test_verify_password_success():
    raw_password = "SecurePassword123!"
    pwd_hash, salt = accounts.hash_password(raw_password)
    assert accounts.verify_password(pwd_hash, salt, raw_password) is True


def test_verify_password_failure():
    raw_password = "SecurePassword123!"
    pwd_hash, salt = accounts.hash_password(raw_password)
    assert accounts.verify_password(pwd_hash, salt, "IncorrectPassword987!") is False


def test_verify_password_tampered_salt():
    raw_password = "SecurePassword123!"
    pwd_hash, _ = accounts.hash_password(raw_password)
    fake_salt = "00" * 16
    assert accounts.verify_password(pwd_hash, fake_salt, raw_password) is False


def test_verify_password_empty_or_invalid_hex_returns_false():
    assert accounts.verify_password("", "aa" * 16, "Password123!") is False
    assert accounts.verify_password("aa" * 32, "not_hex", "Password123!") is False


def test_setup_acc_retries_empty_username_and_succeeds(monkeypatch):
    inputs = iter(["", "   ", "kiano"])
    passwords = iter(["ValidPass123!", "ValidPass123!"])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    monkeypatch.setattr(getpass, "getpass", lambda _: next(passwords))

    assert accounts.setup_acc() is True
    record = data.get_auth()
    assert record is not None
    assert record["username"] == "kiano"
    assert (
        accounts.verify_password(record["hash"], record["salt"], "ValidPass123!")
        is True
    )


def test_setup_acc_locks_out_after_five_failed_password_attempts(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "kiano")
    passwords = iter(
        [
            "Mismatch1!",
            "Mismatch2!",  # attempt 1: mismatch
            "short1!",
            "short1!",  # attempt 2: < 10 chars
            "nouppercase1!",
            "nouppercase1!",  # attempt 3: no upper
            "NOLOWERCASE1!",
            "NOLOWERCASE1!",  # attempt 4: no lower
            "NoSpecialChar1",
            "NoSpecialChar1",  # attempt 5: no special char
        ]
    )
    monkeypatch.setattr(getpass, "getpass", lambda _: next(passwords))

    assert accounts.setup_acc() is False
    assert data.get_auth() is None


def test_login_flow_triggers_setup_when_no_account_exists(monkeypatch):
    pwd_hash, salt = accounts.hash_password("ValidPass123!")

    def fake_setup():
        data.set_auth("newuser", pwd_hash, salt)
        return True

    monkeypatch.setattr(accounts.auth, "setup_acc", fake_setup)
    monkeypatch.setattr(getpass, "getpass", lambda _: "ValidPass123!")

    assert accounts.login_flow() is True


def test_login_flow_returns_false_if_setup_fails(monkeypatch):
    monkeypatch.setattr(accounts.auth, "setup_acc", lambda: False)
    assert accounts.login_flow() is False


def test_login_flow_lock_mode_and_wrong_password_lockout(monkeypatch):
    pwd_hash, salt = accounts.hash_password("ValidPass123!")
    data.set_auth("kiano", pwd_hash, salt)

    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or "")
    monkeypatch.setattr(getpass, "getpass", lambda _: "WrongPass123!")

    assert accounts.login_flow(is_lock=True) is False
    assert any("Flyshell is locked" in p for p in prompts)


def test_lock_command_returns_zero_on_unlock(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(
        accounts.auth,
        "login_flow",
        lambda is_lock=False: calls.append(is_lock) or True,
    )
    assert accounts.Lock().execute([]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert calls == [True]


def test_lock_command_returns_shutdown_on_failed_unlock(monkeypatch, capsys):
    monkeypatch.setattr(accounts.auth, "login_flow", lambda is_lock=False: False)
    assert accounts.Lock().execute([]) == -1
    assert "Shutting down..." in capsys.readouterr().err
