# src/flyshell/context.py

from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any
import os
import platform
import time

if TYPE_CHECKING:
    from flyshell.abstract.base_descriptor import BaseDescriptor
    from flyshell.abstract.base_plugin import BasePlugin
    from flyshell.data.cache import StorageBuffer
    from flyshell.parsing import OutputFormatter


def _default_package_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if parent.name == "flyshell":
            return parent
    return here.parent


def _resolve_app_dir(host_os: str) -> Path:
    home = Path.home()
    if host_os == "Windows":
        base = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
    elif host_os == "Darwin":
        base = home / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share"))
    return base / "Flyshell"


def _default_fds() -> dict[int, "BaseDescriptor"]:
    from flyshell.descriptors.confirm import Confirm
    from flyshell.descriptors.stderr import Stderr
    from flyshell.descriptors.stdin import Stdin
    from flyshell.descriptors.stdout import Stdout

    return {
        0: Stdin(),
        1: Stdout(),
        2: Stderr(),
        3: Confirm(),
    }


def _default_formatter() -> "OutputFormatter":
    from flyshell.parsing import OutputFormatter

    return OutputFormatter()


@dataclass
class FlyCtx:
    host_os: str = field(default_factory=platform.system)
    package_root: Path = field(default_factory=_default_package_root)
    src_dir: Path | None = None
    project_root: Path | None = None
    app_dir: Path | None = None
    file_path: Path | None = None
    env_path: Path | None = None
    user_plugin_dir: Path | None = None

    session_start_time: float = field(default_factory=time.time)
    session_cmd_count: int = 0

    plugins: dict[str, "BasePlugin"] = field(default_factory=dict)
    reserved_names: set[str] = field(default_factory=set)
    initialised_dbs: set[str] = field(default_factory=set)
    db_buffers: dict[str, "StorageBuffer"] = field(default_factory=dict)
    fds: dict[int, "BaseDescriptor"] = field(default_factory=_default_fds)
    formatter: "OutputFormatter" = field(default_factory=_default_formatter)
    readline: Any = None

    def __post_init__(self) -> None:
        if self.src_dir is None:
            self.src_dir = self.package_root.parent
        if self.project_root is None:
            self.project_root = self.src_dir.parent
        if self.app_dir is None:
            self.app_dir = _resolve_app_dir(self.host_os)
        if self.file_path is None:
            self.file_path = self.app_dir / "flyshell.db"
        if self.env_path is None:
            self.env_path = self.app_dir / "flyshell_keys.env"
        if self.user_plugin_dir is None:
            self.user_plugin_dir = self.app_dir / "plugins"

    def uptime(self) -> int:
        return int(time.time() - self.session_start_time)

    def protected_dirs(self) -> list[Path]:
        assert self.app_dir is not None
        assert self.project_root is not None
        return [
            self.app_dir.resolve(),
            self.package_root.resolve(),
            self.project_root.resolve(),
        ]

    def get_fd(self, fd: int) -> "BaseDescriptor":
        if fd not in self.fds:
            raise KeyError(f"File descriptor {fd} is not registered in active context.")
        return self.fds[fd]

    def reset(self) -> None:
        for buf in self.db_buffers.values():
            buf.reset_state()
        self.db_buffers.clear()
        self.plugins.clear()
        self.initialised_dbs.clear()
        self.session_cmd_count = 0
        for desc in self.fds.values():
            if not desc.closed:
                desc.close()
        self.fds = _default_fds()
        self.formatter.reset()


_active_ctx: ContextVar[FlyCtx | None] = ContextVar("_active_ctx", default=None)


def get_ctx() -> FlyCtx:
    ctx = _active_ctx.get()
    if ctx is None:
        ctx = FlyCtx()
        _active_ctx.set(ctx)
    return ctx


def set_ctx(ctx: FlyCtx) -> None:
    _active_ctx.set(ctx)


def reset_ctx() -> FlyCtx:
    ctx = FlyCtx()
    _active_ctx.set(ctx)
    return ctx
