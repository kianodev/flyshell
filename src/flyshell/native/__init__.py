# src/flyshell/native/__init__.py

from flyshell.native.diskops_bridge import has_native_support, translate_error
from flyshell.native.diskops_handler import (
    Cat,
    Copy,
    Dir,
    MkDir,
    Move,
    Rename,
    Rm,
    RmDir,
    Touch,
)

__all__ = [
    "Cat",
    "Copy",
    "Dir",
    "MkDir",
    "Move",
    "Rename",
    "Rm",
    "RmDir",
    "Touch",
    "has_native_support",
    "translate_error",
]
