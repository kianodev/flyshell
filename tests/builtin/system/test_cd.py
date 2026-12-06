# tests/builtin/system/test_cd.py

from flyshell import builtin

import os


def test_cd_switches_to_target_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sub = tmp_path / "workspace"
    sub.mkdir()

    code, msg = builtin.Cd().execute([str(sub)])
    assert code == 0
    assert str(sub.resolve()) in msg
    assert os.getcwd() == str(sub.resolve())


def test_cd_joins_multi_word_directory_names_with_spaces(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    spaced = tmp_path / "my project folder"
    spaced.mkdir()

    code, msg = builtin.Cd().execute(["my", "project", "folder"])
    assert code == 0
    assert str(spaced.resolve()) in msg
    assert os.getcwd() == str(spaced.resolve())


def test_cd_defaults_to_home_directory_and_expands_tilde_subpath(tmp_path, monkeypatch):
    fake_home = tmp_path / "fake_home"
    docs = fake_home / "docs"
    docs.mkdir(parents=True)
    monkeypatch.chdir(tmp_path)

    def fake_expanduser(path: str) -> str:
        if path == "~":
            return str(fake_home)
        if path.startswith("~/"):
            return str(fake_home / path[2:])
        return path

    monkeypatch.setattr(os.path, "expanduser", fake_expanduser)

    code_home, msg_home = builtin.Cd().execute([])
    assert code_home == 0
    assert str(fake_home.resolve()) in msg_home

    code_sub, msg_sub = builtin.Cd().execute(["~/docs"])
    assert code_sub == 0
    assert str(docs.resolve()) in msg_sub


def test_cd_missing_directory_returns_error(tmp_path):
    missing = tmp_path / "does_not_exist"
    code, msg = builtin.Cd().execute([str(missing)])
    assert code == 1
    assert "not found" in msg


def test_cd_into_regular_file_returns_invalid_path_syntax_error(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    regular_file = tmp_path / "notes.txt"
    regular_file.write_text("hello", encoding="utf-8")

    code, msg = builtin.Cd().execute([str(regular_file)])
    assert code == 1
    assert "Invalid path syntax" in msg


def test_cd_permission_denied_returns_error(monkeypatch):
    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "chdir", raise_perm)
    code, msg = builtin.Cd().execute(["/restricted"])
    assert code == 1
    assert "Permission denied" in msg


def test_cd_invalid_syntax_os_error_returns_error(monkeypatch):
    def raise_os(_):
        err = OSError("bad path")
        err.strerror = "Invalid argument"
        raise err

    monkeypatch.setattr(os, "chdir", raise_os)
    code, msg = builtin.Cd().execute(["bad\x00path"])
    assert code == 1
    assert "Invalid path syntax" in msg
