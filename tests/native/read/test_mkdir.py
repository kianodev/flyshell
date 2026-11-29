# tests/native/read/test_mkdir.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_mkdir_creates_directory_and_unicode(tmp_path):
    target = tmp_path / "native_folder"
    code, _ = bridge._native.mkdir(str(target), False)
    assert code == 0
    assert target.is_dir()
    unicode_dir = tmp_path / "dir_日本語"
    exit_code, msg = native.MkDir().execute([str(unicode_dir)])
    assert exit_code == 0
    assert "Created directory" in msg
    assert unicode_dir.is_dir()


def test_mkdir_existing_directory_returns_error(tmp_path):
    target = tmp_path / "native_folder"
    target.mkdir()
    exit_code, msg = native.MkDir().execute([str(target)])
    assert exit_code == 1
    assert "Item already exists" in msg


def test_mkdir_parents_flag_behavior(tmp_path):
    nested = tmp_path / "parent_dir" / "child_dir" / "leaf_dir"
    exit_code, msg = native.MkDir().execute([str(nested)])
    assert exit_code == 1
    assert "Parent directory does not exist" in msg
    exit_code2, msg2 = native.MkDir().execute(["-p", str(nested)])
    assert exit_code2 == 0
    assert "Created directory" in msg2
    assert nested.is_dir()
    exit_code3, _ = native.MkDir().execute(["--parents", str(nested)])
    assert exit_code3 == 0


def test_mkdir_file_as_parent_and_missing_name_errors(tmp_path):
    regular_file = tmp_path / "blocker.txt"
    regular_file.write_text("file", encoding="utf-8")
    code, _ = bridge._native.mkdir(str(regular_file / "sub"), True)
    assert code == -4
    exit_code, msg = native.MkDir().execute(["-p"])
    assert exit_code == 1
    assert "Directory name not specified" in msg
