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

    def add_flag(self, name: str, short: str | None = None) -> "FlagParser":
        clean_name = name.strip().lstrip("-").lower()
        if not clean_name:
            raise ValueError("Flag name cannot be empty")
        if clean_name in self._reserved:
            raise ValueError(f"Flag '--{clean_name}' is reserved and cannot be used")
        if clean_name in self._flags:
            raise ValueError(
                f"Flag '--{clean_name} is already registered for {self.command_name}"
            )
        clean_short: str | None = None
        if short is not None:
            clean_short = short.strip().lstrip("-").lower()
            if len(clean_short) != 1:
                raise ValueError(f"Short flag '-{short}' must be a single character")
            if not clean_short.isalpha():
                raise ValueError(
                    f"Short flag '-{short}' must be an alphabetic character"
                )
            if clean_name in self._reserved:
                raise ValueError(
                    f"Short flag '-{clean_short}' is reserved and cannot be used"
                )
            if clean_name in self._flags:
                raise ValueError(
                    f"Short flag '-{clean_short} is already registered for {self.command_name}"
                )
            self._short_map[clean_short] = clean_name
        self._flags[clean_name] = FlagSpec(name=clean_name, short=clean_short)
        return self

    def parse(self, raw_args: str | list[str]) -> str:
        tokens = raw_args.split() if isinstance(raw_args, str) else list(raw_args)
        remaining: list[str] = []
        after_double_dash = False
        for token in tokens:
            if after_double_dash:
                remaining.append(token)
                continue
            if token == "--":
                after_double_dash = True
                continue
            if token.startswith("--") and len(token) > 2:
                continue
            if token.startswith("-") and len(token) > 1:
                continue
            remaining.append(token)
        return " ".join(remaining)
