# src/flyshell/abstract/base_cmd.py

# TODO: Remove legacy typing imports here
from typing import List, Optional, Tuple


class BaseCmd:
    name: str = ""
    description: str = ""
    min_args: int = 0
    options: Optional[str] = None
    aliases: Optional[List[str]] = None

    def __init__(self) -> None:
        if self.aliases is None:
            self.aliases = []
        else:
            self.aliases = list(self.aliases)

    def header(self, args: List[str]) -> Optional[str]:
        return None

    def footer(self, args: List[str]) -> Optional[str]:
        return None

    def render_frame(
        self, args: List[str], *, is_tty: bool
    ) -> Tuple[Optional[str], Optional[str]]:
        if not is_tty:
            return (None, None)
        return (self.header(args), self.footer(args))

    def execute(self, args: List[str]) -> Tuple[int, str]:
        raise NotImplementedError(
            f"Command '{self.__class__.__name__}' has not implemented the execute method"
        )

    def help(self, prefix: str = "") -> None:
        full_name = f"{prefix} {self.name}".strip() if prefix else self.name
        print(f"\nCommand: {full_name}")
        if prefix:
            print(f"Parent: Part of the '{prefix}' family of commands")
        if self.aliases:
            print(f"Aliases: {', '.join(self.aliases)}")
        print(f"Description: {self.description}")
        print(f"Required Arguments: {self.min_args}")
        if self.options:
            print(f"Accepted Arguments: {self.options}")
        print()
