# src/flyshell/builtin/db.py

from flyshell import BaseCmd, ParentCmd, data, get_ctx
from flyshell.descriptors import confirm, stderr, stdout


class DbClear(BaseCmd):
    name = "clear"
    description = "Discard all uncommitted in-memory database changes"
    min_args = 0
    options = "Optional: '-f'/'--force' to skip confirmation"
    aliases = ["discard", "reset"]

    def execute(self, args: list[str]) -> int:
        force = any(arg in ("-f", "--force") for arg in args)
        invalid = [arg for arg in args if arg not in ("-f", "--force")]
        if invalid:
            stderr.err(f"Unknown argument '{invalid[0]}'")
            return 1
        summary = data.get_cache_summary()
        if summary["total"] == 0:
            stdout("\nNo pending database changes to clear.\n")
            return 0
        try:
            confirmed = confirm(
                f"\nAre you sure you want to discard {summary['total']} uncommitted database change(s)",
                default=False,
                force=force,
            )
        except RuntimeError as e:
            stderr.err(str(e))
            return 1
        if not confirmed:
            stdout("\nAction cancelled.\n")
            return 1
        discarded = data.clear_cache()
        for plugin in get_ctx().plugins.values():
            if hasattr(plugin, "load_storage"):
                plugin.load_storage()
        stdout("\nSUCCESS! Discarded uncommitted database changes:")
        stdout(f"- History operations: {discarded['history']}")
        stdout(f"- Config operations: {discarded['config']}")
        stdout(f"- Plugin operations: {discarded['plugins']}")
        stdout(f"- Auth operations: {discarded['auth']}")
        stdout(f"\nTotal changes discarded: {discarded['total']}\n")
        return 0


class DbDel(BaseCmd):
    name = "del"
    description = "Delete / purge an area of Flyshell database storage"
    min_args = 1
    options = "'history', 'all', 'plugin <name>'"
    aliases = ["purge"]

    def execute(self, args: list[str]) -> int:
        if len(args) < 1:
            stderr.err("'db del' requires a target.")
            return 1
        target = args[0].lower()
        plugins = get_ctx().plugins
        match target:
            case "history":
                try:
                    confirmed = confirm(
                        "\nAre you sure you want to clear all command history",
                        default=False,
                    )
                except RuntimeError as e:
                    stderr.err(str(e))
                    return 1
                if confirmed:
                    data.clear_history()
                    data.dump_cache()
                    stdout("\nCommand history purged successfully.\n")
                    return 0
                stdout("\nAction cancelled.\n")
                return 1
            case "plugin":
                if len(args) < 2:
                    stderr.err("Please specify a plugin name to purge.")
                    return 1
                plugin_name = args[1]
                try:
                    confirmed = confirm(
                        f"\nAre you sure you want to purge all data for plugin '{plugin_name}'",
                        default=False,
                    )
                except RuntimeError as e:
                    stderr.err(str(e))
                    return 1
                if confirmed:
                    if data.purge_plugin(plugin_name):
                        data.dump_cache()
                        if plugin_name in plugins and hasattr(
                            plugins[plugin_name], "load_storage"
                        ):
                            plugins[plugin_name].load_storage()
                        stdout(
                            f"\nPlugin '{plugin_name}' and its storage purged successfully.\n"
                        )
                        return 0
                    stderr.err(f"No data found for plugin '{plugin_name}'")
                    return 1
                stdout("\nAction cancelled.\n")
                return 1
            case "all":
                try:
                    confirmed = confirm(
                        "\n⚠️ WARNING: This will wipe history, configurations, and plugin data. Proceed",
                        default=False,
                    )
                except RuntimeError as e:
                    stderr.err(str(e))
                    return 1
                if confirmed:
                    data.clear_history()
                    data.purge_all_plugin_data()
                    data.dump_cache()
                    for plugin in plugins.values():
                        if hasattr(plugin, "load_storage"):
                            plugin.load_storage()
                    stdout("\nAll non-auth system data purged successfully.\n")
                    return 0
                stdout("\nAction cancelled.\n")
                return 1
            case _:
                stderr.err(f"Unknown target '{target}'")
                return 1


class DbDump(BaseCmd):
    name = "dump"
    description = "Flush all pending in-memory database changes to disk"
    min_args = 0
    options = None
    aliases = ["flush", "save"]

    def execute(self, args: list[str]) -> tuple[int, str]:
        summary = data.get_cache_summary()
        if summary["total"] == 0:
            return (0, "\nNo pending database changes to dump.\n")
        flushed = data.dump_cache()
        lines = [
            "\nSUCCESS! Flushed pending changes to database:",
            f"- History operations: {flushed['history']}",
            f"- Config operations: {flushed['config']}",
            f"- Plugin operations: {flushed['plugins']}",
            f"- Auth operations: {flushed['auth']}",
            f"\nTotal changes written: {flushed['total']}\n",
        ]
        return (0, "\n".join(lines))


class Db(ParentCmd):
    name = "db"
    description = "Manage Flyshell database cache and persistent storage"
    aliases = ["database"]

    def get_subcommands(self) -> list[BaseCmd]:
        return [
            DbClear(),
            DbDel(),
            DbDump(),
        ]
