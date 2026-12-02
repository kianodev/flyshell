# src/flyshell/core/console.py

from flyshell import constants as c
from flyshell import data, get_ctx, misc
from flyshell.core.dispatcher import execute_line

import os
import random
import sys

readline = None


def check_readline() -> bool:
    global readline
    ctx = get_ctx()
    try:
        import readline

        ctx.readline = readline
        return True
    except ImportError:
        try:
            import pyreadline3 as readline

            ctx.readline = readline
            return True
        except ImportError:
            readline = None
            ctx.readline = None
            return False


def load_history() -> None:
    if not readline:
        return
    history_entries = data.get_history(limit=100)
    for entry in history_entries:
        if isinstance(entry, dict) and "command" in entry:
            readline.add_history(entry["command"])


def get_warnings() -> None:
    if sys.version_info == c.SUPPORTED_PYTHON:
        print("\nDEPRECATION WARNING ⚠️:")
        print("Flyshell compatibility with Python 3.10 is deprecated.")
        print("From v1.8.0, compatibility will be removed.")
        print("Please upgrade to 3.11+ to continue using Flyshell.")


def boot() -> None:
    load_history()
    data.create_env()
    print(c.CLEAR_SCREEN, end="")
    icon = misc.get_season(return_icons=True)
    badge = f" {icon}" if icon else ""
    print(f"\nBoot successful, welcome to Flyshell! (Version {c.VERSION}){badge}")
    get_warnings()
    user_info = data.get_auth() or {}
    username = user_info.get("username")
    greeting = random.choice(c.GREETINGS).format(username=username)
    print(f"\n{greeting}\n")
    while True:
        try:
            folder = os.path.basename(os.getcwd())
            icon = misc.get_season(return_icons=True)
            badge = f" {icon}" if icon else ""
            print(f"Flyshell [v{c.VERSION}]{badge} ({folder})>>", end="", flush=True)
            raw_cmd = input()
            if not raw_cmd.strip():
                continue
            execute_line(raw_cmd)
        except KeyboardInterrupt:
            print()
        except EOFError:
            print("\n\nFlyshell session closed.\n")
            sys.exit(0)
