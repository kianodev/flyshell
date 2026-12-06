# tests/startup/checks/test_checks_opt.py

from flyshell import constants as c
from flyshell import core, get_ctx, native, startup

import importlib.metadata
import types


def test_check_metadata_matching_version(monkeypatch, capsys):
    monkeypatch.setattr(c, "VERSION", "1.6.8")
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "1.6.8")

    startup.check_metadata()
    assert "✅ Package Metadata - Flyshell v1.6.8 verified" in capsys.readouterr().out


def test_check_metadata_version_mismatch(monkeypatch, capsys):
    monkeypatch.setattr(c, "VERSION", "1.6.8")
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "1.6.7")

    startup.check_metadata()
    assert "⚠️ Package Metadata - Version mismatch" in capsys.readouterr().out


def test_check_metadata_not_installed(monkeypatch, capsys):
    def _not_found(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", _not_found)

    startup.check_metadata()
    assert "Distribution metadata not found" in capsys.readouterr().out


def test_check_storage_healthy(tmp_path, monkeypatch, capsys):
    app_dir = tmp_path / "Flyshell"
    db_file = app_dir / "flyshell.db"
    ctx = get_ctx()
    monkeypatch.setattr(ctx, "app_dir", app_dir)
    monkeypatch.setattr(ctx, "file_path", db_file)
    monkeypatch.setattr(ctx, "initialised_dbs", set())

    assert startup.check_storage() is True
    out = capsys.readouterr().out
    assert "Storage directory writable" in out
    assert "Database healthy" in out
    assert db_file.exists()


def test_check_storage_corrupt_database_returns_false(tmp_path, monkeypatch, capsys):
    app_dir = tmp_path / "Flyshell"
    app_dir.mkdir()
    db_file = app_dir / "flyshell.db"
    db_file.write_bytes(b"not a valid sqlite database")

    ctx = get_ctx()
    monkeypatch.setattr(ctx, "app_dir", app_dir)
    monkeypatch.setattr(ctx, "file_path", db_file)
    monkeypatch.setattr(ctx, "initialised_dbs", set())

    assert startup.check_storage() is False
    out = capsys.readouterr().out
    assert "CRITICAL BOOT ERROR" in out


def test_check_storage_unwritable_dir_returns_false(tmp_path, monkeypatch, capsys):
    app_dir = tmp_path / "Flyshell"
    monkeypatch.setattr(get_ctx(), "app_dir", app_dir)
    monkeypatch.setattr(startup.checks.os, "access", lambda path, mode: False)

    assert startup.check_storage() is False
    out = capsys.readouterr().out
    assert "CRITICAL BOOT ERROR" in out
    assert "not writable" in out


def test_check_optional_features_all_available(tmp_path, monkeypatch, capsys):
    if startup.checks.tomllib is None:
        fake_tomllib = types.SimpleNamespace(
            loads=lambda _: {
                "project": {"optional-dependencies": {"dev": ["pytest>=8.0", "ruff"]}}
            }
        )
        monkeypatch.setattr(startup.checks, "tomllib", fake_tomllib)
    for artifact in ("setup.py", "README.md", "LICENSE"):
        (tmp_path / artifact).write_text("", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text(
        '[project.optional-dependencies]\ndev = ["pytest>=8.0", "ruff"]\n',
        encoding="utf-8",
    )

    tests_dir = tmp_path / "tests" / "startup"
    tests_dir.mkdir(parents=True)
    (tests_dir / "test_sample.py").write_text("", encoding="utf-8")

    c_src_dir = tmp_path / "c_src"
    c_src_dir.mkdir()
    (c_src_dir / "diskops.c").write_text("", encoding="utf-8")

    class _FakeDist:
        version = "1.0.0"

    monkeypatch.setattr(get_ctx(), "project_root", tmp_path)
    monkeypatch.setattr("importlib.util.find_spec", lambda name: object())
    monkeypatch.setattr(importlib.metadata, "distribution", lambda name: _FakeDist())
    monkeypatch.setattr(core, "check_readline", lambda: True)
    monkeypatch.setattr(native, "has_native_support", lambda: True)

    startup.check_optional_features()
    out = capsys.readouterr().out
    assert "✅ tests.startup.test_sample - Test found" in out
    assert "Your tests can be run using Pytest." in out
    assert "✅ pytest (v1.0.0) - Dev dependency installed" in out
    assert "✅ ruff (v1.0.0) - Dev dependency installed" in out
    assert "✅ c_src.diskops - C source found (.c)" in out
    assert "✅ pyproject.toml - Packaging artifact found" in out
    assert "✅ setup.py - Packaging artifact found" in out
    assert "Terminal Readline - Available" in out
    assert "C Extensions Available" in out


def test_check_optional_features_all_unavailable(tmp_path, monkeypatch, capsys):
    if startup.checks.tomllib is None:
        fake_tomllib = types.SimpleNamespace(
            loads=lambda _: {"dependency-groups": {"dev": ["missing-dev-tool>=0.1"]}}
        )
        monkeypatch.setattr(startup.checks, "tomllib", fake_tomllib)
    (tmp_path / "pyproject.toml").write_text(
        '[dependency-groups]\ndev = ["missing-dev-tool>=0.1"]\n',
        encoding="utf-8",
    )
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    def _missing_dist(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(get_ctx(), "project_root", tmp_path)
    monkeypatch.setattr("importlib.util.find_spec", lambda name: None)
    monkeypatch.setattr(importlib.metadata, "distribution", _missing_dist)
    monkeypatch.setattr(core, "check_readline", lambda: False)
    monkeypatch.setattr(native, "has_native_support", lambda: False)

    startup.check_optional_features()
    out = capsys.readouterr().out
    assert "Pytest is not installed" in out
    assert "⚠️ missing-dev-tool - Dev dependency not installed" in out
    assert "⚠️ c_src - C source directory not found" in out
    assert "⚠️ setup.py - Packaging artifact missing" in out
    assert "Terminal Readline - Unavailable" in out
    assert "C Extensions Unavailable" in out
