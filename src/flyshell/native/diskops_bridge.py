# src/flyshell/native/diskops_bridge.py

from flyshell.descriptors import stderr

from typing import Any

_HAS_NATIVE: bool = False
_native: Any = None

try:
    from flyshell.bin import _native_diskops

    if hasattr(_native_diskops, "ping") and _native_diskops.ping() == 42:
        _native = _native_diskops
        _HAS_NATIVE = True
except (ImportError, AttributeError):
    _HAS_NATIVE = False
    _native = None

ERROR_MAP: dict[int, str] = {
    -1: "File or path not found",
    -2: "Permission denied",
    -3: "Target is a directory, not a file",
    -4: "Target is not a directory",
    -5: "Item already exists",
    -6: "Directory is not empty",
    -7: "Source and destination are the same",
    -8: "Target file is empty",
    -9: "Invalid path syntax or file name",
    -10: "Cannot move directly across devices or partitions",
    -11: "File is currently in use or locked by another process",
    -12: "No space left on device",
    -13: "Read/write I/O failure",
    -14: "Failed to decode content as UTF-8",
    -15: "Failed to launch application or file",
    -99: "Unexpected native filesystem error",
}


def has_native_support() -> bool:
    return _HAS_NATIVE


def _format_error(code: int, target: str = "") -> str:
    msg = ERROR_MAP.get(code, "Unknown native error")
    if target:
        return f"{msg} for '{target}'"
    return f"{msg}."


def translate_error(code: int, target: str = "") -> tuple[int, str]:
    return (1, f"\n{_format_error(code, target)}\n")


def emit_error(code: int, target: str = "") -> int:
    stderr.err(_format_error(code, target))
    return 1
