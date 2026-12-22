# src/flyshell/builtin/utils.py

from flyshell import constants as c
from flyshell import BaseCmd, data
from flyshell.descriptors import stderr, stdout
from flyshell.parsing import reset_formatter

import codecs
import re


class Clear(BaseCmd):
    name = "clear"
    description = "Clear the screen"
    min_args = 0
    options = None
    aliases = ["cls"]

    def execute(self, args: list[str]) -> int:
        stdout(c.CLEAR_SCREEN, end="")
        reset_formatter()
        return 0


_ESCAPE_SEQ_RE = re.compile(
    r"\\(n|r|t|b|f|a|v|\\|'|\"|[0-7]{1,3}|x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8})"
)


class Echo(BaseCmd):
    name = "echo"
    description = "Print arguments to terminal"
    min_args = 1
    options = "Message"
    aliases = []

    def header(self, args: list[str]) -> str | None:
        return ""

    def footer(self, args: list[str]) -> str | None:
        return ""

    def execute(self, args: list[str]) -> int:
        text = " ".join(args)
        try:
            text = _ESCAPE_SEQ_RE.sub(
                lambda m: codecs.decode(m.group(0), "unicode_escape"),
                text,
            )
        except Exception:
            pass
        stdout(text)
        return 0


class History(BaseCmd):
    name = "history"
    description = "View command history"
    min_args = 0
    options = "Entry count (default is 10)"
    aliases = []

    def execute(self, args: list[str]) -> int:
        limit = 10
        if args:
            sub_arg = args[0].lower()
            if sub_arg == "all":
                limit = None
            elif sub_arg.isdigit():
                limit = int(sub_arg)
                if limit <= 0:
                    stderr.err(f"Invalid argument '{args[0]}'\n")
                    return 1
            else:
                stderr.err(f"Invalid argument '{args[0]}'\n")
                return 1
        history_entries = data.get_history(limit)
        if not history_entries:
            stdout("History is empty.")
            return 0
        stdout("\nCommand History:")
        stdout(f"Showing last {len(history_entries)} entries.\n")
        for i, entry in enumerate(history_entries, start=1):
            cmd = entry.get("command", "")
            time_str = entry.get("timestamp", "")
            date_part, time_part = time_str.rstrip("Z").split("T")
            stdout(f"#{i}: {cmd} [at {date_part} @ {time_part} UTC]")
        stdout()
        return 0
