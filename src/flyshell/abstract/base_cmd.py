# src/flyshell/abstract/base_cmd.py

from flyshell.descriptors import stdout
from flyshell.parsing import FlagParser


class BaseCmd:
    name: str = ""
    description: str = ""
    min_args: int = 0
    options: str | None = None
    aliases: list[str] | None = None
    streamed: bool = False

    def __init__(self) -> None:
        if self.aliases is None:
            self.aliases = []
        else:
            self.aliases = list(self.aliases)
        self.flags = FlagParser(self.name or self.__class__.__name__, is_plugin=False)

    def add_flag(self, name: str, short: str | None = None) -> FlagParser:
        return self.flags.add_flag(name, short=short)

    def parse_flags(self, args: str | list[str]) -> tuple[list[str], str] | None:
        return self.flags.parse(args)

    def header(self, args: list[str]) -> str | None:
        return None

    def footer(self, args: list[str]) -> str | None:
        return None

    def render_frame(
        self, args: list[str], *, is_tty: bool
    ) -> tuple[str | None, str | None]:
        if not is_tty:
            return (None, None)
        return (self.header(args), self.footer(args))

    def execute(self, args: list[str]) -> int:
        raise NotImplementedError(
            f"Command '{self.__class__.__name__}' has not implemented the execute method"
        )

    def help(self, prefix: str = "") -> None:
        full_name = f"{prefix} {self.name}".strip() if prefix else self.name
        stdout(f"Command: {full_name}")
        if prefix:
            stdout(f"Parent: Part of the '{prefix}' family of commands")
        if self.aliases:
            stdout(f"Aliases: {', '.join(self.aliases)}")
        stdout(f"Description: {self.description}")
        stdout(f"Required Arguments: {self.min_args}")
        if self.options:
            stdout(f"Accepted Arguments: {self.options}")
