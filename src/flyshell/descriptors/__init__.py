# src/flyshell/descriptors/__init__.py

# TODO: Actually hook these descriptors up
# TODO: Once above todo is done pipes / redirection before v1.10.0
from flyshell import get_ctx
from flyshell.descriptors.confirm import Confirm
from flyshell.descriptors.output import OutputMode, OutputStream
from flyshell.descriptors.stderr import ErrorLevel, Stderr
from flyshell.descriptors.stdin import Stdin
from flyshell.descriptors.stdout import Stdout

from collections.abc import Callable, Iterable
from typing import Any, TextIO, cast


class _StdinProxy:
    @property
    def descriptor(self) -> Stdin:
        return cast(Stdin, get_ctx().get_fd(0))

    @property
    def fd(self) -> int:
        return self.descriptor.fd

    @property
    def name(self) -> str:
        return self.descriptor.name

    @property
    def closed(self) -> bool:
        return self.descriptor.closed

    def bind(self, source: TextIO | str | None) -> None:
        self.descriptor.bind(source)

    def isatty(self) -> bool:
        return self.descriptor.isatty()

    def readline(self) -> str:
        return self.descriptor.readline()

    def read(self, size: int = -1) -> str:
        return self.descriptor.read(size)

    def close(self) -> None:
        self.descriptor.close()

    def __call__(self, prompt: str = "", *, secret: bool = False) -> str:
        return self.descriptor(prompt, secret=secret)

    def __repr__(self) -> str:
        return f"<DescriptorProxy fd=0 target={self.descriptor!r}>"


class _StdoutProxy:
    @property
    def descriptor(self) -> Stdout:
        return cast(Stdout, get_ctx().get_fd(1))

    @property
    def fd(self) -> int:
        return self.descriptor.fd

    @property
    def name(self) -> str:
        return self.descriptor.name

    @property
    def closed(self) -> bool:
        return self.descriptor.closed

    @property
    def routing(self) -> OutputMode:
        return self.descriptor.routing

    def set_routing(self, routing: OutputMode) -> None:
        self.descriptor.set_routing(routing)

    def bind(self, sink: TextIO | None, routing: OutputMode | None = None) -> None:
        self.descriptor.bind(sink, routing=routing)

    def isatty(self) -> bool:
        return self.descriptor.isatty()

    def write(self, data: str) -> int:
        return self.descriptor.write(data)

    def writelines(self, lines: Iterable[str]) -> None:
        self.descriptor.writelines(lines)

    def flush(self) -> None:
        self.descriptor.flush()

    def close(self) -> None:
        self.descriptor.close()

    def __call__(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = False,
    ) -> None:
        self.descriptor(*values, sep=sep, end=end, flush=flush)

    def __repr__(self) -> str:
        return f"<DescriptorProxy fd=1 target={self.descriptor!r}>"


class _StderrProxy:
    @property
    def descriptor(self) -> Stderr:
        return cast(Stderr, get_ctx().get_fd(2))

    @property
    def fd(self) -> int:
        return self.descriptor.fd

    @property
    def name(self) -> str:
        return self.descriptor.name

    @property
    def closed(self) -> bool:
        return self.descriptor.closed

    @property
    def routing(self) -> OutputMode:
        return self.descriptor.routing

    def set_routing(self, routing: OutputMode) -> None:
        self.descriptor.set_routing(routing)

    def bind(self, sink: TextIO | None, routing: OutputMode | None = None) -> None:
        self.descriptor.bind(sink, routing=routing)

    def isatty(self) -> bool:
        return self.descriptor.isatty()

    def write(self, data: str) -> int:
        return self.descriptor.write(data)

    def writelines(self, lines: Iterable[str]) -> None:
        self.descriptor.writelines(lines)

    def flush(self) -> None:
        self.descriptor.flush()

    def close(self) -> None:
        self.descriptor.close()

    def warn(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
    ) -> None:
        self.descriptor.warn(*values, sep=sep, end=end, flush=flush)

    def err(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
    ) -> None:
        self.descriptor.err(*values, sep=sep, end=end, flush=flush)

    def criterr(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
    ) -> None:
        self.descriptor.criterr(*values, sep=sep, end=end, flush=flush)

    def __call__(
        self,
        *values: Any,
        sep: str = " ",
        end: str = "\n",
        flush: bool = True,
        level: ErrorLevel | None = None,
    ) -> None:
        self.descriptor(*values, sep=sep, end=end, flush=flush, level=level)

    def __repr__(self) -> str:
        return f"<DescriptorProxy fd=2 target={self.descriptor!r}>"


class _ConfirmProxy:
    @property
    def descriptor(self) -> Confirm:
        return cast(Confirm, get_ctx().get_fd(3))

    @property
    def fd(self) -> int:
        return self.descriptor.fd

    @property
    def name(self) -> str:
        return self.descriptor.name

    @property
    def closed(self) -> bool:
        return self.descriptor.closed

    def bind(
        self,
        source: TextIO | str | None,
        prompt_fn: Callable[[str], str] | None = None,
    ) -> None:
        self.descriptor.bind(source, prompt_fn=prompt_fn)

    def isatty(self) -> bool:
        return self.descriptor.isatty()

    def close(self) -> None:
        self.descriptor.close()

    def __call__(
        self,
        prompt: str = "Are you sure?",
        *,
        default: bool | None = False,
        force: bool = False,
        strict: bool = False,
    ) -> bool:
        return self.descriptor(
            prompt,
            default=default,
            force=force,
            strict=strict,
        )

    def __repr__(self) -> str:
        return f"<DescriptorProxy fd=3 target={self.descriptor!r}>"


stdin = _StdinProxy()
stdout = _StdoutProxy()
stderr = _StderrProxy()
confirm = _ConfirmProxy()

__all__ = [
    "Confirm",
    "ErrorLevel",
    "OutputMode",
    "OutputStream",
    "Stderr",
    "Stdin",
    "Stdout",
    "confirm",
    "stderr",
    "stdin",
    "stdout",
]
