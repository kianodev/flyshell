# tests/native/write/test_rename.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native import diskops_guard as guard


def test_rename_file_and_directory(tmp_path, capsys):
    src = tmp_path / "old_name.txt"
    src.write_text("payload", encoding="utf-8")
    exit_code = native.Rename().execute([str(src), "new_name.txt"])
    assert exit_code == 0
    assert "Renamed 'old_name.txt' -> 'new_name.txt'" in capsys.readouterr().out
    assert not src.exists()
    assert (tmp_path / "new_name.txt").read_text(encoding="utf-8") == "payload"
    src_dir = tmp_path / "old_dir"
    src_dir.mkdir()
    exit_code2 = native.Rename().execute([str(src_dir), "new_dir"])
    assert exit_code2 == 0
    assert not src_dir.exists()
    assert (tmp_path / "new_dir").is_dir()


def test_rename_validation_guard_and_conflict_errors(tmp_path, monkeypatch, capsys):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("1", encoding="utf-8")
    b.write_text("2", encoding="utf-8")
    for bad_name in (".", "..", "../escape.txt", "sub\\file.txt"):
        code = native.Rename().execute([str(a), bad_name])
        assert code == 1
        assert "Invalid file name" in capsys.readouterr().err
    code_miss = native.Rename().execute([str(tmp_path / "ghost.txt"), "other.txt"])
    assert code_miss == 1
    assert "not found" in capsys.readouterr().err
    code_exists = native.Rename().execute([str(a), "b.txt"])
    assert code_exists == 1
    assert "already exists in this folder" in capsys.readouterr().err
    assert bridge._native.rename(str(a), str(b))[0] == -5
    monkeypatch.setattr(
        guard,
        "validate_flyshell_target",
        lambda path, raw, label="Target": (1, "Blocked Flyshell target"),
    )
    code_guard = native.Rename().execute([str(a), "renamed.txt"])
    assert code_guard == 1
    assert "Blocked Flyshell target" in capsys.readouterr().err
