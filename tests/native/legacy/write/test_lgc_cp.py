# tests/native/legacy/write/test_lgc_cp.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import shutil
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_cp_copies_file_content(tmp_path):
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("payload", encoding="utf-8")

    assert legacy.lgc_cp(src, dst) == (0, "")
    assert dst.read_text(encoding="utf-8") == "payload"


def test_lgc_cp_copies_directory_tree_recursively(tmp_path):
    src_dir = tmp_path / "tree"
    (src_dir / "nested").mkdir(parents=True)
    (src_dir / "nested" / "item.txt").write_text("inner", encoding="utf-8")
    dst_dir = tmp_path / "tree_copy"

    assert legacy.lgc_cp(src_dir, dst_dir) == (0, "")
    assert (dst_dir / "nested" / "item.txt").read_text(encoding="utf-8") == "inner"


def test_lgc_cp_overwrites_existing_when_force_true(tmp_path):
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("new", encoding="utf-8")
    dst.write_text("old", encoding="utf-8")

    assert legacy.lgc_cp(src, dst, force=True) == (0, "")
    assert dst.read_text(encoding="utf-8") == "new"


def test_lgc_cp_returns_not_found_when_source_missing(tmp_path):
    assert legacy.lgc_cp(tmp_path / "missing.txt", tmp_path / "dst.txt") == (-1, "")


def test_lgc_cp_returns_same_file_when_src_equals_dst(tmp_path):
    src = tmp_path / "same.txt"
    src.write_text("x", encoding="utf-8")
    assert legacy.lgc_cp(src, src, force=True) == (-7, "")


def test_lgc_cp_returns_exists_when_dst_exists_without_force(tmp_path):
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("a", encoding="utf-8")
    dst.write_text("b", encoding="utf-8")
    assert legacy.lgc_cp(src, dst, force=False) == (-5, "")


def test_lgc_cp_returns_permission_error(tmp_path, monkeypatch):
    src = tmp_path / "src.txt"
    src.write_text("a", encoding="utf-8")

    def raise_perm(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(shutil, "copy2", raise_perm)
    assert legacy.lgc_cp(src, tmp_path / "dst.txt") == (-2, "")


def test_lgc_cp_returns_no_space_and_io_errors(tmp_path, monkeypatch):
    src = tmp_path / "src.txt"
    src.write_text("a", encoding="utf-8")

    def raise_enospc(*args, **kwargs):
        err = OSError("no space")
        err.errno = 28
        raise err

    monkeypatch.setattr(shutil, "copy2", raise_enospc)
    assert legacy.lgc_cp(src, tmp_path / "dst1.txt") == (-12, "")

    def raise_eio(*args, **kwargs):
        err = OSError("i/o error")
        err.errno = 5
        raise err

    monkeypatch.setattr(shutil, "copy2", raise_eio)
    assert legacy.lgc_cp(src, tmp_path / "dst2.txt") == (-13, "")
