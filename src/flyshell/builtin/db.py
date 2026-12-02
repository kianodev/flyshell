# src/flyshell/builtin/db.py

from flyshell import BaseCmd, ParentCmd, data, get_ctx


class DbClear(BaseCmd):
    name = "clear"
    description = "Discard all uncommitted in-memory database changes"
    min_args = 0
    options = "Optional: '-f' or '--force' to skip confirmation"
    aliases = ["discard", "reset"]

    def execute(self, args: list[str]) -> tuple[int, str]:
        force = any(arg in ("-f", "--force") for arg in args)
        invalid = [arg for arg in args if arg not in ("-f", "--force")]
        if invalid:
            return (1, f"\nCommand Error: Unknown argument '{invalid[0]}'\n")
        summary = data.get_cache_summary()
        if summary["total"] == 0:
            return (0, "\nNo pending database changes to clear.\n")
        if not force:
            try:
                choice = (
                    input(
                        f"\nAre you sure you want to discard {summary['total']} uncommitted database change(s)? [y/n]: "
                    )
                    .strip()
                    .lower()
                )
            except (KeyboardInterrupt, EOFError):
                return (1, "\nAction cancelled.\n")
            if choice != "y":
                return (1, "\nAction cancelled.\n")
        discarded = data.clear_cache()
        for plugin in get_ctx().plugins.values():
            if hasattr(plugin, "load_storage"):
                plugin.load_storage()
        lines = [
            "\nSUCCESS! Discarded uncommitted database changes:",
            f"- History operations: {discarded['history']}",
            f"- Config operations: {discarded['config']}",
            f"- Plugin operations: {discarded['plugins']}",
            f"- Auth operations: {discarded['auth']}",
            f"\nTotal changes discarded: {discarded['total']}\n",
        ]
        return (0, "\n".join(lines))


class DbDel(BaseCmd):
    name = "del"
    description = "Delete / purge an area of Flyshell database storage"
    min_args = 1
    options = "'history', 'all', 'plugin <name>'"
    aliases = ["purge"]

    def execute(self, args: list[str]) -> tuple[int, str]:
        if len(args) < 1:
            return (1, "\nCommand Error: 'db del' requires a target.\n")
        target = args[0].lower()
        plugins = get_ctx().plugins
        match target:
            case "history":
                choice = (
                    input(
                        "\nAre you sure you want to clear all command history? [y/n]: "
                    )
                    .strip()
                    .lower()
                )
                if choice == "y":
                    data.clear_history()
                    data.dump_cache()
                    return (0, "\nCommand history purged successfully.\n")
                return (1, "\nAction cancelled.\n")
            case "plugin":
                if len(args) < 2:
                    return (
                        1,
                        "\nCommand Error: Please specify a plugin name to purge.\n",
                    )
                plugin_name = args[1]
                choice = (
                    input(
                        f"\nAre you sure you want to purge all data for plugin '{plugin_name}'? [y/n]: "
                    )
                    .strip()
                    .lower()
                )
                if choice == "y":
                    if data.purge_plugin(plugin_name):
                        data.dump_cache()
                        if plugin_name in plugins and hasattr(
                            plugins[plugin_name], "load_storage"
                        ):
                            plugins[plugin_name].load_storage()
                        return (
                            0,
                            f"\nPlugin '{plugin_name}' and its storage purged successfully.\n",
                        )
                    return (
                        1,
                        f"\nPlugin Error: No data found for plugin '{plugin_name}'\n",
                    )
                return (1, "\nAction cancelled.\n")
            case "all":
                choice = (
                    input(
                        "\n⚠️ WARNING: This will wipe history, configurations, and plugin data. Proceed? [y/n]: "
                    )
                    .strip()
                    .lower()
                )
                if choice == "y":
                    data.clear_history()
                    data.purge_all_plugin_data()
                    data.dump_cache()
                    for plugin in plugins.values():
                        if hasattr(plugin, "load_storage"):
                            plugin.load_storage()
                    return (0, "\nAll non-auth system data purged successfully.\n")
                return (1, "\nAction cancelled.\n")
            case _:
                return (1, f"\nCommand Error: Unknown target '{target}'\n")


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
