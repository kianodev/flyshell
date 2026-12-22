# src/flyshell/descriptors/stdin.py

from flyshell.abstract.base_descriptor import BaseDescriptor
from flyshell.parsing import get_formatter

from typing import TextIO
import getpass
import io


class Stdin(BaseDescriptor):
    fd: int = 0
    name: str = "stdin"
    mode: str = "r"

    def __init__(self, source: TextIO | str | None = None) -> None:
        super().__init__()
        self._buffer: TextIO | None = None
        if source is not None:
            self.bind(source)

    def bind(self, source: TextIO | str | None) -> None:
        self._ensure_open()
        if isinstance(source, str):
            self._buffer = io.StringIO(source)
        else:
            self._buffer = source

    def isatty(self) -> bool:
        if self._closed:
            return False
        if self._buffer is None:
            return True
        return bool(getattr(self._buffer, "isatty", lambda: False)())

    def readline(self) -> str:
        self._ensure_open()
        if self._buffer is not None:
            return self._buffer.readline()
        try:
            return input() + "\n"
        except EOFError:
            return ""

    def read(self, size: int = -1) -> str:
        self._ensure_open()
        if self._buffer is not None:
            return self._buffer.read(size)
        chunks: list[str] = []
        while True:
            try:
                chunks.append(input() + "\n")
            except EOFError:
                break
        text = "".join(chunks)
        return text if size < 0 else text[:size]

    def __call__(
        self, prompt: str = "", *, secret: bool = False, gap: bool = True
    ) -> str:
        self._ensure_open()
        if self._buffer is not None:
            line = self._buffer.readline()
            if line == "":
                raise EOFError("EOF when reading from buffered stdin")
            return line.rstrip("\r\n")
        formatter = get_formatter()
        prefix = formatter.before_emit("stdin", is_tty=self.isatty()) if gap else ""
        actual_prompt = f"{prefix}{prompt}"
        result = getpass.getpass(actual_prompt) if secret else input(actual_prompt)
        formatter.record_emit("stdin", "\n")
        return result
