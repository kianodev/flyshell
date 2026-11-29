# tests/native/test_diskops_read.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge

# --- cat ---


def test_native_cat_reads_raw_content(tmp_path):
    file_path = tmp_path / "native_cat.txt"
    file_path.write_text("alpha\nbeta\ngamma\ndelta\n", encoding="utf-8", newline="\n")
    code, raw_content = bridge._native.cat(str(file_path))
    assert code == 0
    assert raw_content == "alpha\nbeta\ngamma\ndelta\n"


def test_native_cat_formats_line_numbers_and_limit(tmp_path):
    file_path = tmp_path / "native_cat.txt"
    file_path.write_text("alpha\nbeta\ngamma\ndelta\n", encoding="utf-8")
    exit_code, msg = native.Cat().execute(["-n", "-l", "2", str(file_path)])
    assert exit_code == 0
    assert "1 | alpha" in msg
    assert "2 | beta" in msg
    assert "gamma" not in msg


def test_native_cat_missing_file_returns_error(tmp_path):
    exit_code, msg = native.Cat().execute([str(tmp_path / "missing.txt")])
    assert exit_code == 1
    assert "File or path not found" in msg


def test_native_cat_empty_file_returns_err_empty(tmp_path):
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")
    code, _ = bridge._native.cat(str(empty_file))
    assert code == -8


def test_native_cat_empty_file_handler_message(tmp_path):
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")
    exit_code, msg = native.Cat().execute([str(empty_file)])
    assert exit_code == 1
    assert "Target file is empty" in msg


# --- dir ---


def test_native_dir_returns_raw_entries(tmp_path):
    (tmp_path / "folder_a").mkdir()
    (tmp_path / "file_b.txt").write_text("hello", encoding="utf-8")
    code, items = bridge._native.dir(str(tmp_path))
    assert code == 0
    assert ("folder_a", True) in items
    assert ("file_b.txt", False) in items


def test_native_dir_formats_directory_listing(tmp_path):
    (tmp_path / "folder_a").mkdir()
    (tmp_path / "file_b.txt").write_text("hello", encoding="utf-8")
    exit_code, msg = native.Dir().execute([str(tmp_path)])
    assert exit_code == 0
    assert "[DIR] folder_a/" in msg
    assert "[FILE] file_b.txt" in msg
    assert "Total items in directory: 2" in msg


def test_native_dir_missing_path_returns_error(tmp_path):
    exit_code, msg = native.Dir().execute([str(tmp_path / "does_not_exist")])
    assert exit_code == 1
    assert "File or path not found" in msg


def test_native_dir_file_path_returns_not_a_directory(tmp_path):
    file_b = tmp_path / "file_b.txt"
    file_b.write_text("hello", encoding="utf-8")
    exit_code, msg = native.Dir().execute([str(file_b)])
    assert exit_code == 1
    assert "Target is not a directory" in msg


# --- mkdir ---


def test_native_mkdir_creates_directory(tmp_path):
    target = tmp_path / "native_folder"
    code, _ = bridge._native.mkdir(str(target), False)
    assert code == 0
    assert target.is_dir()


def test_native_mkdir_existing_directory_returns_error(tmp_path):
    target = tmp_path / "native_folder"
    target.mkdir()
    exit_code, msg = native.MkDir().execute([str(target)])
    assert exit_code == 1
    assert "Item already exists" in msg


def test_native_mkdir_missing_parent_without_flag_fails(tmp_path):
    nested = tmp_path / "parent_dir" / "child_dir" / "leaf_dir"
    exit_code, msg = native.MkDir().execute([str(nested)])
    assert exit_code == 1
    assert "Parent directory does not exist" in msg


def test_native_mkdir_creates_parents_with_short_flag(tmp_path):
    nested = tmp_path / "parent_dir" / "child_dir" / "leaf_dir"
    exit_code, msg = native.MkDir().execute(["-p", str(nested)])
    assert exit_code == 0
    assert "Created directory" in msg
    assert nested.is_dir()


def test_native_mkdir_parents_flag_is_idempotent(tmp_path):
    nested = tmp_path / "parent_dir" / "child_dir"
    nested.mkdir(parents=True)
    exit_code, _ = native.MkDir().execute(["--parents", str(nested)])
    assert exit_code == 0


def test_native_mkdir_file_as_parent_returns_err_not_dir(tmp_path):
    regular_file = tmp_path / "blocker.txt"
    regular_file.write_text("file", encoding="utf-8")
    code, _ = bridge._native.mkdir(str(regular_file / "sub"), True)
    assert code == -4


def test_native_mkdir_missing_name_argument_returns_error():
    exit_code, msg = native.MkDir().execute(["-p"])
    assert exit_code == 1
    assert "Directory name not specified" in msg


# --- touch ---


def test_native_touch_creates_new_file(tmp_path):
    target = tmp_path / "native_touch.txt"
    code, _ = bridge._native.touch(str(target))
    assert code == 0
    assert target.exists()


def test_native_touch_updates_existing_file(tmp_path):
    target = tmp_path / "native_touch.txt"
    target.write_text("existing", encoding="utf-8")
    exit_code, msg = native.Touch().execute([str(target)])
    assert exit_code == 0
    assert "touched successfully" in msg


def test_native_touch_missing_parent_returns_err_not_found(tmp_path):
    missing_parent = tmp_path / "no_such_dir" / "file.txt"
    code, _ = bridge._native.touch(str(missing_parent))
    assert code == -1


def test_native_touch_directory_returns_error(tmp_path):
    exit_code, msg = native.Touch().execute([str(tmp_path)])
    assert exit_code == 1
    assert "Target is a directory, not a file" in msg


# --- unicode ---


def test_native_unicode_mkdir_and_dir(tmp_path):
    unicode_dir = tmp_path / "dir_日本語"
    assert bridge._native.mkdir(str(unicode_dir), False)[0] == 0
    assert unicode_dir.is_dir()
    code, items = bridge._native.dir(str(tmp_path))
    assert code == 0
    assert ("dir_日本語", True) in items


def test_native_unicode_touch_and_cat(tmp_path):
    unicode_file = tmp_path / "café_🚀.txt"
    assert bridge._native.touch(str(unicode_file))[0] == 0
    unicode_file.write_text("héllo 🌍\n", encoding="utf-8", newline="\n")
    code, content = bridge._native.cat(str(unicode_file))
    assert code == 0
    assert content == "héllo 🌍\n"
