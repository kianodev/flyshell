# tests/startup/checks/test_preflight.py

from flyshell import startup


def test_run_preflight_stops_when_modules_fail(monkeypatch, capsys):
    monkeypatch.setattr(startup.checks, "check_modules", lambda: False)

    assert startup.run_preflight() is False
    assert (
        "Flyshell cannot launch until the above module errors are resolved."
        in capsys.readouterr().err
    )


def test_run_preflight_stops_when_registry_fails(monkeypatch, capsys):
    monkeypatch.setattr(startup.checks, "check_modules", lambda: True)
    monkeypatch.setattr(startup.checks, "check_registry", lambda: False)

    assert startup.run_preflight() is False
    assert (
        "Flyshell cannot launch until command registry errors are resolved."
        in capsys.readouterr().err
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
        in capsys.readouterr().err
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
