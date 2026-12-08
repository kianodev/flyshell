# src/flyshell/accounts/auth.py

from flyshell import BaseCmd, data
from flyshell.descriptors import stderr, stdin, stdout

import hashlib
import re
import secrets


def hash_password(password: str, salt: bytes | str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_bytes(16)
    elif isinstance(salt, str):
        salt = bytes.fromhex(salt)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 600000)
    return pwd_hash.hex(), salt.hex()


def verify_password(stored_hash: str, stored_salt: str, password: str) -> bool:
    if not stored_hash or not stored_salt or not password:
        return False
    try:
        salt_bytes = bytes.fromhex(stored_salt)
        attempt_hash, _ = hash_password(password, salt_bytes)
        return secrets.compare_digest(attempt_hash, stored_hash)
    except (ValueError, TypeError):
        return False


def setup_acc() -> bool:
    stdout("\nWelcome to Flyshell, New User!")
    stdout("Please follow the prompts to create your Flyshell profile.")
    while True:
        username = stdin("Create Username: ").strip()
        if not username:
            stderr.err("Username cannot be empty.\n")
        else:
            stdout(f"\nUsername set as '{username}'\n")
            break
    i = 5
    stdout("Your password MUST:")
    stdout("- Contain at least 10 total characters")
    stdout("- Contain 1 or more upper case letters")
    stdout("- Contain 1 or more lower case letters")
    stdout("- Contain 1 or more numbers")
    stdout("- Contain 1 or more special characters\n")
    while i > 0:
        password = stdin("Create Password: ", secret=True)
        confirm = stdin("Confirm Password: ", secret=True)
        if password != confirm:
            stderr.err("Passwords do not match.")
            i -= 1
            if i == 0:
                stderr.err("Too many attempts.\n")
                return False
            stdout(f"You have {i} attempts remaining.\n")
            continue
        has_upper = any(char.isupper() for char in password)
        has_lower = any(char.islower() for char in password)
        has_digit = any(char.isdigit() for char in password)
        has_speci = bool(re.search(r"[^a-zA-Z0-9]", password))
        if len(password) >= 10 and has_upper and has_lower and has_digit and has_speci:
            break
        else:
            stderr.err("Password does not meet required conditions.\n")
            i -= 1
            if i == 0:
                stderr.err("Too many attempts.\n")
                return False
            stdout(f"You have {i} attempts remaining.\n")
            continue
    pwd_hash, salt = hash_password(password)
    data.set_auth(username, pwd_hash, salt)
    stdout("\nSUCCESS: Account created successfully!")
    return True


def login_flow(is_lock: bool = False) -> bool:
    auth_info = data.get_auth()
    if not auth_info or "hash" not in auth_info:
        if not setup_acc():
            return False
        auth_info = data.get_auth()
    stored_user = auth_info.get("username", "User")
    stored_hash = auth_info.get("hash")
    stored_salt = auth_info.get("salt")
    if is_lock:
        stdin("\nFlyshell is locked. To unlock, press ENTER.")
        stdout(f"\nWelcome back, {stored_user}!")
    else:
        stdout(f"\nWelcome, {stored_user}!")
    i = 5
    while i > 0:
        entered_pwd = stdin("Enter Password: ", secret=True)
        if verify_password(stored_hash, stored_salt, entered_pwd):
            if is_lock:
                stdout()
            return True
        i -= 1
        stderr.err("Password does not match.")
        if i == 0:
            stderr.err("Too many attempts.")
            return False
        stdout(f"You have {i} attempts remaining.\n")
    return False


class Lock(BaseCmd):
    name = "lock"
    description = "Lock the Flyshell system"
    min_args = 0
    options = None
    aliases = []

    def execute(self, args: list[str]) -> tuple[int, str]:
        if login_flow(is_lock=True):
            return (0, "")
        else:
            return (-1, "\nShutting down...\n")
