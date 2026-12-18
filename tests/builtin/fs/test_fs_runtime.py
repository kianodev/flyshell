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


def test_fs_status_defaults_when_unauthenticated_and_no_db_file(
    monkeypatch, tmp_path, capsys
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(get_ctx(), "uptime", lambda: 0)
    monkeypatch.setattr(get_ctx(), "session_cmd_count", 0)

    assert builtin.Fs().execute(["status"]) == 0
    out = capsys.readouterr().out
    assert "User: 'Unknown'" in out
    assert "Session Uptime: 0h 0m 0s" in out
    assert "Commands (Session): 0" in out
    assert "Commands (Lifetime): 0" in out
    assert f"Working Directory: '{os.getcwd()}'" in out
    assert f"Python Environment: v{sys.version.split()[0]}" in out


def test_fs_status_displays_authenticated_user_uptime_and_counts(monkeypatch, capsys):
    data.set_auth("kiano", "hash", "salt")
    data.append_history("fs status", "2026-01-01T00:00:00Z")
    data.append_history("dir", "2026-01-01T00:01:00Z")
    monkeypatch.setattr(get_ctx(), "uptime", lambda: 3665)
    monkeypatch.setattr(get_ctx(), "session_cmd_count", 7)

    assert builtin.Fs().execute(["status"]) == 0
    out = capsys.readouterr().out
    assert "User: 'kiano'" in out
    assert "Session Uptime: 1h 1m 5s" in out
    assert "Commands (Session): 7" in out
    assert "Commands (Lifetime): 2" in out
    assert f"Flyshell Version {c.VERSION} (Build {c.BUILD})" in out
