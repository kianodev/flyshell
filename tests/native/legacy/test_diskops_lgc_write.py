# tests/native/legacy/test_diskops_lgc_write.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

from pathlib import Path
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


# --- lgc_mv ---


def test_legacy_mv_file_force_overwrite_and_errors(tmp_path):
    src_file = tmp_path / "lgc_move_src.txt"
    src_file.write_text("data", encoding="utf-8")
    dst_file = tmp_path / "lgc_move_dst.txt"
    assert native.Move().execute([str(src_file), str(dst_file)])[0] == 0
    assert not src_file.exists()
    assert dst_file.read_text(encoding="utf-8") == "data"
    replacement = tmp_path / "rep.txt"
    replacement.write_text("new", encoding="utf-8")
    assert legacy.lgc_mv(replacement, dst_file, force=False)[0] == -5
    assert legacy.lgc_mv(replacement, dst_file, force=True)[0] == 0
    assert dst_file.read_text(encoding="utf-8") == "new"
    src_dir = tmp_path / "src_dir"
    dst_dir = tmp_path / "dst_dir"
    src_dir.mkdir()
    dst_dir.mkdir()
    (src_dir / "f.txt").write_text("inside", encoding="utf-8")
    assert legacy.lgc_mv(src_dir, dst_dir, force=True)[0] == 0
    assert (dst_dir / "f.txt").read_text(encoding="utf-8") == "inside"
    assert legacy.lgc_mv(tmp_path / "ghost.txt", tmp_path / "out.txt")[0] == -1
    assert legacy.lgc_mv(dst_dir, dst_dir)[0] == -7


# --- lgc_cp ---


def test_legacy_cp_file_directory_and_errors(tmp_path):
    src_file = tmp_path / "lgc_src.txt"
    src_file.write_text("payload", encoding="utf-8")
    dst_file = tmp_path / "lgc_dst.txt"
    assert native.Copy().execute([str(src_file), str(dst_file)])[0] == 0
    assert dst_file.read_text(encoding="utf-8") == "payload"
    assert legacy.lgc_cp(src_file, dst_file, force=False)[0] == -5
    assert legacy.lgc_cp(src_file, src_file, force=True)[0] == -7
    assert legacy.lgc_cp(tmp_path / "missing.txt", dst_file)[0] == -1
    src_dir = tmp_path / "lgc_tree"
    src_dir.mkdir()
    (src_dir / "item.txt").write_text("inner", encoding="utf-8")
    dst_dir = tmp_path / "lgc_tree_copy"
    assert native.Copy().execute([str(src_dir), str(dst_dir)])[0] == 0
    assert (dst_dir / "item.txt").read_text(encoding="utf-8") == "inner"


# --- lgc_rm ---


def test_legacy_rm_file_directory_and_symlink(tmp_path):
    target_file = tmp_path / "lgc_del.txt"
    target_file.write_text("bye", encoding="utf-8")
    assert native.Rm().execute(["-f", str(target_file)])[0] == 0
    assert not target_file.exists()
    assert legacy.lgc_rm(tmp_path / "missing.txt")[0] == -1
    target_dir = tmp_path / "lgc_dir"
    target_dir.mkdir()
    (target_dir / "a.txt").write_text("1", encoding="utf-8")
    assert legacy.lgc_rm(target_dir, recursive=False)[0] == -3
    assert native.Rm().execute(["-f", "-r", str(target_dir)])[0] == 0
    assert not target_dir.exists()


# --- lgc_rmdir ---


def test_legacy_rmdir_empty_non_empty_and_errors(tmp_path):
    non_empty = tmp_path / "legacy_full"
    (non_empty / "child").mkdir(parents=True)
    (non_empty / "child" / "file.txt").write_text("abc", encoding="utf-8")
    exit_code, msg = native.RmDir().execute([str(non_empty)])
    assert exit_code == 1
    assert "not empty" in msg
    assert native.RmDir().execute(["-f", str(non_empty)])[0] == 0
    assert not non_empty.exists()
    regular_file = tmp_path / "file.txt"
    regular_file.write_text("x", encoding="utf-8")
    assert legacy.lgc_rmdir(regular_file, force=False)[0] == -4
    assert legacy.lgc_rmdir(tmp_path / "missing_dir", force=False)[0] == -1


# --- lgc_rename ---


def test_legacy_rename_file_and_errors(tmp_path, monkeypatch):
    src = tmp_path / "legacy_old.txt"
    src.write_text("hello", encoding="utf-8")
    dst = tmp_path / "legacy_new.txt"
    assert native.Rename().execute([str(src), "legacy_new.txt"])[0] == 0
    assert not src.exists()
    assert dst.exists()
    assert legacy.lgc_rename(tmp_path / "missing.txt", tmp_path / "dst.txt")[0] == -1
    assert legacy.lgc_rename(dst, dst)[0] == -7
    other = tmp_path / "other.txt"
    other.write_text("x", encoding="utf-8")
    assert legacy.lgc_rename(dst, other)[0] == -5

    def raise_exdev(self, target):
        err = OSError("cross-device link")
        err.errno = 18
        raise err

    monkeypatch.setattr(Path, "rename", raise_exdev)
    assert legacy.lgc_rename(dst, tmp_path / "cross.txt")[0] == -10
