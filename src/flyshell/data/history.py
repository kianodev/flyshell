# src/flyshell/data/history.py

from flyshell.data import db_manager as db

from pathlib import Path


def append_history(
    cmd: str, timestamp: str, filename: str | Path | None = None
) -> None:
    db.get_buffer(filename).append_history(cmd, timestamp)


def get_history(
    limit: int | None = None, filename: str | Path | None = None
) -> list[dict]:
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        rows = conn.execute(
            "SELECT command, timestamp FROM cmd_history ORDER BY id ASC"
        ).fetchall()
    persisted = [{"command": r[0], "timestamp": r[1]} for r in rows]
    return db.get_buffer(filename).merge_history(persisted, limit=limit)


def clear_history(filename: str | Path | None = None) -> bool:
    db.get_buffer(filename).clear_history()
    return True
