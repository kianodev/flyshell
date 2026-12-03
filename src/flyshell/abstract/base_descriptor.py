# src/flyshell/abstract/base_descriptor.py

from typing import Any


class BaseDescriptor:
    fd: int = -1
    name: str = ""
    mode: str = ""

    def __init__(self) -> None:
        self._closed: bool = False

    @property
    def closed(self) -> bool:
        return self._closed

    def isatty(self) -> bool:
        return False

    def close(self) -> None:
        self._closed = True

    def _ensure_open(self) -> None:
        if self._closed:
            label = self.name or f"fd {self.fd}"
            raise ValueError(f"I/O operation on closed descriptor '{label}'")

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError(
            f"Descriptor '{self.__class__.__name__}' has not implemented the __call__ method."
        )
