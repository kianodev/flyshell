# tests/builtin/system/test_cd.py

from flyshell import builtin

import os


def test_cd_switches_to_target_directory(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    sub = tmp_path / "workspace"
    sub.mkdir()

    assert builtin.Cd().execute([str(sub)]) == 0
    assert str(sub.resolve()) in capsys.readouterr().out
    assert os.getcwd() == str(sub.resolve())


def test_cd_joins_multi_word_directory_names_with_spaces(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    spaced = tmp_path / "my project folder"
    spaced.mkdir()

    assert builtin.Cd().execute(["my", "project", "folder"]) == 0
    assert str(spaced.resolve()) in capsys.readouterr().out
    assert os.getcwd() == str(spaced.resolve())


def test_cd_defaults_to_home_directory_and_expands_tilde_subpath(
    tmp_path, monkeypatch, capsys
):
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

    assert builtin.Cd().execute([]) == 0
    assert str(fake_home.resolve()) in capsys.readouterr().out

    assert builtin.Cd().execute(["~/docs"]) == 0
    assert str(docs.resolve()) in capsys.readouterr().out


def test_cd_missing_directory_returns_error(tmp_path, capsys):
    missing = tmp_path / "does_not_exist"
    assert builtin.Cd().execute([str(missing)]) == 1
    assert "not found" in capsys.readouterr().err


def test_cd_into_regular_file_returns_invalid_path_syntax_error(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    regular_file = tmp_path / "notes.txt"
    regular_file.write_text("hello", encoding="utf-8")

    assert builtin.Cd().execute([str(regular_file)]) == 1
    assert "Invalid path syntax" in capsys.readouterr().err


def test_cd_permission_denied_returns_error(monkeypatch, capsys):
    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "chdir", raise_perm)
    assert builtin.Cd().execute(["/restricted"]) == 1
    assert "Permission denied" in capsys.readouterr().err


def test_cd_invalid_syntax_os_error_returns_error(monkeypatch, capsys):
    def raise_os(_):
        err = OSError("bad path")
        err.strerror = "Invalid argument"
        raise err

    monkeypatch.setattr(os, "chdir", raise_os)
    assert builtin.Cd().execute(["bad\x00path"]) == 1
    assert "Invalid path syntax" in capsys.readouterr().err
