# src/flyshell/parsing/flags.py

from dataclasses import dataclass

RESERVED_CMD_FLAGS: frozenset[str] = frozenset({"h", "help"})
RESERVED_PLUGIN_FLAGS: frozenset[str] = frozenset({"h", "help", "d", "docs"})


@dataclass(frozen=True)
class FlagSpec:
    name: str
    short: str | None = None


class FlagParser:
    def __init__(self, command_name: str, *, is_plugin: bool = False) -> None:
        self.command_name = command_name
        self.is_plugin = is_plugin
        self._reserved: frozenset[str] = (
            RESERVED_PLUGIN_FLAGS if is_plugin else RESERVED_CMD_FLAGS
        )
        self._flags: dict[str, FlagSpec] = {}
        self._short_map: dict[str, str] = {}
