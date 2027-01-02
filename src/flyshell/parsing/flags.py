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
            if clean_short in self._reserved:
                raise ValueError(
                    f"Short flag '-{clean_short}' is reserved and cannot be used"
                )
            if clean_short in self._short_map:
                raise ValueError(
                    f"Short flag '-{clean_short} is already registered for {self.command_name}"
                )
            self._short_map[clean_short] = clean_name
        self._flags[clean_name] = FlagSpec(name=clean_name, short=clean_short)
        return self

    def parse(self, raw_args: str | list[str]) -> tuple[list[str], str] | None:
        from flyshell.descriptors import stderr

        tokens = raw_args.split() if isinstance(raw_args, str) else list(raw_args)
        active_flags: list[str] = []
        seen: set[str] = set()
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
                flag_name = token[2:].lower()
                if flag_name not in self._flags:
                    stderr.err(
                        f"Flag '{token}' is not accepted by '{self.command_name}'"
                    )
                    return None
                if flag_name not in seen:
                    seen.add(flag_name)
                    active_flags.append(flag_name)
                continue
            if token.startswith("-") and len(token) > 1:
                for ch in token[1:].lower():
                    if ch not in self._short_map:
                        stderr.err(
                            f"Flag '-{ch}' is not accepted by '{self.command_name}'"
                        )
                        return None
                    flag_name = self._short_map[ch]
                    if flag_name not in seen:
                        seen.add(flag_name)
                        active_flags.append(flag_name)
                continue
            remaining.append(token)
        return active_flags, " ".join(remaining)
