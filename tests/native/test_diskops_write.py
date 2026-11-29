# tests/native/test_diskops_write.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge

# --- mv ---


def test_native_mv_file(tmp_path):
    src_file = tmp_path / "move_src.txt"
    src_file.write_text("relocate me", encoding="utf-8")
    dst_file = tmp_path / "move_dst.txt"
    exit_code, msg = native.Move().execute([str(src_file), str(dst_file)])
    assert exit_code == 0
    assert "Moved" in msg
    assert not src_file.exists()
    assert dst_file.read_text(encoding="utf-8") == "relocate me"


def test_native_mv_file_force_overwrites(tmp_path):
    dst_file = tmp_path / "move_dst.txt"
    dst_file.write_text("original", encoding="utf-8")
    replacement = tmp_path / "new_src.txt"
    replacement.write_text("overwritten", encoding="utf-8")
    exit_code, _ = native.Move().execute(["-f", str(replacement), str(dst_file)])
    assert exit_code == 0
    assert not replacement.exists()
    assert dst_file.read_text(encoding="utf-8") == "overwritten"


def test_native_mv_directory_into_parent(tmp_path):
    src_dir = tmp_path / "dir_to_move"
    src_dir.mkdir()
    (src_dir / "item.txt").write_text("inside", encoding="utf-8")
    target_parent = tmp_path / "dest_holder"
    target_parent.mkdir()
    exit_code, _ = native.Move().execute([str(src_dir), str(target_parent)])
    assert exit_code == 0
    assert not src_dir.exists()
    assert (target_parent / "dir_to_move" / "item.txt").read_text(
        encoding="utf-8"
    ) == "inside"


def test_native_mv_missing_source_returns_error(tmp_path):
    exit_code, msg = native.Move().execute(
        [str(tmp_path / "missing.txt"), str(tmp_path / "out.txt")]
    )
    assert exit_code == 1
    assert "not found" in msg


def test_native_mv_existing_destination_without_force_returns_err_exists(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("1", encoding="utf-8")
    b.write_text("2", encoding="utf-8")
    code, _ = bridge._native.mv(str(a), str(b), False)
    assert code == -5  # ERR_EXISTS


# --- cp ---


def test_native_cp_file(tmp_path):
    src_file = tmp_path / "src.txt"
    src_file.write_text("hello copy", encoding="utf-8")
    dst_file = tmp_path / "dst.txt"
    exit_code, msg = native.Copy().execute([str(src_file), str(dst_file)])
    assert exit_code == 0
    assert "Copied file" in msg
    assert dst_file.read_text(encoding="utf-8") == "hello copy"


def test_native_cp_file_force_overwrites(tmp_path):
    src_file = tmp_path / "src.txt"
    src_file.write_text("updated payload", encoding="utf-8")
    dst_file = tmp_path / "dst.txt"
    dst_file.write_text("old payload", encoding="utf-8")
    exit_code, _ = native.Copy().execute(["-f", str(src_file), str(dst_file)])
    assert exit_code == 0
    assert dst_file.read_text(encoding="utf-8") == "updated payload"


def test_native_cp_directory_recursive(tmp_path):
    src_dir = tmp_path / "tree_src"
    (src_dir / "nested").mkdir(parents=True)
    (src_dir / "nested" / "leaf.txt").write_text("leaf", encoding="utf-8")
    dst_dir = tmp_path / "tree_dst"
    exit_code, msg = native.Copy().execute([str(src_dir), str(dst_dir)])
    assert exit_code == 0
    assert "Copied directory" in msg
    assert (dst_dir / "nested" / "leaf.txt").read_text(encoding="utf-8") == "leaf"


def test_native_cp_missing_source_returns_error(tmp_path):
    exit_code, msg = native.Copy().execute(
        [str(tmp_path / "missing.txt"), str(tmp_path / "out.txt")]
    )
    assert exit_code == 1
    assert "not found" in msg


def test_native_cp_same_file_returns_err_same_file(tmp_path):
    f1 = tmp_path / "same.txt"
    f1.write_text("abc", encoding="utf-8")
    code, _ = bridge._native.cp(str(f1), str(f1), True)
    assert code == -7  # ERR_SAME_FILE


def test_native_cp_existing_destination_without_force_returns_err_exists(tmp_path):
    f1 = tmp_path / "same.txt"
    f2 = tmp_path / "other.txt"
    f1.write_text("abc", encoding="utf-8")
    f2.write_text("def", encoding="utf-8")
    code, _ = bridge._native.cp(str(f1), str(f2), False)
    assert code == -5  # ERR_EXISTS


# --- rm ---


def test_native_rm_file(tmp_path):
    target_file = tmp_path / "delete_me.txt"
    target_file.write_text("bye", encoding="utf-8")
    exit_code, msg = native.Rm().execute(["-f", str(target_file)])
    assert exit_code == 0
    assert "Deleted file" in msg
    assert not target_file.exists()


def test_native_rm_directory_without_recursive_fails(tmp_path):
    target_dir = tmp_path / "sub_tree"
    target_dir.mkdir()
    exit_code, msg = native.Rm().execute(["-f", str(target_dir)])
    assert exit_code == 1
    assert "is a directory" in msg
    assert target_dir.exists()


def test_native_rm_directory_recursive(tmp_path):
    target_dir = tmp_path / "sub_tree"
    (target_dir / "nested").mkdir(parents=True)
    (target_dir / "nested" / "file.txt").write_text("x", encoding="utf-8")
    exit_code, msg = native.Rm().execute(["-f", "-r", str(target_dir)])
    assert exit_code == 0
    assert "Deleted directory" in msg
    assert not target_dir.exists()


def test_native_rm_missing_target_returns_error(tmp_path):
    exit_code, msg = native.Rm().execute(["-f", str(tmp_path / "missing.txt")])
    assert exit_code == 1
    assert "not found" in msg


def test_native_rm_direct_dir_without_recursive_returns_err_is_dir(tmp_path):
    sub_dir = tmp_path / "dir_only"
    sub_dir.mkdir()
    code, _ = bridge._native.rm(str(sub_dir), False)
    assert code == -3  # ERR_IS_DIR


# --- rmdir ---


def test_native_rmdir_empty_directory(tmp_path):
    empty_dir = tmp_path / "empty_folder"
    empty_dir.mkdir()
    exit_code, msg = native.RmDir().execute([str(empty_dir)])
    assert exit_code == 0
    assert "Removed directory" in msg
    assert not empty_dir.exists()


def test_native_rmdir_non_empty_without_force_fails(tmp_path):
    non_empty = tmp_path / "full_folder"
    nested = non_empty / "sub_folder"
    nested.mkdir(parents=True)
    (nested / "item.txt").write_text("data", encoding="utf-8")
    exit_code, msg = native.RmDir().execute([str(non_empty)])
    assert exit_code == 1
    assert "not empty" in msg
    assert non_empty.exists()


def test_native_rmdir_non_empty_with_force(tmp_path):
    non_empty = tmp_path / "full_folder"
    nested = non_empty / "sub_folder"
    nested.mkdir(parents=True)
    (nested / "item.txt").write_text("data", encoding="utf-8")
    exit_code, _ = native.RmDir().execute(["-f", str(non_empty)])
    assert exit_code == 0
    assert not non_empty.exists()


def test_native_rmdir_regular_file_returns_err_not_dir(tmp_path):
    regular_file = tmp_path / "not_a_dir.txt"
    regular_file.write_text("hello", encoding="utf-8")
    code, _ = bridge._native.rmdir(str(regular_file), False)
    assert code == -4  # ERR_NOT_DIR


def test_native_rmdir_missing_directory_returns_error(tmp_path):
    exit_code, msg = native.RmDir().execute([str(tmp_path / "missing_folder")])
    assert exit_code == 1
    assert "not found" in msg


# --- rename ---


def test_native_rename_file(tmp_path):
    src = tmp_path / "old_name.txt"
    src.write_text("payload", encoding="utf-8")
    exit_code, msg = native.Rename().execute([str(src), "new_name.txt"])
    assert exit_code == 0
    assert "Renamed 'old_name.txt' -> 'new_name.txt'" in msg
    assert not src.exists()
    assert (tmp_path / "new_name.txt").read_text(encoding="utf-8") == "payload"


def test_native_rename_directory(tmp_path):
    src_dir = tmp_path / "old_dir"
    src_dir.mkdir()
    exit_code, _ = native.Rename().execute([str(src_dir), "new_dir"])
    assert exit_code == 0
    assert not src_dir.exists()
    assert (tmp_path / "new_dir").is_dir()


def test_native_rename_missing_source_returns_error(tmp_path):
    exit_code, msg = native.Rename().execute([str(tmp_path / "ghost.txt"), "other.txt"])
    assert exit_code == 1
    assert "not found" in msg


def test_native_rename_existing_target_returns_err_exists(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("1", encoding="utf-8")
    b.write_text("2", encoding="utf-8")
    code, _ = bridge._native.rename(str(a), str(b))
    assert code == -5  # ERR_EXISTS


def test_native_rename_rejects_path_traversal_name(tmp_path):
    a = tmp_path / "a.txt"
    a.write_text("1", encoding="utf-8")
    exit_code, msg = native.Rename().execute([str(a), "../escape.txt"])
    assert exit_code == 1
    assert "Invalid file name" in msg
