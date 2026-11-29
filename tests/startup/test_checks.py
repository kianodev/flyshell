# tests/startup/test_checks.py

from flyshell import constants as c
from flyshell import core, native, startup


def test_check_components_all_present(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(c, "SRC_DIR", tmp_path)
    monkeypatch.setattr(c, "PACKAGE_ROOT", tmp_path)
    monkeypatch.setattr(c, "REQUIRED_COMPONENTS", ["core", "core/__init__.py"])
    (tmp_path / "core").mkdir()
    (tmp_path / "core" / "__init__.py").write_text("", encoding="utf-8")

    assert startup.check_components() is True
    out = capsys.readouterr().out
    assert "File found" in out
    assert "FILE NOT FOUND" not in out


def test_check_components_missing_file_returns_false(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(c, "SRC_DIR", tmp_path)
    monkeypatch.setattr(c, "PACKAGE_ROOT", tmp_path)
    monkeypatch.setattr(c, "REQUIRED_COMPONENTS", ["constants.py", "missing.py"])
    (tmp_path / "constants.py").write_text("", encoding="utf-8")

    assert startup.check_components() is False
    out = capsys.readouterr().out
    assert "CRITICAL BOOT ERROR" in out
    assert "FILE NOT FOUND" in out


def test_check_environment_supported(monkeypatch, capsys):
    monkeypatch.setattr(c, "HOST_OS", "Linux")
    monkeypatch.setattr(c, "SUPPORTED_PYTHON", (3, 10))

    assert startup.check_environment() is True
    assert "compatible with Flyshell" in capsys.readouterr().out


def test_check_environment_unsupported_os(monkeypatch, capsys):
    monkeypatch.setattr(c, "HOST_OS", "FreeBSD")

    assert startup.check_environment() is False
    out = capsys.readouterr().out
    assert "CRITICAL ERROR" in out
    assert "FreeBSD" in out


def test_check_environment_unsupported_python_version(monkeypatch, capsys):
    monkeypatch.setattr(c, "HOST_OS", "Linux")
    monkeypatch.setattr(c, "SUPPORTED_PYTHON", (99, 0))

    assert startup.check_environment() is False
    assert "Python version is too old" in capsys.readouterr().out


def test_check_optional_features_all_available(tmp_path, monkeypatch, capsys):
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_sample.py").write_text("", encoding="utf-8")

    monkeypatch.setattr(c, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr("importlib.util.find_spec", lambda name: object())
    monkeypatch.setattr(core, "check_readline", lambda: True)
    monkeypatch.setattr(native, "has_native_support", lambda: True)

    startup.check_optional_features()
    out = capsys.readouterr().out
    assert "test_sample.py - Test found" in out
    assert "Your tests can be run using Pytest." in out
    assert "Terminal Readline - Available" in out
    assert "C Extensions Available" in out


def test_check_optional_features_all_unavailable(tmp_path, monkeypatch, capsys):
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    monkeypatch.setattr(c, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr("importlib.util.find_spec", lambda name: None)
    monkeypatch.setattr(core, "check_readline", lambda: False)
    monkeypatch.setattr(native, "has_native_support", lambda: False)

    startup.check_optional_features()
    out = capsys.readouterr().out
    assert "Pytest is not installed" in out
    assert "Terminal Readline - Unavailable" in out
    assert "C Extensions Unavailable" in out


def test_run_preflight_stops_when_components_missing(monkeypatch, capsys):
    monkeypatch.setattr(startup.checks, "check_components", lambda: False)

    assert startup.run_preflight() is False
    assert (
        "Flyshell cannot launch until the above file paths are restored."
        in capsys.readouterr().out
    )


def test_run_preflight_stops_when_environment_unsupported(monkeypatch):
    monkeypatch.setattr(startup.checks, "check_components", lambda: True)
    monkeypatch.setattr(startup.checks, "check_environment", lambda: False)

    assert startup.run_preflight() is False


def test_run_preflight_succeeds(monkeypatch):
    called = []
    monkeypatch.setattr(startup.checks, "check_components", lambda: True)
    monkeypatch.setattr(startup.checks, "check_environment", lambda: True)
    monkeypatch.setattr(
        startup.checks, "check_optional_features", lambda: called.append(True)
    )

    assert startup.run_preflight() is True
    assert called == [True]
