# tests/startup/test_checks.py

from flyshell import constants as c
from flyshell import BaseCmd, ParentCmd, core, get_ctx, native, startup
from flyshell.core import registry

import importlib.metadata
import pkgutil
import types


def test_check_modules_all_loaded(monkeypatch, capsys):
    fake_pkg = types.ModuleType("flyshell")
    fake_pkg.__path__ = ["/fake/flyshell"]

    monkeypatch.setattr(startup.checks, "flyshell", fake_pkg)
    monkeypatch.setattr(
        pkgutil,
        "walk_packages",
        lambda path, prefix="", onerror=None: [
            pkgutil.ModuleInfo(None, "flyshell.core", True),
            pkgutil.ModuleInfo(None, "flyshell.core.registry", False),
            pkgutil.ModuleInfo(None, "flyshell.bin._native_diskops", False),
        ],
    )
    imported = []
    monkeypatch.setattr(
        startup.checks.importlib,
        "import_module",
        lambda name: imported.append(name),
    )

    assert startup.check_modules() is True
    assert imported == ["flyshell.core", "flyshell.core.registry"]
    out = capsys.readouterr().out
    assert "✅ flyshell.core - Module loaded" in out
    assert "✅ flyshell.core.registry - Module loaded" in out
    assert "flyshell.bin._native_diskops" not in out
    assert "IMPORT FAILED" not in out


def test_check_modules_import_failure_returns_false(monkeypatch, capsys):
    fake_pkg = types.ModuleType("flyshell")
    fake_pkg.__path__ = ["/fake/flyshell"]

    monkeypatch.setattr(startup.checks, "flyshell", fake_pkg)
    monkeypatch.setattr(
        pkgutil,
        "walk_packages",
        lambda path, prefix="", onerror=None: [
            pkgutil.ModuleInfo(None, "flyshell.core", True),
            pkgutil.ModuleInfo(None, "flyshell.broken", False),
        ],
    )

    def _fake_import(name):
        if name == "flyshell.broken":
            raise ImportError("cannot import name 'missing'")

    monkeypatch.setattr(startup.checks.importlib, "import_module", _fake_import)

    assert startup.check_modules() is False
    out = capsys.readouterr().out
    assert "CRITICAL BOOT ERROR" in out
    assert "✅ flyshell.core - Module loaded" in out
    assert "❌ flyshell.broken - IMPORT FAILED" in out


def test_check_registry_valid(capsys):
    assert startup.check_registry() is True
    out = capsys.readouterr().out
    assert "✅ cmds - Command verified" in out
    assert "❌" not in out


def test_check_registry_detects_collision_and_invalid_cmd(monkeypatch, capsys):
    class GoodCmd(BaseCmd):
        name = "alpha"

        def execute(self, args):
            return (0, "")

    class CollidingCmd(BaseCmd):
        name = "beta"
        aliases = ["alpha"]

        def execute(self, args):
            return (0, "")

    class UnimplementedCmd(BaseCmd):
        name = "broken"

    class EmptyParent(ParentCmd):
        name = "empty_family"

    reg, collisions = registry.build_command_registry(
        [GoodCmd(), CollidingCmd(), UnimplementedCmd(), EmptyParent()]
    )
    monkeypatch.setattr(registry, "COMMAND_REGISTRY", reg)
    monkeypatch.setattr(registry, "REGISTRY_COLLISIONS", collisions)

    assert startup.check_registry() is False
    out = capsys.readouterr().out
    assert "CRITICAL BOOT ERROR" in out
    assert "✅ alpha - Command verified" in out
    assert "Alias collision on 'alpha'" in out
    assert "does not implement execute()" in out
    assert "has no registered subcommands" in out


def test_check_environment_supported(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(c, "SUPPORTED_PYTHON", (3, 10))

    assert startup.check_environment() is True
    assert "compatible with Flyshell" in capsys.readouterr().out


def test_check_environment_unsupported_os(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "FreeBSD")

    assert startup.check_environment() is False
    out = capsys.readouterr().out
    assert "CRITICAL ERROR" in out
    assert "FreeBSD" in out


def test_check_environment_unsupported_python_version(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(c, "SUPPORTED_PYTHON", (99, 0))

    assert startup.check_environment() is False
    assert "Python version is too old" in capsys.readouterr().out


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


def test_run_preflight_stops_when_modules_fail(monkeypatch, capsys):
    monkeypatch.setattr(startup.checks, "check_modules", lambda: False)

    assert startup.run_preflight() is False
    assert (
        "Flyshell cannot launch until the above module errors are resolved."
        in capsys.readouterr().out
    )


def test_run_preflight_stops_when_registry_fails(monkeypatch, capsys):
    monkeypatch.setattr(startup.checks, "check_modules", lambda: True)
    monkeypatch.setattr(startup.checks, "check_registry", lambda: False)

    assert startup.run_preflight() is False
    assert (
        "Flyshell cannot launch until command registry errors are resolved."
        in capsys.readouterr().out
    )


def test_run_preflight_stops_when_environment_unsupported(monkeypatch):
    monkeypatch.setattr(startup.checks, "check_modules", lambda: True)
    monkeypatch.setattr(startup.checks, "check_registry", lambda: True)
    monkeypatch.setattr(startup.checks, "check_environment", lambda: False)

    assert startup.run_preflight() is False


def test_run_preflight_stops_when_storage_fails(monkeypatch, capsys):
    monkeypatch.setattr(startup.checks, "check_modules", lambda: True)
    monkeypatch.setattr(startup.checks, "check_registry", lambda: True)
    monkeypatch.setattr(startup.checks, "check_environment", lambda: True)
    monkeypatch.setattr(startup.checks, "check_metadata", lambda: None)
    monkeypatch.setattr(startup.checks, "check_storage", lambda: False)

    assert startup.run_preflight() is False
    assert (
        "Flyshell cannot launch until application storage issues are resolved."
        in capsys.readouterr().out
    )


def test_run_preflight_succeeds(monkeypatch):
    called = []
    monkeypatch.setattr(startup.checks, "check_modules", lambda: True)
    monkeypatch.setattr(startup.checks, "check_registry", lambda: True)
    monkeypatch.setattr(startup.checks, "check_environment", lambda: True)
    monkeypatch.setattr(
        startup.checks, "check_metadata", lambda: called.append("metadata")
    )
    monkeypatch.setattr(startup.checks, "check_storage", lambda: True)
    monkeypatch.setattr(
        startup.checks, "check_optional_features", lambda: called.append("optional")
    )

    assert startup.run_preflight() is True
    assert called == ["metadata", "optional"]
