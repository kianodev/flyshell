# tests/native/legacy/write/test_lgc_rm.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

from pathlib import Path
import os
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_rm_removes_regular_file(tmp_path):
    target = tmp_path / "del.txt"
    target.write_text("bye", encoding="utf-8")

    assert legacy.lgc_rm(target) == (0, "")
    assert not target.exists()


def test_lgc_rm_returns_is_dir_for_directory_without_recursive(tmp_path):
    target_dir = tmp_path / "dir"
    target_dir.mkdir()
    assert legacy.lgc_rm(target_dir, recursive=False) == (-3, "")


def test_lgc_rm_removes_directory_tree_with_recursive(tmp_path):
    target_dir = tmp_path / "dir"
    target_dir.mkdir()
    (target_dir / "a.txt").write_text("1", encoding="utf-8")

    assert legacy.lgc_rm(target_dir, recursive=True) == (0, "")
    assert not target_dir.exists()


def test_lgc_rm_removes_dangling_symlink_via_os_remove(tmp_path, monkeypatch):
    removed = []
    dangling = tmp_path / "dangling_link"
    monkeypatch.setattr(Path, "exists", lambda self: False)
    monkeypatch.setattr(Path, "is_symlink", lambda self: self == dangling)
    monkeypatch.setattr(os, "remove", lambda p: removed.append(p))

    assert legacy.lgc_rm(dangling, recursive=False) == (0, "")
    assert removed == [dangling]


def test_lgc_rm_returns_not_found_when_missing(tmp_path):
    assert legacy.lgc_rm(tmp_path / "missing.txt") == (-1, "")


def test_lgc_rm_returns_permission_and_io_errors(tmp_path, monkeypatch):
    target = tmp_path / "locked.txt"
    target.write_text("x", encoding="utf-8")

    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "remove", raise_perm)
    assert legacy.lgc_rm(target) == (-2, "")

    def raise_io(_):
        raise OSError("i/o error")

    monkeypatch.setattr(os, "remove", raise_io)
    assert legacy.lgc_rm(target) == (-13, "")
