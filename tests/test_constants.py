# tests/test_constants.py

from flyshell import constants as c

from pathlib import Path


def test_resolve_app_dir_windows(monkeypatch):
    monkeypatch.setattr(c, "HOST_OS", "Windows")
    monkeypatch.setenv("APPDATA", "/fake/appdata")
    assert c._resolve_app_dir() == Path("/fake/appdata") / "Flyshell"


def test_resolve_app_dir_darwin(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "HOST_OS", "Darwin")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    assert (
        c._resolve_app_dir()
        == tmp_path / "Library" / "Application Support" / "Flyshell"
    )


def test_resolve_app_dir_linux_xdg(monkeypatch):
    monkeypatch.setattr(c, "HOST_OS", "Linux")
    monkeypatch.setenv("XDG_DATA_HOME", "/fake/xdg")
    assert c._resolve_app_dir() == Path("/fake/xdg") / "Flyshell"
