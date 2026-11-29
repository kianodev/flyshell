# tests/native/legacy/test_diskops_lgc_read.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import os
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


# --- lgc_cat ---


def test_legacy_cat_reads_formats_and_errors(tmp_path, monkeypatch):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("line 1\nline 2\nline 3\nline 4\n", encoding="utf-8")
    code, msg = native.Cat().execute([str(file_path)])
    assert code == 0
    assert "line 1" in msg and "line 4" in msg
    code_num, msg_num = native.Cat().execute(["-n", "-l", "2", str(file_path)])
    assert code_num == 0
    assert "   1 | line 1" in msg_num
    assert "   2 | line 2" in msg_num
    assert "line 3" not in msg_num
    assert native.Cat().execute([str(tmp_path / "missing.txt")])[0] == 1
    assert legacy.lgc_cat(tmp_path)[0] == -3  # ERR_IS_DIR
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")
    assert native.Cat().execute([str(empty_file)])[0] == 1

    def raise_perm(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr("builtins.open", raise_perm)
    assert legacy.lgc_cat(file_path)[0] == -2  # ERR_PERMISSION


# --- lgc_dir ---


def test_legacy_dir_lists_entries_and_errors(tmp_path, monkeypatch):
    (tmp_path / "alpha_dir").mkdir()
    beta = tmp_path / "beta.txt"
    beta.write_text("content", encoding="utf-8")
    code, msg = native.Dir().execute([str(tmp_path)])
    assert code == 0
    assert "[DIR] alpha_dir/" in msg
    assert "[FILE] beta.txt" in msg
    assert "Total items in directory: 2" in msg
    assert native.Dir().execute([str(tmp_path / "missing_dir")])[0] == 1
    assert native.Dir().execute([str(beta)])[0] == 1

    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "scandir", raise_perm)
    assert legacy.lgc_dir(tmp_path)[0] == -2  # ERR_PERMISSION


# --- lgc_mkdir ---


def test_legacy_mkdir_creates_parents_and_errors(tmp_path, monkeypatch):
    target = tmp_path / "legacy_folder"
    assert native.MkDir().execute([str(target)])[0] == 0
    assert target.is_dir()
    assert native.MkDir().execute([str(target)])[0] == 1
    nested = tmp_path / "parent_dir" / "child_dir"
    assert native.MkDir().execute([str(nested)])[0] == 1
    assert native.MkDir().execute(["-p", str(nested)])[0] == 0
    assert nested.is_dir()
    regular_file = tmp_path / "blocker.txt"
    regular_file.write_text("file", encoding="utf-8")
    assert legacy.lgc_mkdir(regular_file / "sub", parents=True)[0] == -4
    assert legacy.lgc_mkdir(regular_file / "sub", parents=False)[0] == -4

    def raise_enospc(_):
        err = OSError("no space")
        err.errno = 28
        raise err

    monkeypatch.setattr(os, "mkdir", raise_enospc)
    assert legacy.lgc_mkdir(tmp_path / "diskfull", parents=False)[0] == -12


# --- lgc_touch ---


def test_legacy_touch_creates_updates_and_errors(tmp_path):
    target = tmp_path / "test.txt"
    assert native.Touch().execute([str(target)])[0] == 0
    assert target.exists()

    target.write_text("existing", encoding="utf-8")
    assert native.Touch().execute([str(target)])[0] == 0

    missing_parent = tmp_path / "nonexistent_dir" / "test.txt"
    assert native.Touch().execute([str(missing_parent)])[0] == 1

    assert legacy.lgc_touch(tmp_path)[0] == -3
    assert native.Touch().execute([str(tmp_path)])[0] == 1
