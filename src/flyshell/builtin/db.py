# src/flyshell/builtin/db.py

from flyshell import BaseCmd, ParentCmd, data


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
            DbDump(),
        ]
