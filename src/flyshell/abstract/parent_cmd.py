# src/flyshell/abstract/parent_cmd.py

# TODO: Once command migration is complete, remove dual support
from flyshell.abstract.base_cmd import BaseCmd
from flyshell.descriptors import stderr, stdout


class ParentCmd(BaseCmd):
    min_args: int = 1

    def __init__(self) -> None:
        super().__init__()
        self._sub_registry: dict[str, BaseCmd] = {}
        self._build_registry()

    def _build_registry(self) -> None:
        for cmd_obj in self.get_subcommands():
            self._sub_registry[cmd_obj.name] = cmd_obj
            for alias in getattr(cmd_obj, "aliases", []):
                self._sub_registry[alias] = cmd_obj

    def get_subcommands(self) -> list[BaseCmd]:
        return []

    def help(self) -> None:
        stdout(f"\nCommand Family: {self.name}")
        stdout(f"Description: {self.description}")
        stdout(f"\nSubcommands of '{self.name}':")
        seen = set()
        for sub in self._sub_registry.values():
            if sub in seen:
                continue
            seen.add(sub)
            label = (
                f"{sub.name} (alias: {', '.join(sub.aliases)})"
                if sub.aliases
                else sub.name
            )
            opt = f" [args: {sub.options}]" if sub.options else ""
            stdout(f"{label} - {sub.description}{opt}")
        stdout(
            f"\nFor subcommand assistance use '{self.name} <subcmd> -h' or '--help'\n"
        )

    def execute(self, args: list[str]) -> int | tuple[int, str]:
        if not args or args[0] in ("-h", "--help"):
            self.help()
            return 0
        sub_name = args[0].lower()
        sub_args = args[1:]
        if sub_name not in self._sub_registry:
            stderr.err(
                f"Unknown subcommand '{sub_name}' for '{self.name}'. "
                f"Use '{self.name} -h' or '--help' to see all valid subcommands.\n"
            )
            return 1
        target = self._sub_registry[sub_name]
        if "-h" in sub_args or "--help" in sub_args:
            target.help(prefix=self.name)
            return 0
        if len(sub_args) < target.min_args:
            err_msg = f"'{self.name} {target.name}' requires at least {target.min_args} argument(s)."
            if target.options:
                err_msg += f" Accepted arguments: {target.options}.\n"
            stderr.err(err_msg)
            return 1
        header, footer = target.render_frame(sub_args, is_tty=stdout.isatty())
        if header is not None:
            stdout(header)
        result = target.execute(sub_args)
        if isinstance(result, int) and not isinstance(result, bool):
            if footer is not None:
                stdout(footer)
            return result
        if isinstance(result, tuple):
            if header is None and footer is None:
                return result
            code, message = result
            if message:
                stdout(message)
            if footer is not None:
                stdout(footer)
            return code
        return result
