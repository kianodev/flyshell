# tests/native/legacy/write/test_lgc_rmdir.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import os
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_rmdir_removes_empty_directory(tmp_path):
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()

    assert legacy.lgc_rmdir(empty_dir, force=False) == (0, "")
    assert not empty_dir.exists()


def test_lgc_rmdir_returns_not_empty_without_force(tmp_path):
    non_empty = tmp_path / "full"
    non_empty.mkdir()
    (non_empty / "file.txt").write_text("abc", encoding="utf-8")

    assert legacy.lgc_rmdir(non_empty, force=False) == (-6, "")
    assert non_empty.exists()


def test_lgc_rmdir_removes_non_empty_directory_with_force(tmp_path):
    non_empty = tmp_path / "full"
    (non_empty / "child").mkdir(parents=True)
    (non_empty / "child" / "file.txt").write_text("abc", encoding="utf-8")

    assert legacy.lgc_rmdir(non_empty, force=True) == (0, "")
    assert not non_empty.exists()


def test_lgc_rmdir_returns_not_found_when_missing(tmp_path):
    assert legacy.lgc_rmdir(tmp_path / "missing_dir") == (-1, "")


def test_lgc_rmdir_returns_not_dir_when_target_is_file(tmp_path):
    regular_file = tmp_path / "file.txt"
    regular_file.write_text("x", encoding="utf-8")
    assert legacy.lgc_rmdir(regular_file) == (-4, "")


@pytest.mark.parametrize("not_empty_errno", [39, 66, 145])
def test_lgc_rmdir_maps_platform_not_empty_errnos_to_minus_six(
    tmp_path, monkeypatch, not_empty_errno
):
    target = tmp_path / "race_dir"
    target.mkdir()

    def raise_enotempty(_):
        err = OSError("directory not empty")
        err.errno = not_empty_errno
        raise err

    monkeypatch.setattr(os, "rmdir", raise_enotempty)
    assert legacy.lgc_rmdir(target, force=False) == (-6, "")


def test_lgc_rmdir_returns_permission_and_generic_io_errors(tmp_path, monkeypatch):
    target = tmp_path / "perm_dir"
    target.mkdir()

    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "rmdir", raise_perm)
    assert legacy.lgc_rmdir(target) == (-2, "")

    def raise_io(_):
        err = OSError("i/o error")
        err.errno = 5
        raise err

    monkeypatch.setattr(os, "rmdir", raise_io)
    assert legacy.lgc_rmdir(target) == (-13, "")
