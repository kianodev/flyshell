# tests/startup/checks/test_checks_core.py

from flyshell import constants as c
from flyshell import BaseCmd, ParentCmd, get_ctx, startup
from flyshell.core import registry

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
    captured = capsys.readouterr()
    assert "One or more internal modules failed to load." in captured.err
    assert "✅ flyshell.core - Module loaded" in captured.out
    assert "❌ flyshell.broken - IMPORT FAILED" in captured.err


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
    captured = capsys.readouterr()
    assert "Command registry validation failed." in captured.err
    assert "✅ alpha - Command verified" in captured.out
    assert "Alias collision on 'alpha'" in captured.err
    assert "does not implement execute()" in captured.err
    assert "has no registered subcommands" in captured.err


def test_check_environment_supported(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(c, "SUPPORTED_PYTHON", (3, 10))

    assert startup.check_environment() is True
    assert "compatible with Flyshell" in capsys.readouterr().out


def test_check_environment_unsupported_os(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "FreeBSD")

    assert startup.check_environment() is False
    assert "FreeBSD" in capsys.readouterr().err


def test_check_environment_unsupported_python_version(monkeypatch, capsys):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(c, "SUPPORTED_PYTHON", (99, 0))

    assert startup.check_environment() is False
    assert "Python version is too old" in capsys.readouterr().err
