# src/flyshell/core/dispatcher.py

# TODO: Move the parsing elements here to parser for an overhaul
from flyshell import ParentCmd, data, get_ctx, pkgm
from flyshell.core import parser
from flyshell.core.registry import COMMAND_REGISTRY

from datetime import datetime, timezone
import copy
import shlex
import sys


def log(cmd: str) -> None:
    utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data.append_history(cmd, utc_now)


def execute_single(raw_cmd: str) -> int:
    ctx = get_ctx()
    try:
        posix_mode = False if ctx.host_os == "Windows" else True
        cmd = shlex.split(raw_cmd, posix=posix_mode)
    except ValueError as e:
        print("\nCommand Error: Invalid syntax.")
        print(f"Details: {e}\n")
        return 1
    if not cmd:
        return 0
    cmd_name = cmd[0]
    args = cmd[1:]
    if "-h" in args or "--help" in args:
        if cmd_name in COMMAND_REGISTRY:
            command = COMMAND_REGISTRY[cmd_name]
            if isinstance(command, ParentCmd):
                code, message = command.execute(args)
                if message:
                    print(message)
                return code
            command.help()
            return 0
        elif cmd_name in ctx.plugins:
            plugin = ctx.plugins[cmd_name]
            if hasattr(plugin, "help"):
                plugin.help()
                print()
                return 0
            else:
                print(
                    f"\nPlugin Error: Plugin '{cmd_name}' does not provide help details.\n"
                )
                return 1
    if "-d" in args or "--docs" in args:
        if cmd_name in ctx.plugins:
            plugin = ctx.plugins[cmd_name]
            if hasattr(plugin, "show_docs") and plugin.show_docs():
                return 0
            print(
                f"\nPlugin Error: Plugin '{cmd_name}' has not provided documentation.\n"
            )
            return 1
    if cmd_name in COMMAND_REGISTRY:
        command = COMMAND_REGISTRY[cmd_name]
        if len(args) < command.min_args:
            print(
                f"\nCommand Error: '{cmd_name}' requires at least {command.min_args} parameter(s).\n"
            )
            return 1
        if cmd[0] != "history":
            log(raw_cmd)
        try:
            result = command.execute(args)
        except Exception as e:
            print(f"\nCommand Error: Failed during execution of '{cmd_name}'.")
            print(f"Details: {e}\n")
            return 1
        ctx.session_cmd_count += 1
        if isinstance(result, tuple):
            code, message = result
            if message:
                print(message)
            if code == -1:
                sys.exit(0)
            elif code == -2:
                sys.exit(1)
            return code
        else:
            print("\nCommand Error: Unknown exit code error occurred.\n")
            return 1
    elif cmd_name in ctx.plugins:
        log(raw_cmd)
        plugin = ctx.plugins[cmd_name]
        required_keys = getattr(plugin, "api_keys", None) or []
        available_keys = getattr(plugin, "api_keys_data", {})
        available_lower = {k.lower() for k in available_keys}
        missing = [k for k in required_keys if k.lower() not in available_lower]
        if missing:
            env_path = getattr(plugin, "env_file_path", "flyshell_keys.env")
            print(
                f"\nPlugin Error: Cannot execute '{cmd_name}'. Missing required API key(s): {', '.join(missing)}"
            )
            print(f"Define them in {env_path} and retry.\n")
            return 1
        _, missing_deps = pkgm.verify_plugin_dependencies(plugin)
        if missing_deps:
            print(
                f"\nPlugin Error: Cannot execute '{cmd_name}'. Missing dependency/dependencies: {', '.join(missing_deps)}"
            )
            print(f"Please run 'sys pip install {' '.join(missing_deps)}'\n")
            return 1
        storage_before = copy.deepcopy(getattr(plugin, "storage", {}))
        try:
            result = plugin.execute(args)
            ctx.session_cmd_count += 1
            return result if isinstance(result, int) else 0
        except NotImplementedError:
            print(
                f"\nPlugin Error: '{cmd_name}' has not implemented the execute method.\n"
            )
            return 1
        except Exception as e:
            print(f"\nPlugin Error: '{cmd_name}' crashed unexpectedly.")
            print(f"Details: {e}")
            print("Returning to main Flyshell interface...\n")
            return 1
        finally:
            if (
                hasattr(plugin, "save_storage")
                and getattr(plugin, "storage", {}) != storage_before
            ):
                plugin.save_storage()
    else:
        print(
            f"\nCommand Error: '{cmd_name}' is not a recognised command. Use 'cmds' for help.\n"
        )
        return 1


def execute_line(raw_cmd: str) -> None:
    chain = parser.parse_commands(raw_cmd)
    if not chain:
        return
    last_code = 0
    skipped_last = False
    for i, (prev_op, cmd_str) in enumerate(chain):
        should_run = True
        if prev_op == ";":
            should_run = True
            skipped_last = False
        elif skipped_last:
            if prev_op == "&&":
                should_run = False
            elif prev_op == "||":
                should_run = True
        else:
            if prev_op == "&&" and last_code != 0:
                should_run = False
            elif prev_op == "||" and last_code == 0:
                should_run = False
        if should_run:
            if i > 0:
                print("-" * 40)
            last_code = execute_single(cmd_str)
            skipped_last = False
        else:
            skipped_last = True
