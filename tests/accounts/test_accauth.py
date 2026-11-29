# tests/accounts/test_accauth.py

from flyshell import accounts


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
