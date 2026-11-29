# tests/startup/test_boot.py

from flyshell import constants as c
from flyshell import accounts, core, pkgm, startup


def test_launch_boots_core_on_successful_login(tmp_path, monkeypatch):
    target_app_dir = tmp_path / "nested" / "Flyshell"
    monkeypatch.setattr(c, "APP_DIR", target_app_dir)

    events = []
    monkeypatch.setattr(pkgm, "scan_plugins", lambda: events.append("scan"))
    monkeypatch.setattr(pkgm, "check_plugin_api_keys", lambda: events.append("keys"))
    monkeypatch.setattr(
        pkgm, "check_all_plugin_dependencies", lambda: events.append("deps")
    )
    monkeypatch.setattr(accounts, "login_flow", lambda: True)
    monkeypatch.setattr(core, "boot", lambda: events.append("boot"))

    startup.launch()
    assert target_app_dir.is_dir()
    assert events == ["scan", "keys", "deps", "boot"]


def test_launch_shuts_down_on_failed_login(monkeypatch, capsys):
    events = []
    monkeypatch.setattr(pkgm, "scan_plugins", lambda: events.append("scan"))
    monkeypatch.setattr(pkgm, "check_plugin_api_keys", lambda: events.append("keys"))
    monkeypatch.setattr(
        pkgm, "check_all_plugin_dependencies", lambda: events.append("deps")
    )
    monkeypatch.setattr(accounts, "login_flow", lambda: False)
    monkeypatch.setattr(core, "boot", lambda: events.append("boot"))

    startup.launch()
    assert "boot" not in events
    assert "Shutting down..." in capsys.readouterr().out


def test_shutdown_unloads_plugins(monkeypatch):
    called = []
    monkeypatch.setattr(pkgm, "unload_plugins", lambda: called.append(True))

    startup.shutdown()
    assert called == [True]
