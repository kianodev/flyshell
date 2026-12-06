# tests/builtin/fs/test_fs_core.py

from flyshell import constants as c
from flyshell import builtin, get_ctx


def test_fs_dispatches_help_on_empty_args_and_help_flags(capsys):
    for args in ([], ["-h"], ["--help"]):
        code, msg = builtin.Fs().execute(args)
        assert code == 0
        assert msg == ""
        out = capsys.readouterr().out
        assert "Command Family: fs" in out
        assert "info - Display Flyshell system information" in out
        assert "licence (alias: license)" in out
        assert "status - Return Flyshell status and runtime details" in out


def test_fs_subcommand_help_delegates_with_prefix(capsys):
    code, msg = builtin.Fs().execute(["status", "--help"])
    assert code == 0
    assert msg == ""
    out = capsys.readouterr().out
    assert "Command: fs status" in out
    assert "Parent: Part of the 'fs' family of commands" in out


def test_fs_unknown_subcommand():
    code, msg = builtin.Fs().execute(["unknown_cmd"])
    assert code == 1
    assert "Unknown subcommand 'unknown_cmd'" in msg


def test_fs_info_displays_system_details(monkeypatch):
    monkeypatch.setitem(get_ctx().plugins, "demo", object())
    code, msg = builtin.Fs().execute(["info"])
    assert code == 0
    assert "Flyshell System Information:" in msg
    assert f"System Version: {c.VERSION}" in msg
    assert f"System Build: {c.BUILD}" in msg
    assert f"Host Operating System: '{get_ctx().host_os}'" in msg
    assert "Installed Plugin Count: 1" in msg


def test_fs_dispatches_licence_and_license_alias():
    for subcmd in ("licence", "license"):
        code, msg = builtin.Fs().execute([subcmd])
        assert code == 0
        assert "Flyshell Licensing Information:" in msg
        assert "MIT Licence" in msg
        assert "Copyright (c) 2026 kianodev" in msg


def test_fs_dispatches_version():
    code, msg = builtin.Fs().execute(["version"])
    assert code == 0
    assert f"You are on Flyshell Version {c.VERSION}" in msg
    assert f"Increment Identifier: {c.VERFULL}" in msg
    assert f"Build: {c.BUILD}" in msg
    assert f"Full Version Name: {c.VERFULL}-b{c.BUILD}" in msg
