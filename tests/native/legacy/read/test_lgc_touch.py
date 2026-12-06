# tests/native/legacy/read/test_lgc_touch.py

from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

from pathlib import Path
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_touch_creates_new_empty_file(tmp_path):
    target = tmp_path / "test.txt"
    assert legacy.lgc_touch(target) == (0, "")
    assert target.exists()


def test_lgc_touch_preserves_existing_file_content(tmp_path):
    target = tmp_path / "existing.txt"
    target.write_text("existing", encoding="utf-8")
    assert legacy.lgc_touch(target) == (0, "")
    assert target.read_text(encoding="utf-8") == "existing"


def test_lgc_touch_returns_not_found_when_parent_missing(tmp_path):
    missing_parent = tmp_path / "nonexistent_dir" / "test.txt"
    assert legacy.lgc_touch(missing_parent) == (-1, "")


def test_lgc_touch_returns_is_dir_when_target_is_directory(tmp_path):
    assert legacy.lgc_touch(tmp_path) == (-3, "")


def test_lgc_touch_returns_permission_error(tmp_path, monkeypatch):
    def raise_perm(self, exist_ok=True):
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "touch", raise_perm)
    assert legacy.lgc_touch(tmp_path / "denied.txt") == (-2, "")


def test_lgc_touch_returns_no_space_and_io_errors(tmp_path, monkeypatch):
    def raise_enospc(self, exist_ok=True):
        err = OSError("no space")
        err.errno = 28
        raise err

    monkeypatch.setattr(Path, "touch", raise_enospc)
    assert legacy.lgc_touch(tmp_path / "full.txt") == (-12, "")

    def raise_eio(self, exist_ok=True):
        err = OSError("i/o error")
        err.errno = 5
        raise err

    monkeypatch.setattr(Path, "touch", raise_eio)
    assert legacy.lgc_touch(tmp_path / "io.txt") == (-13, "")
