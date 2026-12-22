# src/flyshell/descriptors/confirm.py

from flyshell.abstract.base_descriptor import BaseDescriptor
from flyshell.parsing import get_formatter

from collections.abc import Callable
from typing import TextIO
import io


class Confirm(BaseDescriptor):
    fd: int = 3
    name: str = "confirm"
    mode: str = "rw"

    def __init__(
        self,
        source: TextIO | str | None = None,
        prompt_fn: Callable[[str], str] | None = None,
    ) -> None:
        super().__init__()
        self._buffer: TextIO | None = None
        self._prompt_fn: Callable[[str], str] | None = prompt_fn
        if source is not None:
            self.bind(source)

    def bind(
        self,
        source: TextIO | str | None,
        prompt_fn: Callable[[str], str] | None = None,
    ) -> None:
        self._ensure_open()
        if isinstance(source, str):
            self._buffer = io.StringIO(source)
        else:
            self._buffer = source
        if prompt_fn is not None or source is None:
            self._prompt_fn = prompt_fn

    def isatty(self) -> bool:
        if self._closed:
            return False
        if self._buffer is not None:
            return bool(getattr(self._buffer, "isatty", lambda: False)())
        from flyshell.descriptors import stdin

        return stdin.isatty()

    @staticmethod
    def _format_prompt(prompt: str, default: bool | None) -> str:
        base = prompt.rstrip()
        if default is True:
            suffix = "? [Y/n]: "
        elif default is False:
            suffix = "? [y/N]: "
        else:
            suffix = "? [y/n]: "
        return f"{base}{suffix}" if base else suffix

    def _read_answer(self, formatted_prompt: str) -> str:
        if self._buffer is not None:
            line = self._buffer.readline()
            if line == "":
                raise EOFError("EOF when reading confirmation response")
            return line.rstrip("\r\n")
        if self._prompt_fn is not None:
            return self._prompt_fn(formatted_prompt)
        return input(formatted_prompt)

    def __call__(
        self,
        prompt: str = "Are you sure?",
        *,
        default: bool | None = False,
        force: bool = False,
        strict: bool = False,
    ) -> bool:
        self._ensure_open()
        if force:
            return True
        if not self.isatty():
            raise RuntimeError(
                "Interactive confirmation unavailable on non-TTY stream. Pass '-f' or '--force' to bypass."
            )
        formatter = get_formatter()
        prefix = formatter.before_emit("confirm", is_tty=self.isatty())
        formatted = self._format_prompt(prompt, default)
        while True:
            try:
                raw = self._read_answer(f"{prefix}{formatted}")
                prefix = ""
            except (KeyboardInterrupt, EOFError):
                formatter.record_emit("confirm", "\n")
                return False
            answer = raw.strip().lower()
            if answer in ("y", "yes"):
                formatter.record_emit("confirm", "\n")
                return True
            if answer in ("n", "no"):
                formatter.record_emit("confirm", "\n")
                return False
            if answer == "" and default is not None:
                formatter.record_emit("confirm", "\n")
                return default
            if not strict:
                formatter.record_emit("confirm", "\n")
                return False
