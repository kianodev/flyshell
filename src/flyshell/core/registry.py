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
    builtin.Db(),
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


def build_command_registry(
    commands: list[BaseCmd],
) -> tuple[dict[str, BaseCmd], list[str]]:
    registry: dict[str, BaseCmd] = {}
    collisions: list[str] = []
    for cmd_obj in commands:
        primary = cmd_obj.name.strip().lower() if isinstance(cmd_obj.name, str) else ""
        if not primary:
            collisions.append(
                f"Command '{cmd_obj.__class__.__name__}' has an empty or invalid name."
            )
            continue
        if primary in registry and registry[primary] is not cmd_obj:
            existing = registry[primary].__class__.__name__
            collisions.append(
                f"Name collision on '{primary}': '{cmd_obj.__class__.__name__}' conflicts with '{existing}'."
            )
        else:
            registry[primary] = cmd_obj
        for alias_name in cmd_obj.aliases or []:
            alias = alias_name.strip().lower()
            if not alias:
                continue
            if alias in registry and registry[alias] is not cmd_obj:
                existing = registry[alias].__class__.__name__
                collisions.append(
                    f"Alias collision on '{alias}': '{cmd_obj.__class__.__name__}' conflicts with '{existing}'."
                )
            else:
                registry[alias] = cmd_obj
    return registry, collisions


COMMAND_REGISTRY, REGISTRY_COLLISIONS = build_command_registry(INSTALLED_COMMANDS)

c.RESERVED_NAMES = set(COMMAND_REGISTRY.keys())
