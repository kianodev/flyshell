# src/flyshell/builtin/system.py

from flyshell import BaseCmd, get_ctx
from flyshell.descriptors import stderr, stdin, stdout

import os
import shutil
import subprocess


class Cd(BaseCmd):
    name = "cd"
    description = "Change the current working directory"
    min_args = 0
    options = "Directory name (default is Home)"
    aliases = []

    def execute(self, args: list[str]) -> int:
        target = os.path.expanduser(" ".join(args)) if args else os.path.expanduser("~")
        try:
            os.chdir(target)
            stdout(f"\nSwitched directory to '{os.getcwd()}'\n")
            return 0
        except FileNotFoundError:
            stderr.err(f"Directory '{target}' not found.\n")
            return 1
        except PermissionError:
            stderr.err(f"Permission denied. Cannot access '{target}'\n")
            return 1
        except OSError as e:
            stderr.err(f"Invalid path syntax '{target}' ({e.strerror})\n")
            return 1


class OpenFile(BaseCmd):
    name = "open"
    description = "Open the specified file path"
    min_args = 1
    options = "File path"
    aliases = []

    def execute(self, args: list[str]) -> int:
        target = " ".join(args).strip().strip('"')
        if not target:
            return 0
        is_path = os.path.exists(target)
        is_url = target.startswith(("http://", "https://"))
        is_bin = shutil.which(target) is not None
        if not (is_path or is_url or is_bin):
            stderr.err(f"File or application '{target}' could not be found.\n")
            return 1
        try:
            host_os = get_ctx().host_os
            if host_os == "Windows":
                os.startfile(target)
            elif host_os == "Darwin":
                subprocess.Popen(["open", target], stderr=subprocess.DEVNULL)
            else:
                subprocess.Popen(["xdg-open", target], stderr=subprocess.DEVNULL)
            stdout(f"\nSUCCESS! Launched '{target}' application or file.\n")
            return 0
        except Exception as e:
            stderr.err(f"Failed to open '{target}': {e}\n")
            return 1


class SysExe(BaseCmd):
    name = "sys"
    description = "Execute the subsequent command on the host system"
    min_args = 1
    options = "Any host command"
    aliases = []

    def header(self, args: list[str]) -> str | None:
        return ""

    def footer(self, args: list[str]) -> str | None:
        return ""

    def execute(self, args: list[str]) -> int:
        if not args:
            stderr.err("'sys' requires at least 1 parameter(s).\n")
            return 1
        try:
            raw_cmd = " ".join(args)
            use_capture = (
                stdout.routing != "console"
                or stdout.descriptor._sink is not None
                or stderr.routing != "console"
                or stderr.descriptor._sink is not None
            )
            input_data = stdin.read() if stdin.descriptor._buffer is not None else None
            if use_capture or input_data is not None:
                kwargs = {"shell": True, "text": True}
                if use_capture:
                    kwargs["capture_output"] = True
                if input_data is not None:
                    kwargs["input"] = input_data
                result = subprocess.run(raw_cmd, **kwargs)
                if use_capture:
                    if result.stdout:
                        stdout.write(result.stdout)
                    if result.stderr:
                        stderr.write(result.stderr)
            else:
                result = subprocess.run(raw_cmd, shell=True)
            return result.returncode
        except KeyboardInterrupt:
            return 130
        except Exception as e:
            stderr.err(f"Failed to run host command ({e})\n")
            return 1
