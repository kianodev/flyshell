# src/flyshell/core/console.py

from flyshell import constants as c
from flyshell import data, get_ctx, misc
from flyshell.core.dispatcher import execute_line
from flyshell.descriptors import stdin, stdout

import os
import random
import sys


def check_readline() -> bool:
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
            ctx.readline = None
            return False


def load_history() -> None:
    rl = get_ctx().readline
    if not rl:
        return
    history_entries = data.get_history(limit=100)
    for entry in history_entries:
        if isinstance(entry, dict) and "command" in entry:
            rl.add_history(entry["command"])


def boot() -> None:
    load_history()
    data.create_env()
    stdout(c.CLEAR_SCREEN, end="")
    icon = misc.get_season(return_icons=True)
    badge = f" {icon}" if icon else ""
    stdout(f"\nBoot successful, welcome to Flyshell! (Version {c.VERSION}){badge}")
    user_info = data.get_auth() or {}
    username = user_info.get("username")
    greeting = random.choice(c.GREETINGS).format(username=username)
    stdout(f"\n{greeting}\n")
    while True:
        try:
            folder = os.path.basename(os.getcwd())
            icon = misc.get_season(return_icons=True)
            badge = f" {icon}" if icon else ""
            stdout(f"Flyshell [v{c.VERSION}]{badge} ({folder})>>", end="", flush=True)
            raw_cmd = stdin(gap=False)
            if not raw_cmd.strip():
                continue
            execute_line(raw_cmd)
        except KeyboardInterrupt:
            stdout()
        except EOFError:
            stdout("\n\nFlyshell session closed.\n")
            sys.exit(0)
