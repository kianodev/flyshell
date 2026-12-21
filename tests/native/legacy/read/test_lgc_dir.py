# tests/native/legacy/read/test_lgc_dir.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import os
import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_dir_lists_directories_and_files(tmp_path):
    (tmp_path / "alpha_dir").mkdir()
    (tmp_path / "beta.txt").write_text("content", encoding="utf-8")
    code, items = legacy.lgc_dir(tmp_path)
    assert code == 0
    assert set(items) == {("alpha_dir", True), ("beta.txt", False)}


def test_lgc_dir_command_formats_output(tmp_path, capsys):
    (tmp_path / "alpha_dir").mkdir()
    (tmp_path / "beta.txt").write_text("content", encoding="utf-8")
    code = native.Dir().execute([str(tmp_path)])
    assert code == 0
    out = capsys.readouterr().out
    assert "[DIR] alpha_dir/" in out
    assert "[FILE] beta.txt" in out
    assert "Total items in directory: 2" in out


def test_lgc_dir_returns_not_found_when_missing(tmp_path):
    assert legacy.lgc_dir(tmp_path / "missing_dir") == (-1, [])


def test_lgc_dir_returns_not_dir_when_target_is_file(tmp_path):
    file_path = tmp_path / "beta.txt"
    file_path.write_text("content", encoding="utf-8")
    assert legacy.lgc_dir(file_path) == (-4, [])


def test_lgc_dir_returns_permission_error(tmp_path, monkeypatch):
    def raise_perm(_):
        raise PermissionError("denied")

    monkeypatch.setattr(os, "scandir", raise_perm)
    assert legacy.lgc_dir(tmp_path) == (-2, [])


def test_lgc_dir_handles_per_entry_os_error_as_non_directory(tmp_path, monkeypatch):
    class BrokenEntry:
        name = "dangling_link"

        def is_dir(self):
            raise OSError("broken link")

    class FakeScandir:
        def __enter__(self):
            return iter([BrokenEntry()])

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(os, "scandir", lambda _: FakeScandir())
    assert legacy.lgc_dir(tmp_path) == (0, [("dangling_link", False)])


def test_lgc_dir_maps_enotdir_errno_and_generic_io_error(tmp_path, monkeypatch):
    def raise_enotdir(_):
        err = OSError("not a dir")
        err.errno = 20
        raise err

    monkeypatch.setattr(os, "scandir", raise_enotdir)
    assert legacy.lgc_dir(tmp_path) == (-4, [])

    def raise_eio(_):
        err = OSError("i/o error")
        err.errno = 5
        raise err

    monkeypatch.setattr(os, "scandir", raise_eio)
    assert legacy.lgc_dir(tmp_path) == (-13, [])
