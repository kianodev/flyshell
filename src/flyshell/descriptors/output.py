# src/flyshell/descriptors/output.py

from flyshell.abstract.base_descriptor import BaseDescriptor
from flyshell.parsing import StreamKind, get_formatter

from collections.abc import Iterable
from typing import Any, Literal, TextIO

OutputMode = Literal["console", "capture", "silent", "tee"]
VALID_OUTPUT_MODES: frozenset[str] = frozenset({"console", "capture", "silent", "tee"})


class OutputStream(BaseDescriptor):
    mode: str = "w"

    def __init__(
        self,
        sink: TextIO | None = None,
        routing: OutputMode = "console",
    ) -> None:
        super().__init__()
        self._sink: TextIO | None = None
        self._routing: OutputMode = "console"
        if sink is not None:
            self.bind(sink)
        if routing != "console":
            self.set_routing(routing)

    def _default_stream(self) -> TextIO:
        raise NotImplementedError(
            f"OutputStream '{self.__class__.__name__}' has not implemented _default_stream"
        )

    @property
    def routing(self) -> OutputMode:
        return self._routing

    @property
    def _target(self) -> TextIO:
        return self._sink if self._sink is not None else self._default_stream()

    def set_routing(self, routing: OutputMode) -> None:
        self._ensure_open()
        if routing not in VALID_OUTPUT_MODES:
            raise ValueError(
                f"Invalid output routing mode '{routing}'. Expected one of: {', '.join(sorted(VALID_OUTPUT_MODES))}."
            )
        if routing in ("capture", "tee") and self._sink is None:
            raise ValueError(
                f"Routing mode '{routing}' requires a bound sink before activation."
            )
        self._routing = routing

    def bind(
        self,
        sink: TextIO | None,
        routing: OutputMode | None = None,
    ) -> None:
        self._ensure_open()
        self._sink = sink
        if routing is not None:
            self.set_routing(routing)
        elif sink is None and self._routing in ("capture", "tee"):
            self._routing = "console"

    def isatty(self) -> bool:
        if self._closed or self._routing in ("capture", "silent"):
            return False
        if self._routing == "tee":
            default = self._default_stream()
            return bool(getattr(default, "isatty", lambda: False)())
        target = self._target
        return bool(getattr(target, "isatty", lambda: False)())

    def _emit(self, data: str) -> int:
        if self._routing == "silent":
            return len(data)
        if self._routing == "tee":
            assert self._sink is not None
            written = self._sink.write(data)
            self._default_stream().write(data)
            return written
        return self._target.write(data)

    def write(self, data: str) -> int:
        self._ensure_open()
        if not isinstance(data, str):
            raise TypeError(f"write() argument must be str, not {type(data).__name__}")
        return self._emit(data)

    def writelines(self, lines: Iterable[str]) -> None:
        self._ensure_open()
        for line in lines:
            self.write(line)

    def flush(self) -> None:
        self._ensure_open()
        if self._routing == "silent":
            return
        if self._routing == "tee":
            assert self._sink is not None
            self._sink.flush()
            self._default_stream().flush()
            return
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
        formatter = get_formatter()
        kind: StreamKind = "stderr" if self.name == "stderr" else "stdout"
        prefix = formatter.before_emit(kind, is_tty=self.isatty())
        text = sep.join(str(v) for v in values) + end
        self._emit(prefix + text)
        formatter.record_emit(kind, text)
        if flush:
            self.flush()
