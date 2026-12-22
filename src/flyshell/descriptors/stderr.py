# src/flyshell/descriptors/stderr.py

from flyshell.descriptors.output import OutputStream
from flyshell.parsing import get_formatter

from typing import Any, Literal, TextIO
import sys

ErrorLevel = Literal["warn", "err", "criterr"]
VALID_ERROR_LEVELS: frozenset[str] = frozenset({"warn", "err", "criterr"})

_LEVEL_PREFIXES: dict[ErrorLevel, str] = {
    "warn": "\n⚠️ Warning: ",
    "err": "\nError: ",
    "criterr": "\n❌ CRITICAL ERROR: ",
}


class Stderr(OutputStream):
    fd: int = 2
    name: str = "stderr"

    def _default_stream(self) -> TextIO:
        return sys.stderr

    def _format_level(self, text: str, level: ErrorLevel | None) -> str:
        if level is None:
            return text
        if level not in VALID_ERROR_LEVELS:
            raise ValueError(
                f"Invalid error severity level '{level}'. Expected one of: {', '.join(sorted(VALID_ERROR_LEVELS))}."
            )
        if not self.isatty():
            return text
        return f"{_LEVEL_PREFIXES[level]}{text}"

    def __call__(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
        level: ErrorLevel | None = None,
    ) -> None:
        self._ensure_open()
        formatter = get_formatter()
        prefix = formatter.before_emit("stderr", is_tty=self.isatty())
        raw_text = sep.join(str(v) for v in values)
        formatted = self._format_level(raw_text, level)
        text = formatted + end
        self._emit(prefix + text)
        formatter.record_emit("stderr", text)
        if flush:
            self.flush()

    def warn(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
    ) -> None:
        self(*values, sep=sep, end=end, flush=flush, level="warn")

    def err(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
    ) -> None:
        self(*values, sep=sep, end=end, flush=flush, level="err")

    def criterr(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
    ) -> None:
        self(*values, sep=sep, end=end, flush=flush, level="criterr")
