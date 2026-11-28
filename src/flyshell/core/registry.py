# src/flyshell/core/registry.py

from flyshell import constants as c
from flyshell import BaseCmd, accounts, builtin, native


class Cmds(BaseCmd):
    name = "cmds"
    description = "List all available commands and their functions"
    min_args = 0
    options = None
    aliases = ["help"]

    def execute(self, args: list[str]) -> tuple[int, str]:
        lines = ["\nAvailable Commands:"]
        seen_cmds = set()
        for cmd in COMMAND_REGISTRY.values():
            if cmd in seen_cmds:
                continue
            seen_cmds.add(cmd)
            cmd_label = (
                f"{cmd.name} (alias: {', '.join(cmd.aliases)})"
                if cmd.aliases
                else cmd.name
            )
            if not cmd.options:
                lines.append(
                    f"{cmd_label}: {cmd.description} (Requires {cmd.min_args} parameter(s))"
                )
            else:
                lines.append(
                    f"{cmd_label}: {cmd.description} (Requires {cmd.min_args} parameter(s)) [args: {cmd.options}]"
                )

        lines.append(f"\nTotal available commands: {len(seen_cmds)}")
        lines.append(
            "Use '-h' or '--help' after any command to reveal its specific help list."
        )
        lines.append(
            "Flyshell also supports ;, && and || command chaining. Give it a go!\n"
        )
        return (0, "\n".join(lines))


INSTALLED_COMMANDS: list[BaseCmd] = [
    native.Cat(),
    builtin.Cd(),
    Cmds(),
    builtin.Clear(),
    native.Copy(),
    native.Dir(),
    builtin.Echo(),
    builtin.Fs(),
    builtin.History(),
    builtin.Kill(),
    accounts.Lock(),
    native.MkDir(),
    native.Move(),
    builtin.OpenFile(),
    builtin.Pkg(),
    builtin.Reboot(),
    native.Rename(),
    native.Rm(),
    native.RmDir(),
    builtin.Sleep(),
    builtin.SysExe(),
    native.Touch(),
]

COMMAND_REGISTRY: dict[str, BaseCmd] = {}
for cmd_obj in INSTALLED_COMMANDS:
    COMMAND_REGISTRY[cmd_obj.name] = cmd_obj
    for alias_name in cmd_obj.aliases:
        COMMAND_REGISTRY[alias_name] = cmd_obj

c.RESERVED_NAMES = set(COMMAND_REGISTRY.keys())
