# tests/builtin/fs/test_fs_core.py

from flyshell import constants as c
from flyshell import builtin, get_ctx


def test_fs_dispatches_help_on_empty_args_and_help_flags(capsys):
    for args in ([], ["-h"], ["--help"]):
        assert builtin.Fs().execute(args) == 0
        out = capsys.readouterr().out
        assert "Command Family: fs" in out
        assert "info - Display Flyshell system information" in out
        assert "licence (alias: license)" in out
        assert "status - Return Flyshell status and runtime details" in out


def test_fs_subcommand_help_delegates_with_prefix(capsys):
    assert builtin.Fs().execute(["status", "--help"]) == 0
    out = capsys.readouterr().out
    assert "Command: fs status" in out
    assert "Parent: Part of the 'fs' family of commands" in out


def test_fs_unknown_subcommand(capsys):
    assert builtin.Fs().execute(["unknown_cmd"]) == 1
    out = capsys.readouterr().err
    assert "Unknown subcommand" in out


def test_fs_info_displays_system_details(monkeypatch, capsys):
    monkeypatch.setitem(get_ctx().plugins, "demo", object())
    assert builtin.Fs().execute(["info"]) == 0
    out = capsys.readouterr().out
    assert "Flyshell System Information:" in out
    assert f"System Version: {c.VERSION}" in out
    assert f"System Build: {c.BUILD}" in out
    assert f"Host Operating System: '{get_ctx().host_os}'" in out
    assert "Installed Plugin Count: 1" in out


def test_fs_dispatches_licence_and_license_alias(capsys):
    for subcmd in ("licence", "license"):
        assert builtin.Fs().execute([subcmd]) == 0
        out = capsys.readouterr().out
        assert "Flyshell Licensing Information:" in out
        assert "MIT Licence" in out
        assert "Copyright (c) 2026 kianodev" in out


def test_fs_dispatches_version(capsys):
    assert builtin.Fs().execute(["version"]) == 0
    out = capsys.readouterr().out
    assert f"You are on Flyshell Version {c.VERSION}" in out
    assert f"Increment Identifier: {c.VERFULL}" in out
    assert f"Build: {c.BUILD}" in out
    assert f"Full Version Name: {c.VERFULL}-b{c.BUILD}" in out
