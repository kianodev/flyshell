# src/flyshell/constants.py

from pathlib import Path
import os
import platform
import time

BUILD = 227
VERFULL = "1.6.5c"
VERSION = "1.6.5"


def _resolve_app_dir() -> Path:
    home = Path.home()
    if HOST_OS == "Windows":
        base = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
    elif HOST_OS == "Darwin":
        base = home / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share"))
    target = base / "Flyshell"
    return target


HOST_OS = platform.system()
PACKAGE_ROOT = Path(__file__).resolve().parent
SRC_DIR = PACKAGE_ROOT.parent
PROJECT_ROOT = SRC_DIR.parent
APP_DIR = _resolve_app_dir()
FILE_PATH = APP_DIR / "flyshell.db"
ENV_PATH = APP_DIR / "flyshell_keys.env"
USER_PLUGIN_DIR = APP_DIR / "plugins"

SESSION_START_TIME = time.time()
SESSION_CMD_COUNT = 0

PLUGINS = {}
RESERVED_NAMES: set[str] = set()

SUPPORTED_OS = frozenset({"Windows", "Darwin", "Linux"})
SUPPORTED_PYTHON = (3, 10)

CLEAR_SCREEN = "\033[H\033[2J"

INITIALISED = set()

REQUIRED_COMPONENTS = [
    "abstract",
    "abstract/__init__.py",
    "abstract/base_cmd.py",
    "abstract/base_plugin.py",
    "abstract/parent_cmd.py",
    "accounts",
    "accounts/__init__.py",
    "accounts/auth.py",
    "bin",
    "bin/__init__.py",
    "builtin",
    "builtin/__init__.py",
    "builtin/fs.py",
    "builtin/lifecycle.py",
    "builtin/pkg.py",
    "builtin/system.py",
    "builtin/utils.py",
    "constants.py",
    "core",
    "core/__init__.py",
    "core/console.py",
    "core/dispatcher.py",
    "core/parser.py",
    "core/registry.py",
    "data",
    "data/__init__.py",
    "data/auth.py",
    "data/config.py",
    "data/db_manager.py",
    "data/env.py",
    "data/history.py",
    "data/plugins.py",
    "__init__.py",
    "main.py",
    "misc",
    "misc/__init__.py",
    "misc/seasonal.py",
    "native",
    "native/__init__.py",
    "native/legacy/__init__.py",
    "native/legacy/diskops.py",
    "native/diskops_bridge.py",
    "native/diskops_guard.py",
    "native/diskops_read.py",
    "native/diskops_write.py",
    "pkgm",
    "pkgm/__init__.py",
    "pkgm/inspection.py",
    "pkgm/keys.py",
    "pkgm/loader.py",
    "startup",
    "startup/__init__.py",
    "startup/boot.py",
    "startup/checks.py",
]

GREETINGS = [
    "Hi {username}, what's it going to be today?",
    "The mic is yours, {username}, go and blow me away!",
    "Hey {username}, let's get this party started!",
    "What's up, {username}? Let's go!",
    "I'm awaiting your first command, {username}!",
    "How's it going {username}? I'm here to help.",
    "{username}, it's your call! Show me what you've got, what are we doing today?",
    "My wish is your command, {username}! (unless it's not on my command list)",
    "I have goods for you {username}, it's called a Command Interface.",
    "I'm your boss! Wait, no... sorry... you, {username}, are my boss!",
]
