# tests/native/legacy/write/test_lgc_rename.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

from pathlib import Path
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_rename_renames_file_in_place(tmp_path):
    src = tmp_path / "old.txt"
    dst = tmp_path / "new.txt"
    src.write_text("hello", encoding="utf-8")

    assert legacy.lgc_rename(src, dst) == (0, "")
    assert not src.exists()
    assert dst.read_text(encoding="utf-8") == "hello"


def test_lgc_rename_returns_not_found_when_source_missing(tmp_path):
    assert legacy.lgc_rename(tmp_path / "missing.txt", tmp_path / "dst.txt") == (-1, "")


def test_lgc_rename_returns_same_file_when_src_equals_dst(tmp_path):
    src = tmp_path / "same.txt"
    src.write_text("x", encoding="utf-8")
    assert legacy.lgc_rename(src, src) == (-7, "")


def test_lgc_rename_returns_exists_when_target_already_exists(tmp_path):
    src = tmp_path / "a.txt"
    dst = tmp_path / "b.txt"
    src.write_text("a", encoding="utf-8")
    dst.write_text("b", encoding="utf-8")
    assert legacy.lgc_rename(src, dst) == (-5, "")


def test_lgc_rename_returns_cross_device_error_on_exdev(tmp_path, monkeypatch):
    src = tmp_path / "a.txt"
    src.write_text("a", encoding="utf-8")

    def raise_exdev(self, target):
        err = OSError("cross-device link")
        err.errno = 18
        raise err

    monkeypatch.setattr(Path, "rename", raise_exdev)
    assert legacy.lgc_rename(src, tmp_path / "cross.txt") == (-10, "")


def test_lgc_rename_returns_permission_and_generic_io_errors(tmp_path, monkeypatch):
    src = tmp_path / "a.txt"
    src.write_text("a", encoding="utf-8")

    def raise_perm(self, target):
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "rename", raise_perm)
    assert legacy.lgc_rename(src, tmp_path / "b.txt") == (-2, "")

    def raise_io(self, target):
        raise OSError("rename failed")

    monkeypatch.setattr(Path, "rename", raise_io)
    assert legacy.lgc_rename(src, tmp_path / "c.txt") == (-13, "")
