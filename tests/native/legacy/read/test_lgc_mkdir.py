# tests/native/legacy/read/test_lgc_mkdir.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import os
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_mkdir_creates_single_directory(tmp_path):
    target = tmp_path / "legacy_folder"
    assert legacy.lgc_mkdir(target, parents=False) == (0, "")
    assert target.is_dir()


def test_lgc_mkdir_returns_exists_without_parents(tmp_path):
    target = tmp_path / "existing"
    target.mkdir()
    assert legacy.lgc_mkdir(target, parents=False) == (-5, "")


def test_lgc_mkdir_succeeds_when_existing_with_parents(tmp_path):
    target = tmp_path / "existing"
    target.mkdir()
    assert legacy.lgc_mkdir(target, parents=True) == (0, "")


def test_lgc_mkdir_returns_not_found_when_parent_missing_without_parents(tmp_path):
    nested = tmp_path / "missing_parent" / "child"
    assert legacy.lgc_mkdir(nested, parents=False) == (-1, "")


def test_lgc_mkdir_creates_nested_directories_with_parents(tmp_path):
    nested = tmp_path / "parent_dir" / "child_dir"
    assert legacy.lgc_mkdir(nested, parents=True) == (0, "")
    assert nested.is_dir()


def test_lgc_mkdir_returns_not_dir_when_ancestor_is_file(tmp_path):
    regular_file = tmp_path / "blocker.txt"
    regular_file.write_text("file", encoding="utf-8")
    assert legacy.lgc_mkdir(regular_file / "sub", parents=False) == (-4, "")
    assert legacy.lgc_mkdir(regular_file / "sub", parents=True) == (-4, "")


def test_lgc_mkdir_returns_permission_error(tmp_path, monkeypatch):
    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "mkdir", raise_perm)
    assert legacy.lgc_mkdir(tmp_path / "denied", parents=False) == (-2, "")


def test_lgc_mkdir_returns_no_space_error_on_enospc(tmp_path, monkeypatch):
    def raise_enospc(_):
        err = OSError("no space")
        err.errno = 28
        raise err

    monkeypatch.setattr(os, "mkdir", raise_enospc)
    assert legacy.lgc_mkdir(tmp_path / "diskfull", parents=False) == (-12, "")


def test_lgc_mkdir_returns_io_error_on_other_os_error(tmp_path, monkeypatch):
    def raise_eio(_):
        err = OSError("i/o error")
        err.errno = 5
        raise err

    monkeypatch.setattr(os, "mkdir", raise_eio)
    assert legacy.lgc_mkdir(tmp_path / "iofail", parents=False) == (-13, "")
