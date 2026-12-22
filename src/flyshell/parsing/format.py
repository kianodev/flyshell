# src/flyshell/parsing/format.py

from typing import Literal

StreamKind = Literal["stdout", "stderr", "stdin", "confirm"]


class OutputFormatter:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.last_kind: StreamKind | None = None
        self.group_open: bool = False
        self.has_output: bool = False
        self.ends_with_nl: bool = True

    def end_group(self) -> None:
        self.group_open = False

    def before_emit(
        self,
        kind: StreamKind,
        *,
        is_tty: bool,
        new_group: bool = False,
    ) -> str:
        if not is_tty or not self.has_output:
            return ""

        needs_close = "" if self.ends_with_nl else "\n"
        needs_gap = False

        if kind in ("stdin", "confirm"):
            needs_gap = True
        elif self.last_kind in ("stdin", "confirm"):
            needs_gap = True
        elif self.last_kind != kind:
            needs_gap = True
        elif new_group or not self.group_open:
            needs_gap = True

        return needs_close + ("\n" if needs_gap else "")

    def record_emit(self, kind: StreamKind, text: str) -> None:
        if not text:
            return
        self.has_output = True
        self.last_kind = kind
        self.group_open = kind in ("stdout", "stderr")
        self.ends_with_nl = text.endswith("\n")


def get_formatter() -> OutputFormatter:
    from flyshell import get_ctx

    return get_ctx().formatter


def reset_formatter() -> None:
    get_formatter().reset()
