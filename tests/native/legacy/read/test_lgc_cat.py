# tests/native/legacy/read/test_lgc_cat.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native.legacy import diskops as legacy

import pytest


@pytest.fixture(autouse=True)
def force_legacy_backend(monkeypatch):
    monkeypatch.setattr(bridge, "has_native_support", lambda: False)


def test_lgc_cat_reads_file_content(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("line 1\nline 2\n", encoding="utf-8")
    assert legacy.lgc_cat(file_path) == (0, "line 1\nline 2\n")


def test_lgc_cat_command_formats_line_numbers_and_limit(tmp_path, capsys):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("line 1\nline 2\nline 3\nline 4\n", encoding="utf-8")
    code = native.Cat().execute(["-n", "-l", "2", str(file_path)])
    assert code == 0
    out = capsys.readouterr().out
    assert "   1 | line 1" in out
    assert "   2 | line 2" in out
    assert "line 3" not in out


def test_lgc_cat_returns_not_found_when_missing(tmp_path):
    assert legacy.lgc_cat(tmp_path / "missing.txt") == (-1, "")


def test_lgc_cat_returns_is_dir_when_target_is_directory(tmp_path):
    assert legacy.lgc_cat(tmp_path) == (-3, "")


def test_lgc_cat_returns_empty_error_on_zero_byte_file(tmp_path):
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")
    assert legacy.lgc_cat(empty_file) == (-8, "")


def test_lgc_cat_returns_permission_error(tmp_path, monkeypatch):
    file_path = tmp_path / "secret.txt"
    file_path.write_text("secret", encoding="utf-8")

    def raise_perm(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr("builtins.open", raise_perm)
    assert legacy.lgc_cat(file_path) == (-2, "")


def test_lgc_cat_returns_io_error_on_os_failure(tmp_path, monkeypatch):
    file_path = tmp_path / "broken.txt"
    file_path.write_text("data", encoding="utf-8")

    def raise_io(*args, **kwargs):
        raise OSError("disk read failed")

    monkeypatch.setattr("builtins.open", raise_io)
    assert legacy.lgc_cat(file_path) == (-13, "")


def test_lgc_cat_replaces_invalid_utf8_bytes(tmp_path):
    file_path = tmp_path / "binary.bin"
    file_path.write_bytes(b"ok\xff\xfeend")
    code, content = legacy.lgc_cat(file_path)
    assert code == 0
    assert "\ufffd" in content
