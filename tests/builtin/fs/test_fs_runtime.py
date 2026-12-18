# tests/builtin/fs/test_fs_runtime.py

from flyshell import constants as c
from flyshell import builtin, data, get_ctx, misc

import os
import sys
import pytest


def test_fs_season_inactive(monkeypatch, capsys):
    monkeypatch.setattr(misc, "get_season", lambda return_icons=False: "")
    assert builtin.Fs().execute(["season"]) == 0
    assert "No seasonal modes are active at present." in capsys.readouterr().out


@pytest.mark.parametrize(
    ("season_name", "icons"),
    [
        ("Halloween", "🎃👻"),
        ("Christmas", "🎄❄️"),
        ("Easter", "🐣🐰"),
    ],
)
def test_fs_season_active_modes(monkeypatch, capsys, season_name, icons):
    def fake_season(return_icons=False):
        return icons if return_icons else season_name

    monkeypatch.setattr(misc, "get_season", fake_season)
    assert builtin.Fs().execute(["season"]) == 0
    assert f"Current seasonal mode: {season_name} {icons}" in capsys.readouterr().out


def test_fs_status_defaults_when_unauthenticated_and_no_db_file(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(get_ctx(), "uptime", lambda: 0)
    monkeypatch.setattr(get_ctx(), "session_cmd_count", 0)

    code, msg = builtin.Fs().execute(["status"])
    assert code == 0
    assert "User: 'Unknown'" in msg
    assert "Session Uptime: 0h 0m 0s" in msg
    assert "Commands (Session): 0" in msg
    assert "Commands (Lifetime): 0" in msg
    assert f"Working Directory: '{os.getcwd()}'" in msg
    assert f"Python Environment: v{sys.version.split()[0]}" in msg


def test_fs_status_displays_authenticated_user_uptime_and_counts(monkeypatch):
    data.set_auth("kiano", "hash", "salt")
    data.append_history("fs status", "2026-01-01T00:00:00Z")
    data.append_history("dir", "2026-01-01T00:01:00Z")
    monkeypatch.setattr(get_ctx(), "uptime", lambda: 3665)
    monkeypatch.setattr(get_ctx(), "session_cmd_count", 7)

    code, msg = builtin.Fs().execute(["status"])
    assert code == 0
    assert "User: 'kiano'" in msg
    assert "Session Uptime: 1h 1m 5s" in msg
    assert "Commands (Session): 7" in msg
    assert "Commands (Lifetime): 2" in msg
    assert f"Flyshell Version {c.VERSION} (Build {c.BUILD})" in msg
