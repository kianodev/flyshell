# src/flyshell/descriptors/stdout.py

from flyshell import BaseDescriptor

from typing import Any, Iterable, TextIO
import sys


class Stdout(BaseDescriptor):
    fd: int = 1
    name: str = "stdout"
    mode: str = "w"

    def __init__(self, sink: TextIO | None = None) -> None:
        super().__init__()
        self._sink: TextIO | None = None
        if sink is not None:
            self.bind(sink)

    @property
    def _target(self) -> TextIO:
        return self._sink if self._sink is not None else sys.stdout

    def bind(self, sink: TextIO | None) -> None:
        self._ensure_open()
        self._sink = sink

    def isatty(self) -> bool:
        if self._closed:
            return False
        target = self._target
        return bool(getattr(target, "isatty", lambda: False)())

    def write(self, data: str) -> int:
        self._ensure_open()
        if not isinstance(data, str):
            raise TypeError(f"write() argument must be str, not {type(data).__name__}")
        return self._target.write(data)

    def writelines(self, lines: Iterable[str]) -> None:
        self._ensure_open()
        for line in lines:
            self.write(line)

    def flush(self) -> None:
        self._ensure_open()
        self._target.flush()

    def close(self) -> None:
        if not self._closed:
            if self._sink is not None and not getattr(self._sink, "closed", False):
                self._sink.flush()
            super().close()

    def __call__(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = False,
    ) -> None:
        self._ensure_open()
        text = sep.join(str(v) for v in values) + end
        self._target.write(text)
        if flush:
            self._target.flush()
