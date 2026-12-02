# tests/builtin/test_fs.py

from flyshell import constants as c
from flyshell import builtin, data, get_ctx, misc


def test_fs_dispatches_version():
    code, msg = builtin.Fs().execute(["version"])
    assert code == 0
    assert "Flyshell Version" in msg


def test_fs_dispatches_licence():
    code, msg = builtin.Fs().execute(["licence"])
    assert code == 0
    assert "MIT Licence" in msg


def test_fs_dispatches_license_alias():
    code, msg = builtin.Fs().execute(["license"])
    assert code == 0
    assert "MIT Licence" in msg


def test_fs_unknown_subcommand():
    code, msg = builtin.Fs().execute(["unknown_cmd"])
    assert code == 1
    assert "Unknown subcommand" in msg


def test_fs_info_displays_system_details():
    code, msg = builtin.Fs().execute(["info"])
    assert code == 0
    assert "Flyshell System Information:" in msg
    assert c.VERSION in msg
    assert get_ctx().host_os in msg


def test_fs_season_inactive_and_active(monkeypatch):
    monkeypatch.setattr(misc, "get_season", lambda return_icons=False: "")
    code, msg = builtin.Fs().execute(["season"])
    assert code == 0
    assert "No seasonal modes are active at present." in msg

    def fake_season(return_icons=False):
        return "🎃👻" if return_icons else "Halloween"

    monkeypatch.setattr(misc, "get_season", fake_season)
    code, msg = builtin.Fs().execute(["season"])
    assert code == 0
    assert "Current seasonal mode: Halloween 🎃👻" in msg


def test_fs_status_displays_runtime_metrics(monkeypatch):
    data.set_auth("kiano", "hash", "salt")
    data.append_history("fs status", "2026-01-01T00:00:00Z")
    monkeypatch.setattr(get_ctx(), "session_cmd_count", 7)

    code, msg = builtin.Fs().execute(["status"])
    assert code == 0
    assert "User: 'kiano'" in msg
    assert "Commands (Session): 7" in msg
    assert "Commands (Lifetime): 1" in msg
    assert f"Flyshell Version {c.VERSION}" in msg
