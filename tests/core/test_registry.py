# tests/core/test_registry.py

from flyshell import core, get_ctx, startup


def test_cmds_lists_unique_installed_commands_and_aliases(capsys):
    cmd = core.Cmds()
    assert cmd.execute([]) == 0
    out = capsys.readouterr().out
    assert "cmds (alias: help):" in out
    assert "dir (alias: ls):" in out
    assert "Available Commands:" not in out

    assert cmd.header([]) == "\nAvailable Commands:"
    footer = cmd.footer([])
    assert footer is not None
    assert f"Total available commands: {len(core.INSTALLED_COMMANDS)}" in footer


def test_command_registry_registers_names_aliases_and_reserved_names():
    assert startup.check_registry() is True
    reserved = get_ctx().reserved_names
    for cmd in core.INSTALLED_COMMANDS:
        assert core.COMMAND_REGISTRY[cmd.name] is cmd
        assert cmd.name in reserved
        for alias in cmd.aliases:
            assert core.COMMAND_REGISTRY[alias] is cmd
            assert alias in reserved
