# src/flyshell/__init__.py

try:
    from flyshell.abstract import BaseCmd, BasePlugin, ParentCmd

    __all__ = ["BaseCmd", "BasePlugin", "ParentCmd"]
except ImportError:
    BaseCmd = None
    BasePlugin = None
    ParentCmd = None
    __all__ = []


try:
    from flyshell.bin import _native_diskops
except ImportError:
    _native_diskops = None


def check_native() -> bool:
    if _native_diskops is not None:
        return _native_diskops.ping() == 42
    return False
