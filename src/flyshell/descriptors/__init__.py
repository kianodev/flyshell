# src/flyshell/descriptors/__init__.py

from flyshell import get_ctx
from flyshell.descriptors.stdin import Stdin
from flyshell.descriptors.stdout import Stdout

from typing import TextIO, cast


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


stdin = _StdinProxy()

__all__ = [
    "Stdin",
    "Stdout",
    "stdin",
]
