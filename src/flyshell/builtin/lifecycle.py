# src/flyshell/builtin/lifecycle.py

from flyshell import BaseCmd, data, get_ctx, pkgm
from flyshell.descriptors import confirm, stderr, stdout

import os
import signal
import subprocess
import sys
import time


class Kill(BaseCmd):
    name = "kill"
    description = "Shut down the Flyshell system"
    min_args = 0
    options = "'-f'/'--force' to skip confirmation"
    aliases = []

    def execute(self, args: list[str]) -> int:
        force = any(arg in ("-f", "--force") for arg in args)
        invalid = [arg for arg in args if arg not in ("-f", "--force")]
        if invalid:
            stderr.err(f"Unknown argument '{invalid[0]}'")
            return 1
        try:
            confirmed = confirm("\nAre you sure", default=False, force=force)
        except RuntimeError as e:
            stderr.err(str(e))
            return 1
        if confirmed:
            stdout("\nShutting down...\n")
            return -1
        stdout("\nAction cancelled.\n")
        return 1


class Reboot(BaseCmd):
    name = "reboot"
    description = "Reboot the Flyshell system"
    min_args = 0
    options = None
    aliases = ["restart"]

    def execute(self, args: list[str]) -> int:
        stdout("\nRestarting Flyshell...\n")
        is_direct_script = (
            sys.argv[0].lower().endswith(".exe")
            or os.path.basename(sys.argv[0]) == "flyshell"
        )
        if is_direct_script:
            cmd = sys.argv
        else:
            cmd = [sys.executable] + sys.argv
        pkgm.unload_plugins()
        data.dump_all_caches()
        if get_ctx().host_os == "Windows":
            old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
            try:
                p = subprocess.run(cmd)
                sys.exit(p.returncode)
            finally:
                signal.signal(signal.SIGINT, old_handler)
        else:
            os.execv(cmd[0], cmd)
        return 0


class Sleep(BaseCmd):
    name = "sleep"
    description = "Sleep the system for a specified time"
    min_args = 1
    options = "Duration (secs)"
    aliases = []

    def execute(self, args: list[str]) -> tuple[int, str]:
        if not args or not args[0].replace(".", "", 1).isdigit():
            return (
                1,
                f"\nCommand Error: Invalid argument '{args[0] if args else ''}'\n",
            )
        secs = float(args[0])
        try:
            print(f"\nPausing Flyshell for {secs} second(s).")
            print("Press Ctrl+C to cancel.\n")
            time.sleep(secs)
            return (0, "\nReturning...\n")
        except KeyboardInterrupt:
            return (1, "\nSleep cancelled.\n")
