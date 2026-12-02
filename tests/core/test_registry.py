# tests/core/test_registry.py

from flyshell import core, get_ctx, startup


def test_cmds_lists_unique_installed_commands_and_aliases():
    code, msg = core.Cmds().execute([])
    assert code == 0
    assert "Available Commands:" in msg
    assert "cmds (alias: help):" in msg
    assert "dir (alias: ls):" in msg
    assert f"Total available commands: {len(core.INSTALLED_COMMANDS)}" in msg


def test_command_registry_registers_names_aliases_and_reserved_names():
    assert startup.check_registry() is True
    reserved = get_ctx().reserved_names
    for cmd in core.INSTALLED_COMMANDS:
        assert core.COMMAND_REGISTRY[cmd.name] is cmd
        assert cmd.name in reserved
        for alias in cmd.aliases:
            assert core.COMMAND_REGISTRY[alias] is cmd
            assert alias in reserved
