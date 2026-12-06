# tests/native/legacy/write/test_lgc_mv.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import shutil
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_mv_moves_file_to_new_destination(tmp_path):
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("data", encoding="utf-8")

    assert legacy.lgc_mv(src, dst) == (0, "")
    assert not src.exists()
    assert dst.read_text(encoding="utf-8") == "data"


def test_lgc_mv_overwrites_existing_file_when_force_true(tmp_path):
    src = tmp_path / "new.txt"
    dst = tmp_path / "existing.txt"
    src.write_text("new", encoding="utf-8")
    dst.write_text("old", encoding="utf-8")

    assert legacy.lgc_mv(src, dst, force=True) == (0, "")
    assert not src.exists()
    assert dst.read_text(encoding="utf-8") == "new"


def test_lgc_mv_replaces_existing_directory_when_force_true(tmp_path):
    src_dir = tmp_path / "src_dir"
    dst_dir = tmp_path / "dst_dir"
    src_dir.mkdir()
    dst_dir.mkdir()
    (src_dir / "f.txt").write_text("inside", encoding="utf-8")
    (dst_dir / "stale.txt").write_text("stale", encoding="utf-8")

    assert legacy.lgc_mv(src_dir, dst_dir, force=True) == (0, "")
    assert not src_dir.exists()
    assert (dst_dir / "f.txt").read_text(encoding="utf-8") == "inside"
    assert not (dst_dir / "stale.txt").exists()


def test_lgc_mv_returns_not_found_when_source_missing(tmp_path):
    assert legacy.lgc_mv(tmp_path / "ghost.txt", tmp_path / "out.txt") == (-1, "")


def test_lgc_mv_returns_same_file_when_src_equals_dst(tmp_path):
    target = tmp_path / "same.txt"
    target.write_text("x", encoding="utf-8")
    assert legacy.lgc_mv(target, target) == (-7, "")


def test_lgc_mv_returns_exists_when_dst_exists_without_force(tmp_path):
    src = tmp_path / "src.txt"
    dst = tmp_path / "dst.txt"
    src.write_text("a", encoding="utf-8")
    dst.write_text("b", encoding="utf-8")
    assert legacy.lgc_mv(src, dst, force=False) == (-5, "")


def test_lgc_mv_returns_permission_and_io_errors(tmp_path, monkeypatch):
    src = tmp_path / "src.txt"
    src.write_text("a", encoding="utf-8")

    def raise_perm(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(shutil, "move", raise_perm)
    assert legacy.lgc_mv(src, tmp_path / "dst1.txt") == (-2, "")

    def raise_os(*args, **kwargs):
        raise OSError("move failed")

    monkeypatch.setattr(shutil, "move", raise_os)
    assert legacy.lgc_mv(src, tmp_path / "dst2.txt") == (-13, "")
