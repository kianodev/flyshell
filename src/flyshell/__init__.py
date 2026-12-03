# src/flyshell/__init__.py

from flyshell.context import FlyCtx, get_ctx, reset_ctx, set_ctx

try:
    from flyshell.abstract import BaseCmd, BaseDescriptor, BasePlugin, ParentCmd

    __all__ = [
        "BaseCmd",
        "BaseDescriptor",
        "BasePlugin",
        "FlyCtx",
        "ParentCmd",
        "get_ctx",
        "reset_ctx",
        "set_ctx",
    ]
except ImportError:
    BaseCmd = None
    BaseDescriptor = None
    BasePlugin = None
    ParentCmd = None
    __all__ = ["FlyCtx", "get_ctx", "reset_ctx", "set_ctx"]


try:
    from flyshell.bin import _native_diskops
except ImportError:
    _native_diskops = None


def check_native() -> bool:
    if _native_diskops is not None:
        return _native_diskops.ping() == 42
    return False
