# src/flyshell/descriptors/stdout.py

from flyshell.descriptors.output import OutputStream

from typing import TextIO
import sys


class Stdout(OutputStream):
    fd: int = 1
    name: str = "stdout"

    def _default_stream(self) -> TextIO:
        return sys.stdout
