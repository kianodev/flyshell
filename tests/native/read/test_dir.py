# tests/native/read/test_dir.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_dir_returns_raw_and_formatted_entries(tmp_path, capsys):
    (tmp_path / "folder_a").mkdir()
    (tmp_path / "file_b.txt").write_text("hello", encoding="utf-8")
    code, items = bridge._native.dir(str(tmp_path))
    assert code == 0
    assert ("folder_a", True) in items
    assert ("file_b.txt", False) in items
    exit_code = native.Dir().execute([str(tmp_path)])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "[DIR] folder_a/" in out
    assert "[FILE] file_b.txt" in out
    assert "Total items in directory: 2" in out


def test_dir_defaults_to_cwd_when_no_args(tmp_path, monkeypatch, capsys):
    (tmp_path / "cwd_item.txt").write_text("x", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    exit_code = native.Dir().execute([])
    assert exit_code == 0
    assert "[FILE] cwd_item.txt" in capsys.readouterr().out


def test_dir_missing_and_file_target_errors(tmp_path, capsys):
    exit_code = native.Dir().execute([str(tmp_path / "does_not_exist")])
    assert exit_code == 1
    assert "File or path not found" in capsys.readouterr().err
    file_b = tmp_path / "file_b.txt"
    file_b.write_text("hello", encoding="utf-8")
    exit_code2 = native.Dir().execute([str(file_b)])
    assert exit_code2 == 1
    assert "Target is not a directory" in capsys.readouterr().err


def test_dir_unicode_entries(tmp_path):
    (tmp_path / "dir_日本語").mkdir()
    code, items = bridge._native.dir(str(tmp_path))
    assert code == 0
    assert ("dir_日本語", True) in items
